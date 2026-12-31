'use strict';
const fs=require('fs'),assert=require('node:assert/strict'),crypto=require('crypto');
const baseline=require('../scripts/layout-baseline.json');
const changed=new Set(['index.html','styles.css','guides.css','service-worker.js',...require('../scripts/reading-pages.json'),'privacy.html','contact.html','sources.html']);
let protectedCount=0;
for(const row of baseline.files){if(changed.has(row.path))continue;assert.equal(crypto.createHash('sha256').update(fs.readFileSync(row.path)).digest('hex'),row.sha256,'Protected content changed: '+row.path);protectedCount++;}
const contract=require('../scripts/layout-content-contract.json');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const after=fs.readFileSync('index.html','utf8');
const buttons=html=>[...html.matchAll(/<button\b([^>]*)>([\s\S]*?)<\/button>/g)].filter(m=>/onclick=/.test(m[1])).map(m=>({handler:m[1].match(/onclick="([^"]+)"/)[1],label:m[1].match(/aria-label="([^"]+)"/)?.[1]||m[2].replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim()}));
assert.deepEqual(buttons(after),contract.homeButtons,'All existing button actions and accessible names stay unchanged');
for(const name of [...require('../scripts/reading-pages.json'),'contact.html','sources.html','privacy.html']){
 const normalize=s=>s.replace(/guides\.css\?v=[a-f0-9]+/g,'guides.css');
 assert.equal(sha(normalize(fs.readFileSync(name,'utf8'))),contract.articleHtmlSha256[name],name+': article/metadata changed beyond CSS cache revision');
}
for(const name of ['mobile/src/main.mjs','mobile/src/reviewer-access.mjs','mobile/src/billing.mjs','mobile/src/backup.mjs','mobile/android-templates/PassWindowInsets.java'])assert.equal(sha(fs.readFileSync(name,'utf8')),contract.applicationSha256[name],name+': protected application behavior changed');
console.log(JSON.stringify({passed:true,protectedPublicFiles:protectedCount,unchangedArticleAndTrustBodies:17,unchangedLearningButtons:buttons(after).length,reviewerAndBillingLogicUnchanged:true},null,2));
