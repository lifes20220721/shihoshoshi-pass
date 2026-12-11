#!/usr/bin/env python3
"""Diagnose the dedicated old-server FTPS path with read-only FTP commands."""
# Fresh workflow run after the user updated the dedicated repository Secret.
import importlib.util
import json
import os
from pathlib import Path
import socket
import ssl

spec=importlib.util.spec_from_file_location('reading_place',Path(__file__).with_name('place-reading-content.py'))
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
def safe_response(value, secret):
    value=str(value)
    if secret:value=value.replace(secret,'[REDACTED]')
    return ''.join(c if c.isprintable() else ' ' for c in value)[:500]

report={'targetServer':'xs968799','host':'sv17319.xserver.jp','expectedDocumentRoot':'/home/xs968799/shihoshoshipass.com/public_html/','readOnly':True,'serverFilesWritten':False,'stage':'credential-presence'}
try:
    password=os.environ.get('XSERVER_XS968799_FTP_PASSWORD')
    if not password:raise ValueError('Secret absent')
    report['stage']='server-identity'
    if set(socket.gethostbyname_ex('sv17319.xserver.jp')[2])!={'85.131.200.80'}:raise ValueError('Unexpected server')
    with mod.SessionFTP(context=ssl.create_default_context(),timeout=30) as ftp:
        report['stage']='control-connection';ftp.connect('sv17319.xserver.jp',21)
        if ftp.sock.getpeername()[0]!='85.131.200.80':raise ValueError('Unexpected peer')
        report['stage']='control-tls';ftp.auth()
        report['stage']='authentication';reply=ftp.login('xs968799',password)
        report.update(authenticated=True,ftpLoginReplyCode=reply[:3],ftpLoginResponse=safe_response(reply,password))
        report['stage']='data-protection';ftp.prot_p()
        report['stage']='account-root';home=ftp.pwd();report['ftpHome']=home
        if home not in ('/','/home/xs968799','/home/xs968799/'):raise ValueError('Unexpected account root')
        report['stage']='document-root';ftp.cwd(str(mod.ROOT));report['ftpDocumentRoot']=ftp.pwd();ftp.cwd(home)
        report['stage']='public-directory-listing';rows=dict(ftp.mlsd(str(mod.ROOT)));report['publicFileCount']=sum(v.get('type')=='file' for v in rows.values());report['indexExists']='index.html' in rows;report['workerExists']='service-worker.js' in rows
        report['stage']='private-backup-listing'
        try:
            rows=dict(ftp.mlsd('.pass-placement'))
            report['privateBackupRootReadable']=True
            report['matchingReadingBackupBatches']=[name for name,facts in rows.items() if '546c422241a5' in name and facts.get('type')=='dir']
        except mod.ftplib.error_perm as error:
            report['privateBackupRootReadable']=False
            report['privateBackupReplyCode']=str(error)[:3] if str(error)[:3].isdigit() else None
        report.update(stage='complete',ready=True)
except Exception as error:
    report.update(ready=False,errorType=type(error).__name__)
    if isinstance(error,mod.ftplib.Error):
        report['ftpReplyCode']=str(error)[:3] if str(error)[:3].isdigit() else None
        report['ftpResponse']=safe_response(error,password)
Path('reading-ftps-diagnostic.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
if not report.get('ready'):raise SystemExit(1)

# User requested a new login check after another password update.
