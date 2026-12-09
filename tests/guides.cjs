'use strict';
// Crawl the deployed reading pages, including fragments, without network access.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const pages = require('../scripts/reading-pages.json');
const release = new Set(require('../scripts/xserver-files.json').files);
const sandbox = vm.createContext({self:{addEventListener(){}}});
vm.runInContext(fs.readFileSync(path.join(root,'service-worker.js'),'utf8'),sandbox);
const core = vm.runInContext('CORE_FILES',sandbox);
const home = fs.readFileSync(path.join(root,'index.html'),'utf8');
let links = 0;
for (const name of pages) {
  const html = fs.readFileSync(path.join(root,name),'utf8');
  assert(release.has(name) && core.includes('./'+name), `${name} is deployed and available offline`);
  assert(home.includes(`href="${name}"`), `${name} has a direct home-page link`);
  assert.equal((html.match(/<h1\b/g)||[]).length,1, `${name} has one article heading`);
  assert(html.includes(`<link rel="canonical" href="https://shihoshoshipass.com/${name}">`));
  assert(!/<script\b/.test(html), `${name} renders as static HTML`);
  const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(new Set(ids).size,ids.length, `${name} has unique fragment identifiers`);
  for (const [,raw] of html.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
    const url = new URL(raw,'https://shihoshoshipass.com/'+name);
    if (url.origin !== 'https://shihoshoshipass.com') continue;
    const file = decodeURIComponent(url.pathname.slice(1)) || 'index.html';
    assert(release.has(file), `${name}: ${raw} is included in the public package`);
    assert(fs.existsSync(path.join(root,file)), `${name}: ${raw} exists`);
    if (url.hash) {
      const target = fs.readFileSync(path.join(root,file),'utf8');
      assert(target.includes(`id="${decodeURIComponent(url.hash.slice(1))}"`), `${name}: ${raw} fragment exists`);
    }
    links++;
  }
}
const sitemap=fs.readFileSync(path.join(root,'sitemap.xml'),'utf8');
for(const name of pages) assert(sitemap.includes(`<loc>https://shihoshoshipass.com/${name}</loc>`));
assert(fs.readFileSync(path.join(root,'robots.txt'),'utf8').includes('Sitemap: https://shihoshoshipass.com/sitemap.xml'));
assert(core.some(u=>u.startsWith('./guides.css?v=')));
console.log(JSON.stringify({passed:true,readingPages:pages.length,internalLinksAndFragmentsChecked:links,checks:['direct home links','public release allowlist','offline cache','canonical URLs','unique anchors','sitemap']},null,2));
