#!/usr/bin/env python3
"""Fetch the exact approved CI archive and inspect production without writing it."""
import argparse
import concurrent.futures
import datetime
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import socket
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPO = 'lifes20220721/shihoshoshi-pass'
COMMIT = '546c422241a54b6a57593e7772a38e212188e3ba'
RUN = 48194168045
ARTIFACT = 16231659595
ARCHIVE_SIZE = 15183806
ARCHIVE_SHA = 'eae0cdcca264bf2db686b7b9a94eadb7f0f959787945b07519d5b7e9fa72f68c'
DOMAIN = 'shihoshoshipass.com'
SERVER_IP = '85.131.200.80'
READINGS = ['guides.html','about.html','how-to-use.html','install.html','exam.html','study-method.html','civil-law.html','real-estate-registration.html','company-commercial-registration.html','constitution.html','criminal-law.html','civil-procedure.html','execution-preservation.html','deposit-scrivener.html']
NEW = set(READINGS + ['guides.css','sitemap.xml','robots.txt'])
MODIFIED = {'index.html','service-worker.js'}

def sha(body):
    return hashlib.sha256(body).hexdigest()

class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).scheme != 'https':
            raise ValueError('HTTPS redirect required')
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if urllib.parse.urlsplit(req.full_url).netloc != urllib.parse.urlsplit(newurl).netloc:
            redirected.remove_header('Authorization')
        return redirected

def load_artifact(destination):
    request = urllib.request.Request(f'https://api.github.com/repos/{REPO}/actions/artifacts/{ARTIFACT}/zip', headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'PASS-reading-placement-preflight'})
    with urllib.request.build_opener(SafeRedirect).open(request,timeout=60) as response:
        body=response.read(ARCHIVE_SIZE+1)
    if len(body)!=ARCHIVE_SIZE or sha(body)!=ARCHIVE_SHA:
        raise ValueError('Original CI artifact size or digest mismatch')
    destination.mkdir(parents=True,exist_ok=True)
    (destination/'artifact.zip').write_bytes(body)
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        if archive.testzip(): raise ValueError('Corrupt artifact')
        names=archive.namelist()
        if len(names)!=len(set(names)): raise ValueError('Duplicate archive path')
        for name in names:
            p=PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or '\\' in name: raise ValueError('Unsafe archive path')
        manifest=json.loads(archive.read('manifest.json'))
        if manifest['sourceCommit']!=COMMIT or manifest['sourceDirty'] is not False or manifest['domain']!=DOMAIN:
            raise ValueError('Wrong source or domain in artifact')
        records=manifest['files']
        if len(records)!=95 or len({r['path'] for r in records})!=95: raise ValueError('Unexpected file inventory')
        if not (NEW|MODIFIED)<={r['path'] for r in records}: raise ValueError('Expected deployment paths missing')
        for row in records:
            p=PurePosixPath(row['path'])
            if p.is_absolute() or '..' in p.parts or str(p)!=row['path']: raise ValueError('Unsafe manifest path')
            data=archive.read('site/'+row['path'])
            if len(data)!=row['bytes'] or sha(data)!=row['sha256']: raise ValueError('CI file digest mismatch')
        with zipfile.ZipFile(io.BytesIO(archive.read('shihoshoshi-pass.zip'))) as inner:
            if set(inner.namelist())!={r['path'] for r in records}: raise ValueError('Inner ZIP file list differs')
            if any(sha(inner.read(r['path']))!=r['sha256'] for r in records): raise ValueError('Inner ZIP bytes differ')
        archive.extractall(destination/'release')
    return manifest

def check_file(row):
    name=row['path']
    request=urllib.request.Request('https://'+DOMAIN+'/'+urllib.parse.quote(name,safe='/'),headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'PASS-reading-placement-preflight'})
    result={'path':name,'role':'new' if name in NEW else 'update' if name in MODIFIED else 'protected','expectedSha256':row['sha256']}
    try:
        with urllib.request.urlopen(request,timeout=30) as response:
            final=urllib.parse.urlsplit(response.url)
            if final.scheme!='https' or final.hostname not in (DOMAIN,'www.'+DOMAIN): raise ValueError('Unexpected redirect')
            data=response.read(max(row['bytes']+65536,1048576))
            result.update(httpStatus=response.status,sha256=sha(data),bytes=len(data),match=response.status==200 and sha(data)==row['sha256'] and len(data)==row['bytes'])
    except urllib.error.HTTPError as error:
        result.update(httpStatus=error.code,match=False)
    except (OSError,ValueError) as error:
        result.update(errorType=type(error).__name__,match=False)
    return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    report={'sourceCommit':COMMIT,'ciRun':RUN,'artifactId':ARTIFACT,'archiveSha256':ARCHIVE_SHA,'archiveBytes':ARCHIVE_SIZE,'targetServer':'xs968799','targetFtpHost':'sv17319.xserver.jp','targetDocumentRoot':'/home/xs968799/shihoshoshipass.com/public_html/','checkedAtUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'serverFilesWritten':False,'backupCreated':False,'dnsOrSslChanged':False}
    try:
        manifest=load_artifact(Path('reading-placement-candidate'))
        report.update(artifactVerified=True,sourceDirty=False,manifestFiles=95)
        server_ips=sorted(set(socket.gethostbyname_ex('sv17319.xserver.jp')[2]));public_ips=sorted(set(socket.gethostbyname_ex(DOMAIN)[2]));www_ips=sorted(set(socket.gethostbyname_ex('www.'+DOMAIN)[2]))
        report.update(serverIpv4=server_ips,publicIpv4=public_ips,wwwIpv4=www_ips)
        if server_ips!=[SERVER_IP] or public_ips!=[SERVER_IP] or www_ips!=[SERVER_IP]: raise ValueError('Unexpected destination IP')
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(check_file,manifest['files']))
        protected=[r for r in results if r['role']=='protected']
        report.update(files=results,protectedFiles=len(protected),protectedMatched=sum(r['match'] for r in protected),protectedDifferences=[r for r in protected if not r['match']],newPathConflicts=[r for r in results if r['role']=='new' and r.get('httpStatus')!=404 and not r['match']])
        report['unchangedFilesMatch']=all(r['match'] for r in protected)
        report['ftpCredentialConfigured']=os.environ.get('OLD_FTP_SECRET_CONFIGURED')=='true'
        req=urllib.request.Request('https://xs968799.xsrv.jp/pass-review/healthz',headers={'Cache-Control':'no-cache'})
        with urllib.request.urlopen(req,timeout=30) as response:
            health=json.load(response);report['healthz']={'status':response.status,'ok':health.get('ok') is True}
        report['readyForAuthenticatedBackup']=report['unchangedFilesMatch'] and not report['newPathConflicts'] and report['healthz']=={'status':200,'ok':True}
    except Exception as error:
        report.update(errorType=type(error).__name__,readyForAuthenticatedBackup=False)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='files'},ensure_ascii=False,indent=2))
    if not report.get('readyForAuthenticatedBackup'): raise SystemExit(1)

if __name__=='__main__':main()
