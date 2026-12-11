#!/usr/bin/env python3
"""Place only the approved 19 reading-content files on xs968799 via verified FTPS."""
import argparse
import datetime
import ftplib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import secrets
import socket
import ssl

spec=importlib.util.spec_from_file_location('reading_preflight',Path(__file__).with_name('preflight-reading-placement.py'))
pre=importlib.util.module_from_spec(spec);spec.loader.exec_module(pre)
FTP_ACCOUNT='shihoshi@xs968799.xsrv.jp'
# This account is rooted at /home/xs968799; all file paths stay relative to it.
ROOT=PurePosixPath('shihoshoshipass.com/public_html')
ORDER=['guides.css',*pre.READINGS,'sitemap.xml','robots.txt','index.html','service-worker.js']

class SessionFTP(ftplib.FTP_TLS):
    def ntransfercmd(self,cmd,rest=None):
        conn,size=ftplib.FTP.ntransfercmd(self,cmd,rest)
        if self._prot_p:
            try:conn=self.context.wrap_socket(conn,server_hostname=self.host,session=self.sock.session)
            except Exception:conn.close();raise
        return conn,size

class Remote:
    def __init__(self,ftp):self.ftp=ftp;self.created=set()
    @staticmethod
    def path(path):
        p=PurePosixPath(path)
        if p.is_absolute() or '..' in p.parts or str(p)!=str(path) or any(c in str(p) for c in '\r\n\x00\\'):
            raise ValueError('Unsafe remote path')
        if not (p==ROOT or ROOT in p.parents or p.parts[0]=='.pass-placement'):
            raise ValueError('Remote path outside approved domain and private backup')
        return str(p)
    def read_optional(self,path):
        path=self.path(path);parent=str(PurePosixPath(path).parent);name=PurePosixPath(path).name
        rows=dict(self.ftp.mlsd(parent))
        if name not in rows:return None
        if rows[name].get('type')!='file':raise ValueError('Expected regular remote file')
        stream=io.BytesIO()
        def append(data):
            if stream.tell()+len(data)>50*1024*1024:raise ValueError('Remote file too large')
            stream.write(data)
        self.ftp.retrbinary('RETR '+path,append,blocksize=65536)
        return stream.getvalue()
    def mkdir_private(self,path):
        path=self.path(path);p=PurePosixPath(path)
        if p.parts[0]!='.pass-placement':raise ValueError('Private directory required')
        if path in self.created:return
        if len(p.parts)>1:self.mkdir_private(p.parent)
        try:self.ftp.mkd(path);new=True
        except ftplib.error_perm:
            previous=self.ftp.pwd()
            self.ftp.cwd(path);self.ftp.cwd(previous);new=False
        if new:self.ftp.sendcmd('SITE CHMOD 700 '+path)
        self.created.add(path)
    def store_private(self,path,data):
        path=self.path(path)
        if not path.startswith('.pass-placement/'):raise ValueError('Only private staging writes allowed')
        self.mkdir_private(PurePosixPath(path).parent)
        self.ftp.storbinary('STOR '+path,io.BytesIO(data),blocksize=65536)
        self.ftp.sendcmd('SITE CHMOD 600 '+path)
        if self.read_optional(path)!=data:raise ValueError('Private backup/staging readback differs')
    def reserve_batch(self,batch):
        path=self.path(batch)
        self.mkdir_private(PurePosixPath(batch).parent)
        # A collision or permission error must never reuse an earlier batch.
        self.ftp.mkd(path)
        self.ftp.sendcmd('SITE CHMOD 700 '+path)
        self.created.add(path)
    def move(self,source,target):
        source=self.path(source);target=self.path(target)
        if target.startswith('.pass-placement/'):self.mkdir_private(PurePosixPath(target).parent)
        self.ftp.rename(source,target)
    def public_mode(self,path):self.ftp.sendcmd('SITE CHMOD 644 '+self.path(path))

def originals_and_guard(remote,manifest):
    originals={}
    for row in manifest['files']:
        name=row['path'];data=remote.read_optional(ROOT/name);originals[name]=data
        if name not in pre.NEW|pre.MODIFIED and (data is None or len(data)!=row['bytes'] or pre.sha(data)!=row['sha256']):
            raise ValueError('Protected file differs: '+name)
        if name in pre.NEW and data is not None and pre.sha(data)!=row['sha256']:
            raise ValueError('New filename already contains different content: '+name)
    return originals

def restore_updates(remote,batch,originals,journal):
    restored=[]
    # The old homepage is restored first; the old service worker is restored last.
    for name in ['index.html','service-worker.js']:
        if name not in journal:continue
        entry=journal[name]
        if entry['newMoved']:remote.move(ROOT/name,batch/'failed'/name)
        if entry['oldMoved']:remote.move(batch/'original'/name,ROOT/name)
        if remote.read_optional(ROOT/name)!=originals[name]:raise ValueError('Rollback readback differs')
        if originals[name] is not None:remote.public_mode(ROOT/name)
        restored.append(name)
    return restored

def place(remote,manifest,site,batch,report):
    if len(ORDER)!=19 or set(ORDER)!=pre.NEW|pre.MODIFIED:raise ValueError('Unexpected placement inventory')
    originals=originals_and_guard(remote,manifest)
    remote.reserve_batch(batch)
    # No public writes precede complete private backups and staging readback.
    inventory=[]
    for name,data in originals.items():
        inventory.append({'path':name,'existed':data is not None,'sha256':pre.sha(data) if data is not None else None,'bytes':len(data) if data is not None else None})
        if data is not None:remote.store_private(batch/'backup'/pre.DOMAIN/name,data)
    remote.store_private(batch/'before.json',json.dumps(inventory,indent=2).encode())
    report.update(backupCreated=True,backupDirectory='/home/xs968799/'+str(batch/'backup'),backupExistingFiles=sum(v is not None for v in originals.values()))
    report['backupInventory']=inventory
    for name in ORDER:remote.store_private(batch/'stage'/name,(site/name).read_bytes())
    # Recheck every managed file after staging to catch another writer.
    if originals_and_guard(remote,manifest)!=originals:raise ValueError('Site changed during backup/staging')
    journal={};report['placedFiles']=[]
    try:
        for name in ORDER:
            if remote.read_optional(ROOT/name)!=originals[name]:raise ValueError('Target changed during placement')
            entry={'oldMoved':False,'newMoved':False};journal[name]=entry
            if originals[name] is not None:
                remote.move(ROOT/name,batch/'original'/name);entry['oldMoved']=True
            remote.move(batch/'stage'/name,ROOT/name);entry['newMoved']=True
            remote.public_mode(ROOT/name)
            if remote.read_optional(ROOT/name)!=(site/name).read_bytes():raise ValueError('Placed file readback differs')
            report['placedFiles'].append(name)
        for row in manifest['files']:
            data=remote.read_optional(ROOT/row['path'])
            if data is None or pre.sha(data)!=row['sha256'] or len(data)!=row['bytes']:raise ValueError('Final FTPS manifest readback differs')
        report.update(serverFilesWritten=True,ftpsMatched=95,placementComplete=True)
    except Exception:
        report['serverFilesWritten']=bool(journal)
        report['rollbackRestoredUpdates']=restore_updates(remote,batch,originals,journal)
        report['newFilesLeftInPlace']=[n for n,e in journal.items() if n in pre.NEW and e['newMoved']]
        raise

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--request',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    request=json.loads(args.request.read_text())
    report={'sourceCommit':pre.COMMIT,'ciRun':pre.RUN,'artifactId':pre.ARTIFACT,'artifactSha256':pre.ARCHIVE_SHA,'targetServer':'xs968799','ftpUser':FTP_ACCOUNT,'expectedAccountHome':'/home/xs968799/','targetDocumentRoot':'/home/xs968799/shihoshoshipass.com/public_html/','backupCreated':False,'serverFilesWritten':False,'dnsOrSslChanged':False,'placementComplete':False}
    try:
        if request.get('enabled') is not True:
            report['status']='disabled';return
        if request!={'enabled':True,'sourceCommit':pre.COMMIT,'ciRun':pre.RUN,'artifactId':pre.ARTIFACT,'action':'place-19-reading-files'}:raise ValueError('Unexpected deployment request')
        password=os.environ.get('XSERVER_XS968799_FTP_PASSWORD')
        if not password:raise ValueError('Dedicated old-server FTP Secret is not configured')
        manifest=pre.load_artifact(Path('reading-placement-candidate'))
        if set(socket.gethostbyname_ex('sv17319.xserver.jp')[2])!={pre.SERVER_IP}:raise ValueError('FTP host identity changed')
        for host in [pre.DOMAIN,'www.'+pre.DOMAIN]:
            if set(socket.gethostbyname_ex(host)[2])!={pre.SERVER_IP}:raise ValueError('Public domain destination changed')
        batch=PurePosixPath('.pass-placement')/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+pre.COMMIT[:12]+'-'+secrets.token_hex(4))
        with SessionFTP(context=ssl.create_default_context(),timeout=45) as ftp:
            ftp.connect('sv17319.xserver.jp',21)
            if ftp.sock.getpeername()[0]!=pre.SERVER_IP:raise ValueError('Wrong FTP peer')
            ftp.login(FTP_ACCOUNT,password);ftp.prot_p()
            if ftp.pwd() not in ('/','/home/xs968799','/home/xs968799/'):raise ValueError('Unexpected FTP account root')
            home=ftp.pwd();ftp.cwd(str(ROOT));report['ftpResolvedDocumentRoot']=ftp.pwd();ftp.cwd(home)
            place(Remote(ftp),manifest,Path('reading-placement-candidate/release/site'),batch,report)
        report['status']='placed-awaiting-https-verification'
    except Exception as error:
        report.update(status='stopped',errorType=type(error).__name__,reason=str(error) if isinstance(error,ValueError) else 'Connection/placement failure; inspect safe report before any retry')
    finally:
        args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps({k:v for k,v in report.items() if k!='backupInventory'},ensure_ascii=False,indent=2))
    if report['status'] not in ('disabled','placed-awaiting-https-verification'):raise SystemExit(1)

if __name__=='__main__':main()
