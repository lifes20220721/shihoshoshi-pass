#!/usr/bin/env python3
"""Exact-manifest phase-1 update of the judicial site; verified FTPS and private backup."""
import argparse,datetime,ftplib,hashlib,importlib.util,io,json,os,re,secrets,socket,ssl,urllib.request,zipfile
from pathlib import Path,PurePosixPath
spec=importlib.util.spec_from_file_location('reading',Path(__file__).with_name('place-reading-content.py'))
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
ROOT=old.ROOT;DOMAIN=old.pre.DOMAIN;REPO=old.pre.REPO
BASE=json.loads(Path(__file__).with_name('phase1-baseline.json').read_text())
PAGES=['guides.html','about.html','how-to-use.html','install.html','exam.html','study-method.html','civil-law.html','real-estate-registration.html','company-commercial-registration.html','constitution.html','criminal-law.html','civil-procedure.html','execution-preservation.html','deposit-scrivener.html','privacy.html','contact.html','sources.html']
ORDER=['guides.css',*PAGES,'index.html','.htaccess','service-worker.js']
AD_SHA='fc6b8f669796c6f89629175569cb7ae61c7bc8b37c3c855b4e2b7d11aee433c0'
def sha(data):return hashlib.sha256(data).hexdigest()
def inspect_htaccess(data):
 text=(data or b'').decode('utf-8-sig')
 return {'existed':data is not None,'sha256':sha(data) if data is not None else None,'bytes':len(data or b''),
  'conflictingDirectives':bool(re.search(r'^\s*(?:RewriteRule|Redirect(?:Match)?|AuthType|Require\s|Header\s+.*(?:X-Robots|Link))\b',text,re.I|re.M))}
def guard(remote):
 originals={}
 for row in BASE['files']:
  data=remote.read_optional(ROOT/row['path'])
  if data is None or len(data)!=row['bytes'] or sha(data)!=row['sha256']:raise ValueError('Baseline mismatch: '+row['path'])
  originals[row['path']]=data
 ads=remote.read_optional(ROOT/'ads.txt')
 if ads is None or sha(ads)!=AD_SHA:raise ValueError('Protected ads.txt differs')
 originals['ads.txt']=ads
 originals['.htaccess']=remote.read_optional(ROOT/'.htaccess')
 return originals

def candidate(request,folder):
 run=old.pre.urllib.request.Request(f'https://api.github.com/repos/{REPO}/actions/runs/{request["ciRun"]}',headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'User-Agent':'PASS-phase1'})
 opener=urllib.request.build_opener(old.pre.SafeRedirect)
 with opener.open(run,timeout=45) as r:info=json.load(r)
 if info['head_sha']!=request['sourceCommit'] or info['conclusion']!='success' or info['name']!='Verify learning app':raise ValueError('Candidate CI is not the exact successful verification run')
 req=urllib.request.Request(f'https://api.github.com/repos/{REPO}/actions/artifacts/{request["artifactId"]}/zip',headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'User-Agent':'PASS-phase1'})
 with opener.open(req,timeout=90) as r:data=r.read(request['artifactBytes']+1)
 if len(data)!=request['artifactBytes'] or sha(data)!=request['artifactSha256']:raise ValueError('Candidate artifact digest differs')
 folder.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  if z.testzip() or len(z.namelist())!=len(set(z.namelist())):raise ValueError('Invalid archive')
  for n in z.namelist():
   p=PurePosixPath(n)
   if p.is_absolute() or '..' in p.parts or '\\' in n:raise ValueError('Unsafe archive path')
  manifest=json.loads(z.read('manifest.json'))
  if manifest['domain']!=DOMAIN or manifest['sourceCommit']!=request['sourceCommit'] or manifest['sourceDirty'] is not False:raise ValueError('Candidate source differs')
  rows=manifest['files'];expected={r['path'] for r in BASE['files']}
  if len(rows)!=95 or {r['path'] for r in rows}!=expected:raise ValueError('Unexpected public inventory')
  for row in rows:
   content=z.read('site/'+row['path'])
   if len(content)!=row['bytes'] or sha(content)!=row['sha256']:raise ValueError('Candidate file digest differs')
  prior={r['path']:r for r in BASE['files']};changed={r['path'] for r in rows if r['sha256']!=prior[r['path']]['sha256']}
  if changed!=set(ORDER)-{'.htaccess'}:raise ValueError('Unexpected phase-1 changes')
  with zipfile.ZipFile(io.BytesIO(z.read('shihoshoshi-pass.zip'))) as inner:
   if set(inner.namelist())!=expected or any(inner.read(r['path'])!=z.read('site/'+r['path']) for r in rows):raise ValueError('Inner package differs')
  z.extractall(folder)
 return manifest

def place(remote,manifest,site,batch,expected_ht,report):
 originals=guard(remote);ht=inspect_htaccess(originals['.htaccess'])
 if ht!=expected_ht or ht['conflictingDirectives']:raise ValueError('Unexpected existing .htaccess; no public write')
 body=Path(__file__).with_name('canonical-redirects.htaccess').read_bytes()+b'\n'+(originals['.htaccess'] or b'')
 payload={n:(body if n=='.htaccess' else (site/n).read_bytes()) for n in ORDER}
 remote.reserve_batch(batch)
 for n,b in originals.items():
  if b is not None:remote.store_private(batch/'backup'/DOMAIN/n,b)
 before=[{'path':n,'existed':b is not None,'sha256':sha(b) if b is not None else None,'bytes':len(b) if b is not None else None} for n,b in originals.items()]
 remote.store_private(batch/'before.json',json.dumps(before,indent=2).encode())
 report.update(backupCreated=True,backupDirectory='/home/xs968799/'+str(batch/'backup'/DOMAIN),backupExistingFiles=sum(b is not None for b in originals.values()),backupReadbackVerified=True)
 for n,b in payload.items():remote.store_private(batch/'stage'/n,b)
 if guard(remote)!=originals:raise ValueError('Site changed while preparing backup')
 journal={};report['placedFiles']=[];report['productionPublicFilesWritten']=0
 try:
  for n in ORDER:
   if remote.read_optional(ROOT/n)!=originals[n]:raise ValueError('Concurrent public change')
   row={'old':False,'new':False};journal[n]=row
   if originals[n] is not None:remote.move(ROOT/n,batch/'original'/n);row['old']=True
   remote.move(batch/'stage'/n,ROOT/n);row['new']=True
   report['productionPublicFilesWritten']+=1
   remote.public_mode(ROOT/n)
   if remote.read_optional(ROOT/n)!=payload[n]:raise ValueError('Public readback differs')
   report['placedFiles'].append(n)
  for row in manifest['files']:
   data=remote.read_optional(ROOT/row['path'])
   if data is None or sha(data)!=row['sha256'] or len(data)!=row['bytes']:raise ValueError('Final FTPS manifest differs')
  if remote.read_optional(ROOT/'ads.txt')!=originals['ads.txt'] or remote.read_optional(ROOT/'.htaccess')!=body:raise ValueError('Final protected/config readback differs')
  report.update(placementComplete=True,ftpsMatched=95,adsTxtUnchanged=True,htaccessSha256=sha(body),htaccessFtpVerified=True)
 except Exception:
  restored=[]
  rollback=['.htaccess',*ORDER]
  for n in dict.fromkeys(rollback):
   if n not in journal:continue
   row=journal[n]
   if row['new']:remote.move(ROOT/n,batch/'failed'/n)
   if row['old']:remote.move(batch/'original'/n,ROOT/n);remote.public_mode(ROOT/n)
   if remote.read_optional(ROOT/n)!=originals[n]:raise ValueError('Rollback readback differs')
   restored.append(n)
  report['rollbackRestored']=restored
  raise

def main():
 p=argparse.ArgumentParser();p.add_argument('--request',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 request=json.loads(a.request.read_text());report={'targetServer':'xs968799','ftpUser':old.FTP_ACCOUNT,'targetDocumentRoot':'/home/xs968799/shihoshoshipass.com/public_html/','productionPublicFilesWritten':0,'backupCreated':False,'placementComplete':False,'dnsOrSslChanged':False}
 try:
  if request.get('enabled') is not True:report['status']='disabled';return
  if request.get('mode') not in ('inspect','place-phase1'):raise ValueError('Unexpected request mode')
  if os.environ.get('GITHUB_REPOSITORY')!=REPO or os.environ.get('GITHUB_REF')!='refs/heads/codex/store-apps-preparation':raise ValueError('Unexpected repository/branch')
  password=os.environ.get('XSERVER_XS968799_FTP_PASSWORD')
  if not password:raise ValueError('Dedicated FTP Secret is missing')
  for host in ['sv17319.xserver.jp',DOMAIN,'www.'+DOMAIN]:
   if set(socket.gethostbyname_ex(host)[2])!={old.pre.SERVER_IP}:raise ValueError('Unexpected server/public IP')
  manifest=candidate(request,Path('phase1-candidate')) if request['mode']=='place-phase1' else None
  with old.SessionFTP(context=ssl.create_default_context(),timeout=45) as ftp:
   report['ftpStage']='connect';ftp.connect('sv17319.xserver.jp',21)
   if ftp.sock.getpeername()[0]!=old.pre.SERVER_IP:raise ValueError('Unexpected FTP peer')
   report['ftpStage']='login';reply=ftp.login(old.FTP_ACCOUNT,password);report['ftpLoginReplyCode']=reply[:3];ftp.prot_p()
   home=ftp.pwd()
   if home not in ('/','/home/xs968799','/home/xs968799/'):raise ValueError('Unexpected FTP root')
   report['ftpStage']='document-root';ftp.cwd(str(ROOT));report['resolvedDocumentRoot']=ftp.pwd();ftp.cwd(home)
   remote=old.Remote(ftp);report['ftpStage']='baseline-read';originals=guard(remote)
   ht=inspect_htaccess(originals['.htaccess']);report.update(baselineMatched=95,adsTxtUnchanged=True,existingHtaccess=ht)
   if request['mode']=='inspect':report['status']='inspected-read-only';return
   report.update(sourceCommit=request['sourceCommit'],ciRun=request['ciRun'],artifactId=request['artifactId'],artifactSha256=request['artifactSha256'])
   batch=PurePosixPath('.pass-placement')/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-phase1-'+request['sourceCommit'][:12]+'-'+secrets.token_hex(4))
   report['ftpStage']='backup-and-place';place(remote,manifest,Path('phase1-candidate/site'),batch,request['expectedHtaccess'],report)
   report['status']='placed-awaiting-https-verification'
 except Exception as error:
  report.update(status='stopped',errorType=type(error).__name__,reason=str(error) if isinstance(error,ValueError) else 'FTP/connection failure; password not logged')
  if isinstance(error,ftplib.error_perm):report['ftpReplyCode']=str(error)[:3]
 finally:
  a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
 if report['status']=='stopped':raise SystemExit(1)
if __name__=='__main__':main()
