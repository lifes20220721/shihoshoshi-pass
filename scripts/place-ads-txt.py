#!/usr/bin/env python3
"""Create only ads.txt via the dedicated FTPS account; refuse different existing content."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import ssl
import urllib.request

spec=importlib.util.spec_from_file_location('reading_place',Path(__file__).with_name('place-reading-content.py'))
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
BODY=b'google.com, pub-8976067134459371, DIRECT, f08c47fec0942fa0\n'
TARGET=mod.ROOT/'ads.txt'
DOMAIN='shihoshoshipass.com'
ACCOUNT='shihoshi@xs968799.xsrv.jp'
IP='85.131.200.80'

def digest(data):return hashlib.sha256(data).hexdigest()

def ensure_ads(remote,body):
    if body!=BODY:raise ValueError('Unexpected ads.txt source bytes')
    existing=remote.read_optional(TARGET)
    if existing is not None:
        if existing!=body:raise ValueError('ads.txt already exists with different content; no overwrite permitted')
        return False
    remote.create_ads(body)
    if remote.read_optional(TARGET)!=body:raise ValueError('ads.txt FTPS readback differs')
    return True

class AdsRemote(mod.Remote):
    def create_ads(self,body):
        if self.read_optional(TARGET) is not None:raise ValueError('ads.txt appeared before upload; no overwrite permitted')
        self.ftp.storbinary('STOR '+str(TARGET),io.BytesIO(body),blocksize=65536)
        self.ftp.sendcmd('SITE CHMOD 644 '+str(TARGET))

def https_get(url,limit=2*1024*1024):
    request=urllib.request.Request(url,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'PASS-ads-txt-verification/1'})
    with urllib.request.urlopen(request,timeout=30) as response:
        if not response.url.startswith('https://'):raise ValueError('Unexpected non-HTTPS redirect')
        return response.status,response.read(limit),response.getheader('Content-Type')

def check_health():
    status,data,_=https_get('https://xs968799.xsrv.jp/pass-review/healthz',65536)
    if status!=200 or json.loads(data).get('ok') is not True:raise ValueError('Auth health check failed')
    return {'httpStatus':status,'ok':True}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--request',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    cfg=json.loads(args.request.read_text())
    report={'targetServer':'xs968799','ftpHost':'sv17319.xserver.jp','ftpUser':ACCOUNT,'target':'/home/xs968799/shihoshoshipass.com/public_html/ads.txt','publicFilesWritten':0,'existingFilesModified':False,'filesDeleted':False,'dnsOrSslChanged':False}
    password=None
    try:
        if cfg.get('enabled') is not True:report['status']='disabled';return
        if cfg!={'enabled':True,'action':'create-only-ads-txt','domain':DOMAIN,'sha256':digest(BODY)}:raise ValueError('Unexpected ads.txt deployment request')
        if mod.FTP_ACCOUNT!=ACCOUNT or str(mod.ROOT)!='shihoshoshipass.com/public_html':raise ValueError('Wrong FTPS profile')
        body=Path('ads.txt').read_bytes()
        if body!=BODY:raise ValueError('Wrong source file')
        password=os.environ.get('XSERVER_XS968799_FTP_PASSWORD')
        if not password:raise ValueError('Dedicated FTP Secret absent')
        for host in ['sv17319.xserver.jp',DOMAIN]:
            if set(socket.gethostbyname_ex(host)[2])!={IP}:raise ValueError('Unexpected destination IP')
        report['healthzBefore']=check_health()
        before_status,before_html,_=https_get('https://'+DOMAIN+'/')
        if before_status!=200 or '司法書士PASS'.encode() not in before_html:raise ValueError('Homepage not healthy before placement')
        report['stage']='ftps-connect'
        with mod.SessionFTP(context=ssl.create_default_context(),timeout=45) as ftp:
            ftp.connect('sv17319.xserver.jp',21)
            if ftp.sock.getpeername()[0]!=IP:raise ValueError('Wrong FTP peer')
            report['stage']='authentication';reply=ftp.login(ACCOUNT,password);ftp.prot_p();report['ftpLoginReplyCode']=reply[:3]
            home=ftp.pwd()
            if home not in ('/','/home/xs968799','/home/xs968799/'):raise ValueError('Unexpected FTP home')
            ftp.cwd(str(mod.ROOT));report['ftpDocumentRoot']=ftp.pwd();ftp.cwd(home)
            remote=AdsRemote(ftp)
            index_before=remote.read_optional(mod.ROOT/'index.html');worker_before=remote.read_optional(mod.ROOT/'service-worker.js')
            if index_before is None or worker_before is None:raise ValueError('Required existing site files absent')
            if digest(index_before)!=digest(before_html):raise ValueError('FTP and public homepage differ')
            report['stage']='create-only-ads-txt'
            created=ensure_ads(remote,body);report['publicFilesWritten']=1 if created else 0;report['alreadyIdentical']=not created
            if remote.read_optional(mod.ROOT/'index.html')!=index_before or remote.read_optional(mod.ROOT/'service-worker.js')!=worker_before:raise ValueError('Existing site file changed')
            report['existingIndexAndWorkerUnchanged']=True
        report['stage']='https-verification'
        status,actual,content_type=https_get('https://'+DOMAIN+'/ads.txt',4096)
        if status!=200 or actual!=BODY:raise ValueError('Public ads.txt response differs')
        report['adsTxt']={'url':'https://'+DOMAIN+'/ads.txt','httpStatus':status,'contentType':content_type,'bytes':len(actual),'sha256':digest(actual),'exactMatch':True,'lineCount':len(actual.splitlines()),'content':actual.decode().rstrip('\n')}
        status,html,_=https_get('https://'+DOMAIN+'/')
        if status!=200 or html!=before_html:raise ValueError('Homepage changed')
        report['homepage']={'httpStatus':status,'sha256':digest(html),'unchanged':True}
        report['healthzAfter']=check_health();report.update(status='completed',stage='complete',tlsVerificationDisabled=False)
    except Exception as error:
        report.update(status='stopped',errorType=type(error).__name__)
        if isinstance(error,ValueError):report['reason']=str(error)
        elif isinstance(error,mod.ftplib.Error):
            message=str(error).replace(password,'[REDACTED]') if password else str(error)
            report['ftpResponse']=''.join(c if c.isprintable() else ' ' for c in message)[:300]
    finally:
        args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
    if report['status']!='completed':raise SystemExit(1)

if __name__=='__main__':main()
