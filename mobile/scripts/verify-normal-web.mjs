import fs from 'node:fs';
const root = new URL('../', import.meta.url);
const script = fs.readFileSync(new URL('dist/shihoshoshi/app.js', root), 'utf8');
for (const flag of ['referralTrialEnabled', 'connectionTestEnabled']) {
  if (!new RegExp(flag + ':\\s*false').test(script) || new RegExp(flag + ':\\s*true').test(script)) {
    throw Error('Normal bundle must disable ' + flag);
  }
}
for (const marker of ['https://xs968799.xsrv.jp/pass-review', 'com.gyoseishoshipass.app',
  'shihoshoshi_premium', 'shihoshoshi_subscription', 'play_reviewer', 'Ed25519', 'PassStoreLinks']) {
  if (!script.includes(marker)) throw Error('Missing unchanged feature: ' + marker);
}
if (script.includes('xs366651')) throw Error('Unexpected server');
console.log('Normal web payload: both feature flags false; billing, reviewer and related link preserved.');

for(const marker of ['readingGuides','examGuide','subjectGuides','sourcePolicy','app-privacy/shihoshoshi.html#data-deletion']) {
  if(!script.includes(marker))throw Error('Missing app guide/privacy navigation: '+marker);
}
const study = fs.readFileSync(new URL('dist/shihoshoshi/study/index.html', root), 'utf8');
if(!study.includes('site-nav') || !study.includes('app-icons/') || study.includes('google-adsense-account'))throw Error('Expected revised study home without advertisement setup');
console.log('App guide links, separate privacy policies and updated bundled home verified.');

const shell=fs.readFileSync(new URL('dist/shihoshoshi/index.html',root),'utf8');
if(!shell.includes('class="pass-shihoshoshi"')||!shell.includes('app-monogram')||shell.includes('__PASS_APP_'))throw Error('Expected resolved judicial shell and brand');
if(!study.includes('id="study-menu"')||!study.includes('class="home-view"'))throw Error('Expected aligned bundled home');
console.log('Aligned app and study layout verified; reviewer/billing source unchanged.');
