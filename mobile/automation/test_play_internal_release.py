import copy
import hashlib
import zipfile
import json
import io
import urllib.error
import unittest

import play_internal_release as module
from test_play_draft_upload import fixture


class FakeGoogle:
    def __init__(self, config, data):
        self.config, self.data = config, data
        self.calls = []
        self.bundles = [{'versionCode': 8, 'sha256': '8' * 64}]
        self.tracks = [{'track': 'production', 'releases': []}, {'track': 'internal', 'releases': [
            {'name': 'internal v8', 'versionCodes': ['8'], 'status': 'completed'}]}]
        self.edited = copy.deepcopy(self.tracks)
        self.fail_commit = False
        self.unsupported_flag = False
        self.alter_other_track = False

    def request(self, method, url, body=None, raw=False):
        self.calls.append((method, url, body))
        if method == 'POST' and url.endswith('/edits'):
            self.edited = copy.deepcopy(self.tracks)
            return {'id': 'test-edit'}
        if method == 'GET' and url.endswith('/bundles'):
            return {'bundles': copy.deepcopy(self.bundles)}
        if method == 'GET' and url.endswith('/tracks'):
            return {'tracks': copy.deepcopy(self.edited)}
        if method == 'GET' and 'drive/v3/files/' in url:
            return self.data
        if method == 'POST' and '/bundles?uploadType=media' in url:
            row = {'versionCode': 9, 'sha256': self.config['sha256']}
            self.bundles.append(row)
            return json.dumps(row).encode()
        if method == 'PUT' and url.endswith('/tracks/internal'):
            self.edited[1] = copy.deepcopy(body)
            if self.alter_other_track:
                self.edited[0]['releases'] = [{'versionCodes': ['4'], 'status': 'completed'}]
            return body
        if method == 'POST' and url.endswith(':validate'):
            return {}
        if method == 'POST' and ':commit' in url:
            if self.unsupported_flag and ':commit?' in url:
                error = module.SafeError('Google requires the query parameter to be omitted')
                error.unsupported_review_flag = True
                raise error
            if self.fail_commit:
                raise module.SafeError('Google API returned HTTP 400')
            self.tracks = copy.deepcopy(self.edited)
            return {}
        if method == 'DELETE' and url.endswith('/test-edit'):
            self.edited = copy.deepcopy(self.tracks)
            return {}
        raise AssertionError((method, url))


class InternalReleaseTests(unittest.TestCase):
    def setUp(self):
        self.data, self.config = fixture()
        self.config.update(version_code=9, version_name='1.2.3', connection_test_enabled=False, package_name=module.PACKAGE, track='internal',
                           mode='publish-internal', previous_internal_versions=['8'],
                           referral_benefits_enabled=False)
        buffer = io.BytesIO(self.data)
        with zipfile.ZipFile(buffer, 'a') as archive:
            archive.writestr('base/assets/public/app.js', 'referralTrialEnabled: false, connectionTestEnabled: false; https://xs968799.xsrv.jp/pass-review; PassStoreLinks')
            archive.writestr('base/assets/capacitor.config.json', json.dumps({'plugins': {'SystemBars': {'insetsHandling': 'disable'}}}))
            archive.writestr('base/dex/classes.dex', b'Lcom/pass/shared/PassWindowInsets;')
        self.data = buffer.getvalue()
        self.config.update(size=len(self.data), sha256=hashlib.sha256(self.data).hexdigest())
        self.client = FakeGoogle(self.config, self.data)

    def test_internal_only_publish_and_readback(self):
        result = module.run(self.config, self.client)
        self.assertTrue(result['changes_committed'])
        self.assertFalse(result['production_track_written'])
        writes = [url for method, url, _ in self.client.calls if method == 'PUT']
        self.assertEqual(writes, [module.PUBLISHER + '/edits/test-edit/tracks/internal'])
        self.assertEqual(self.client.tracks[0]['releases'], [])
        self.assertEqual(self.client.tracks[1]['releases'][0]['status'], 'completed')

    def test_check_reads_without_upload_or_commit(self):
        self.config['mode'] = 'check'
        result = module.run(self.config, self.client)
        self.assertFalse(result['changes_committed'])
        self.assertFalse(any(method == 'PUT' or ':commit' in url or '/bundles?upload' in url
                             for method, url, _ in self.client.calls))

    def test_unexpected_internal_version_stops(self):
        self.client.tracks[1]['releases'][0]['versionCodes'] = ['3']
        with self.assertRaises(module.SafeError):
            module.run(self.config, self.client)
        self.assertFalse(any(method == 'PUT' for method, _, _ in self.client.calls))

    def test_wrong_bundle_hash_stops(self):
        self.client.bundles.append({'versionCode': 9, 'sha256': '0' * 64})
        with self.assertRaises(module.SafeError):
            module.run(self.config, self.client)
        self.assertFalse(any(method == 'PUT' for method, _, _ in self.client.calls))

    def test_other_track_change_stops_before_commit(self):
        self.client.alter_other_track = True
        with self.assertRaises(module.SafeError):
            module.run(self.config, self.client)
        self.assertFalse(any(':commit' in url for _, url, _ in self.client.calls))

    def test_commit_error_is_not_retried_with_different_review_options(self):
        self.client.fail_commit = True
        with self.assertRaises(module.SafeError):
            module.run(self.config, self.client)
        commits = [url for _, url, _ in self.client.calls if ':commit' in url]
        self.assertEqual(len(commits), 1)
        self.assertTrue(commits[0].endswith('?changesNotSentForReview=true'))

    def test_retry_same_registered_release_is_idempotent(self):
        self.client.bundles.append({'versionCode': 9, 'sha256': self.config['sha256']})
        self.client.tracks[1]['releases'][0]['versionCodes'] = ['9']
        result = module.run(self.config, self.client)
        self.assertTrue(result['already_available'])
        self.assertFalse(any(method == 'PUT' for method, _, _ in self.client.calls))

    def test_only_explicitly_unsupported_review_flag_is_omitted(self):
        self.client.unsupported_flag = True
        result = module.run(self.config, self.client)
        self.assertTrue(result['changes_committed'])
        self.assertTrue(result['unsupported_review_flag_omitted'])
        commits = [url for _, url, _ in self.client.calls if ':commit' in url]
        self.assertEqual(commits, [module.PUBLISHER + '/edits/test-edit:commit?changesNotSentForReview=true',
                                   module.PUBLISHER + '/edits/test-edit:commit'])
        self.assertEqual(self.client.tracks[0]['releases'], [])

    def test_referral_or_production_request_rejected(self):
        for key, value in [('referral_benefits_enabled', True), ('connection_test_enabled', True),
                           ('version_name', '1.2.0-internal'), ('track', 'production'), ('track', 'alpha')]:
            config = dict(self.config, **{key: value})
            with self.assertRaises(module.SafeError):
                module.run(config, self.client)
        self.assertEqual(self.client.calls, [])

    def test_connection_ui_in_actual_bundle_stops_before_track_write(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as archive:
            with zipfile.ZipFile(io.BytesIO(self.data)) as original:
                for name in original.namelist():
                    body = original.read(name)
                    if name.endswith('/app.js'):
                        body = body.replace(b'connectionTestEnabled: false', b'connectionTestEnabled: true')
                    archive.writestr(name, body)
        self.client.data = data.getvalue()
        self.config.update(size=len(self.client.data), sha256=hashlib.sha256(self.client.data).hexdigest())
        with self.assertRaisesRegex(module.SafeError, 'disable connection UI'):
            module.run(self.config, self.client)
        self.assertFalse(any(method == 'PUT' for method, _, _ in self.client.calls))

    def test_newer_closed_track_version_stops_before_upload(self):
        self.client.tracks.append({'track':'alpha', 'releases':[{'versionCodes':['10'], 'status':'draft'}]})
        with self.assertRaisesRegex(module.SafeError, 'newer version code'):
            module.run(self.config, self.client)
        self.assertFalse(any(method == 'PUT' or '/bundles?upload' in url for method, url, _ in self.client.calls))

    def test_old_browser_only_payload_is_not_accepted_for_this_release(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as archive:
            archive.writestr('base/assets/public/app.js', 'referralTrialEnabled: false, connectionTestEnabled: false; https://xs968799.xsrv.jp/pass-review')
        with self.assertRaisesRegex(module.SafeError, 'native store-link bridge'):
            module.verify_normal_payload(data.getvalue())

    def test_competing_css_inset_handler_stops_before_track_write(self):
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as archive:
            with zipfile.ZipFile(io.BytesIO(self.data)) as original:
                for name in original.namelist():
                    body = original.read(name)
                    if name == 'base/assets/capacitor.config.json':
                        body = json.dumps({'plugins': {'SystemBars': {'insetsHandling': 'css'}}}).encode()
                    archive.writestr(name, body)
        self.client.data = data.getvalue()
        self.config.update(size=len(self.client.data), sha256=hashlib.sha256(self.client.data).hexdigest())
        with self.assertRaisesRegex(module.SafeError, 'exclusive native inset'):
            module.run(self.config, self.client)
        self.assertFalse(any(method == 'PUT' for method, _, _ in self.client.calls))

    def test_existing_alpha_track_is_preserved(self):
        alpha = {'track':'alpha', 'releases':[]}
        self.client.tracks.append(copy.deepcopy(alpha))
        result = module.run(self.config, self.client)
        self.assertEqual(self.client.tracks[-1], alpha)
        self.assertTrue(result['non_internal_tracks_unchanged'])
        self.assertTrue(result['bundle_sha256_verified'])

    def test_google_error_hint_is_bounded_and_does_not_log_message(self):
        for message, expected in [('The query parameter changesNotSentForReview must not be set.', True),
                                  ('Unexpected failure with private-redaction-marker', False)]:
            class Opener:
                def open(self, request, timeout):
                    body = json.dumps({'error': {'status': 'INVALID_ARGUMENT', 'message': message}}).encode()
                    raise urllib.error.HTTPError(request.full_url, 400, 'bad request', {}, io.BytesIO(body))
            client = module.GoogleClient('synthetic-test-token')
            client.opener = Opener()
            with self.assertRaises(module.SafeError) as caught:
                client.request('POST', module.PUBLISHER + '/edits/test:commit', {})
            self.assertEqual(caught.exception.unsupported_review_flag, expected)
            self.assertNotIn('private-redaction-marker', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
