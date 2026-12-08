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
