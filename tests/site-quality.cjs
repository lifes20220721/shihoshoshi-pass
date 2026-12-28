'use strict';
const fs=require('fs'),assert=require('node:assert/strict');
const all=require('../scripts/xserver-files.json').files,readings=require('../scripts/reading-pages.json');
const pages=['index.html',...readings,'contact.html','sources.html','privacy.html'];
const titles=new Set(),descriptions=new Set();let links=0;
for(const name of pages){const html=fs.readFileSync(name,'utf8');
 const title=html.match(/<title>(.*?)<\/title>/s)?.[1],description=html.match(/<meta name="description" content="([^"]+)"/)?.[1];
 assert(title&&!titles.has(title),name+': unique title');titles.add(title);
 assert(description&&!descriptions.has(description),name+': unique description');descriptions.add(description);
 assert(html.includes(`<link rel="canonical" href="https://shihoshoshipass.com/${name==='index.html'?'':name}">`),name+': canonical');
 assert(!/<meta[^>]+name="robots"[^>]+(?:noindex|nofollow)/i.test(html));
 const nav=html.match(/<nav class="site-nav".*?<\/nav>/s)?.[0];assert(nav,name+': common nav');
 for(const href of ['./','guides.html','exam.html','study-method.html','guides.html#subjects','contact.html','privacy.html','sources.html'])assert(nav.includes(`href="${href}"`),name+': '+href);
 for(const m of html.matchAll(/\b(?:href|src)="([^"]+)"/g)){const url=new URL(m[1],'https://shihoshoshipass.com/'+name);if(url.origin!=='https://shihoshoshipass.com')continue;const file=url.pathname.slice(1)||'index.html';assert(all.includes(file),name+': '+m[1]);if(url.hash)assert(fs.readFileSync(file,'utf8').includes(`id="${decodeURIComponent(url.hash.slice(1))}"`),name+': fragment '+m[1]);links++;}
 if(readings.includes(name)){const related=html.match(/<aside class="guide-related".*?<\/aside>/s)?.[0];assert(related);assert.equal((related.match(/class="next-reason"/g)||[]).length,3,name+': reasons for three related articles');}
 if(name!=='install.html')assert(!/テスト配信|近日公開|準備中/.test(html),name+': no incomplete-site messaging');
}
const sitemap=fs.readFileSync('sitemap.xml','utf8');assert(!/<lastmod>/.test(sitemap),'No invented modification dates');
assert.equal((sitemap.match(/<loc>/g)||[]).length,pages.length);
const privacy=fs.readFileSync('privacy.html','utf8');for(const term of ['Cookie','第三者配信','過去のアクセス','広告Cookie','パーソナライズド広告を無効','myadcenter.google.com','localStorage','エックスサーバー','問い合わせへの回答'])assert(privacy.includes(term),term);
console.log(JSON.stringify({passed:true,pages:pages.length,internalLinksAndFragmentsChecked:links,uniqueMetadata:true,commonNavigation:true,relatedReasons:true,lastmodUnchanged:true},null,2));
