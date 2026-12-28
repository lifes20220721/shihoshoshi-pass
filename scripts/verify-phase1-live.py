#!/usr/bin/env python3
"""Read-only HTTPS, canonicalization, metadata, sitemap and health verification."""
import argparse,concurrent.futures,hashlib,json,re,urllib.request,urllib.robotparser,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
DOMAIN='https://shihoshoshipass.com/'
class Page(HTMLParser):
 def __init__(self):super().__init__();self.title='';self.in_title=False;self.meta={};self.canonical=[];self.links=[];self.ids=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='title':self.in_title=True
  if t=='meta':self.meta[a.get('name','')]=a.get('content','')
  if t=='link' and a.get('rel')=='canonical':self.canonical.append(a.get('href'))
  if 'id' in a:self.ids.append(a['id'])
  if t=='a' and a.get('href'):self.links.append(a['href'])
 def handle_endtag(self,t):
  if t=='title':self.in_title=False
 def handle_data(self,s):
  if self.in_title:self.title+=s

def get(url):
 req=urllib.request.Request(url,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'PASS-phase1-public-verification'})
 with urllib.request.urlopen(req,timeout=45) as r:return {'status':r.status,'final':r.url,'headers':dict(r.headers),'data':r.read()}

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();report={'passed':False,'tlsVerificationDisabled':False}
 try:
  robots=get(DOMAIN+'robots.txt');text=robots['data'].decode();assert 'Sitemap: '+DOMAIN+'sitemap.xml' in text
  rp=urllib.robotparser.RobotFileParser();rp.parse(text.splitlines())
  for path in ['','guides.html','guides.css','styles.css','app.js','js/resume.js']:assert rp.can_fetch('*',DOMAIN+path)
  sitemap=get(DOMAIN+'sitemap.xml');tree=ET.fromstring(sitemap['data']);ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
  urls=[n.text for n in tree.findall('s:url/s:loc',ns)];assert len(urls)==18 and len(set(urls))==18
  # Dates were absent before this change and are intentionally not invented.
  assert not tree.findall('s:url/s:lastmod',ns)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:responses=list(ex.map(get,urls))
  pages={};titles=set();descs=set()
  for url,r in zip(urls,responses):
   assert r['status']==200 and r['final']==url
   h=Page();h.feed(r['data'].decode());assert h.title and h.title not in titles;titles.add(h.title)
   desc=h.meta.get('description');assert desc and desc not in descs;descs.add(desc)
   assert h.canonical==[url]
   assert not re.search('noindex|nofollow',h.meta.get('robots',''),re.I)
   assert not any(k.lower()=='x-robots-tag' and re.search('noindex|nofollow',v,re.I) for k,v in r['headers'].items())
   assert 'サイト共通ナビゲーション' in r['data'].decode()
   pages[url]=(h,r)
  internal=0
  for url,(h,r) in pages.items():
   for raw in h.links:
    target=urllib.parse.urljoin(url,raw);s=urllib.parse.urlsplit(target)
    if s.netloc!='shihoshoshipass.com':continue
    base=urllib.parse.urlunsplit((s.scheme,s.netloc,s.path,'',''))
    if base in pages:
     if s.fragment:assert urllib.parse.unquote(s.fragment) in pages[base][0].ids
     internal+=1
  variants=[]
  for prefix in ['http://shihoshoshipass.com/','http://www.shihoshoshipass.com/','https://www.shihoshoshipass.com/']:
   for path in ['', 'guides.html?source=phase1', 'privacy.html']:
    r=get(prefix+path);assert r['status']==200 and r['final']==DOMAIN+path
    variants.append({'url':prefix+path,'final':r['final'],'status':r['status']})
  direct=get(DOMAIN+'index.html?source=phase1');assert direct['final']==DOMAIN+'?source=phase1'
  health=get('https://xs968799.xsrv.jp/pass-review/healthz');assert health['status']==200 and json.loads(health['data']).get('ok') is True
  report.update(passed=True,robotsAllowsPagesCssJs=True,sitemapUrls200=18,lastmodUnchanged=True,uniqueTitlesDescriptions=18,selfCanonicals=18,unintendedNoindexNofollow=False,commonNavigationPages=18,internalLinksAndFragmentsChecked=internal,normalizedVariants=variants,indexHtmlNormalized=True,healthz={'status':200,'ok':True})
 except Exception as e:report.update(errorType=type(e).__name__,reason=str(e)[:180])
 a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
 if not report['passed']:raise SystemExit(1)
if __name__=='__main__':main()
