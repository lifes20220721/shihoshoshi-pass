"""Publish only the approved normal v8 bundle to internal; preserve every other track."""
import argparse
import io
import json
import os
import re
from pathlib import Path
import urllib.parse
import zipfile

from play_draft_upload import GoogleClient, SafeError, verify_bundle, PUBLISHER, UPLOAD, PACKAGE


def snapshot_other_tracks(tracks):
    return {row['track']: row for row in tracks if row['track'] != 'internal'}


def verify_normal_payload(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        try:
            script = archive.read('base/assets/public/app.js').decode('utf-8')
        except (KeyError, UnicodeError):
            raise SafeError('Expected the normal application payload') from None
    for flag in ('referralTrialEnabled', 'connectionTestEnabled'):
        if not re.search(r'\b' + flag + r':\s*false\b', script) or re.search(r'\b' + flag + r':\s*true\b', script):
            raise SafeError('Normal payload must disable connection UI and referral benefits')
    if 'PassStoreLinks' not in script:
        raise SafeError('Expected the native store-link bridge')
    if 'https://xs968799.xsrv.jp/pass-review' not in script or 'xs366651' in script:
        raise SafeError('Unexpected reviewer endpoint')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        try:
            native = json.loads(archive.read('base/assets/capacitor.config.json'))
        except (KeyError, ValueError):
            raise SafeError('Expected the native inset configuration') from None
        if native.get('plugins', {}).get('SystemBars', {}).get('insetsHandling') != 'disable':
            raise SafeError('Expected exclusive native inset handling')
        dex = [name for name in archive.namelist() if re.fullmatch(r'base/dex/classes[0-9]*\.dex', name)]
        if not any(b'Lcom/pass/shared/PassWindowInsets;' in archive.read(name) for name in dex):
            raise SafeError('Expected the native system-bar inset implementation')


def run(config, client):
    if config.get('package_name') != PACKAGE or config.get('track') != 'internal' or config.get('version_code') != 8:
        raise SafeError('Only the approved judicial internal version 8 is supported')
    if config.get('mode') not in ('check', 'publish-internal') or config.get('previous_internal_versions') != ['7']:
        raise SafeError('Unexpected internal-release request')
    if config.get('referral_benefits_enabled') is not False or config.get('connection_test_enabled') is not False or config.get('version_name') != '1.2.2':
        raise SafeError('Expected normal 1.2.2 with referral benefits and connection UI disabled')
    publish = config['mode'] == 'publish-internal'
    if publish:
        if not re.fullmatch(r'[a-f0-9]{64}', config.get('sha256', '')) or not re.fullmatch(r'[A-Za-z0-9_-]{10,100}', config.get('drive_file_id', '')):
            raise SafeError('Expected signed bundle reference and hash are required')
        if type(config.get('size')) is not int or not 1000 <= config['size'] <= 150000000:
            raise SafeError('Invalid expected bundle size')
    edit = None
    try:
        edit = client.request('POST', PUBLISHER + '/edits', {})['id']
        base = PUBLISHER + '/edits/' + urllib.parse.quote(edit, safe='')
        bundles = client.request('GET', base + '/bundles').get('bundles', [])
        tracks = client.request('GET', base + '/tracks').get('tracks', [])
        others = snapshot_other_tracks(tracks)
        track = next((row for row in tracks if row['track'] == 'internal'), {'releases': []})
        releases = track.get('releases', [])
        versions = [str(config['version_code'])]
        existing = next((b for b in bundles if str(b['versionCode']) == versions[0]), None)
        if existing and publish and existing.get('sha256', '').lower() != config['sha256']:
            raise SafeError('Version 8 is already assigned to another bundle')
        already = len(releases) == 1 and releases[0].get('status') == 'completed' and releases[0].get('versionCodes') == versions
        previous_ok = len(releases) == 1 and releases[0].get('status') == 'completed' and releases[0].get('versionCodes') == config['previous_internal_versions']
        if not already and not previous_ok:
            raise SafeError('The internal release is not the expected completed version 7; no changes committed')
        all_versions = [int(b['versionCode']) for b in bundles] + [int(v) for t in tracks for r in t.get('releases', []) for v in r.get('versionCodes', [])]
        if not existing and any(v >= config['version_code'] for v in all_versions):
            raise SafeError('A newer version code already exists; no changes committed')
        result = {'package': PACKAGE, 'internal_versions': [r.get('versionCodes', []) for r in releases],
                  'internal_statuses': [r.get('status') for r in releases],
                  'registered_version_codes': [b['versionCode'] for b in bundles],
                  'highest_observed_version_code': max(all_versions, default=0),
                  'non_internal_track_names': sorted(others),
                  'production_track_written': False, 'changes_committed': False}
        if not publish:
            return result
        if already:
            if not existing:
                raise SafeError('Completed version is missing from bundle inventory')
            return dict(result, already_available=True)
        data = client.request('GET', 'https://www.googleapis.com/drive/v3/files/' + config['drive_file_id'] + '?alt=media', raw=True)
        verify_bundle(data, config)
        verify_normal_payload(data)
        if not existing:
            uploaded = client.request('POST', UPLOAD + '/edits/' + urllib.parse.quote(edit, safe='') + '/bundles?uploadType=media', data, raw=True)
            if isinstance(uploaded, bytes):
                uploaded = json.loads(uploaded)
            if int(uploaded.get('versionCode', -1)) != config['version_code'] or uploaded.get('sha256', '').lower() != config['sha256']:
                raise SafeError('Uploaded version or checksum mismatch')
        release = {'name': '司法書士PASS 1.2.2 - 学習ガイド・運営情報の案内を更新', 'versionCodes': versions, 'status': 'completed',
                   'releaseNotes': [{'language': 'ja-JP', 'text': '学習ガイドへの入口、運営・出典情報、Web版とアプリ版のプライバシー案内を整備しました。同梱ホームの案内も更新しています。審査用アクセスの位置・文言・経路、購入・復元、学習履歴、システムバー対策は維持しています。'}]}
        client.request('PUT', base + '/tracks/internal', {'track': 'internal', 'releases': [release]})
        updated = client.request('GET', base + '/tracks').get('tracks', [])
        if snapshot_other_tracks(updated) != others:
            raise SafeError('A non-internal track changed inside the edit; no commit attempted')
        client.request('POST', base + ':validate', {})
        omitted_unsupported_flag = False
        try:
            client.request('POST', base + ':commit?changesNotSentForReview=true', {})
        except SafeError as error:
            if not getattr(error, 'unsupported_review_flag', False):
                raise
            # This edit was created here and only PUT /tracks/internal was called.
            # Omit the flag only when Google explicitly says it must not be set.
            retry_tracks = client.request('GET', base + '/tracks').get('tracks', [])
            retry_internal = next((row for row in retry_tracks if row['track'] == 'internal'), {}).get('releases', [])
            if snapshot_other_tracks(retry_tracks) != others or len(retry_internal) != 1 or retry_internal[0].get('versionCodes') != versions or retry_internal[0].get('status') != 'completed':
                raise SafeError('Internal-only edit could not be reverified; no retry attempted')
            client.request('POST', base + ':commit', {})
            omitted_unsupported_flag = True
        edit = None
        edit = client.request('POST', PUBLISHER + '/edits', {})['id']
        readback_base = PUBLISHER + '/edits/' + urllib.parse.quote(edit, safe='')
        checked = client.request('GET', readback_base + '/tracks').get('tracks', [])
        checked_bundles = client.request('GET', readback_base + '/bundles').get('bundles', [])
        checked_bundle = next((b for b in checked_bundles if str(b['versionCode']) == versions[0]), None)
        current = next((row for row in checked if row['track'] == 'internal'), {}).get('releases', [])
        if snapshot_other_tracks(checked) != others or len(current) != 1 or current[0].get('status') != 'completed' or current[0].get('versionCodes') != versions:
            raise SafeError('Commit returned but release readback differs; inspect Play Console')
        if not checked_bundle or checked_bundle.get('sha256', '').lower() != config['sha256']:
            raise SafeError('Committed bundle checksum readback differs; inspect Play Console')
        return dict(result, changes_committed=True, internal_versions=[versions], internal_statuses=['completed'],
                    registered_version_codes_after=[b['versionCode'] for b in checked_bundles],
                    bundle_sha256_verified=True, non_internal_tracks_unchanged=True,
                    unsupported_review_flag_omitted=omitted_unsupported_flag)
    finally:
        if edit:
            try:
                client.request('DELETE', PUBLISHER + '/edits/' + urllib.parse.quote(edit, safe=''))
            except SafeError:
                pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    args = parser.parse_args()
    try:
        config = json.loads(args.config.read_text())
        if config.get('enabled') is not True:
            print(json.dumps({'enabled': False, 'changes_committed': False}))
        else:
            print(json.dumps(run(config, GoogleClient(os.environ.get('PLAY_ACCESS_TOKEN'))), ensure_ascii=False, indent=2))
    except (SafeError, ValueError) as error:
        raise SystemExit(str(error))
