import fs from 'node:fs';
const root = new URL('../', import.meta.url);
const release = JSON.parse(fs.readFileSync(new URL('normal-release.json', root)));
if (release.package !== 'com.shihoshoshipass.app' || release.versionCode !== 6 ||
    release.versionName !== '1.2.0' || release.referralTrialEnabled !== false ||
    release.connectionTestEnabled !== false) throw Error('Unexpected approved normal release');
const file = new URL('native/shihoshoshi/android/app/build.gradle', root);
let gradle = fs.readFileSync(file, 'utf8');
if (!gradle.includes('applicationId "com.shihoshoshipass.app"') ||
    !/^\s*versionCode 1$/m.test(gradle) || !/^\s*versionName "1.0"$/m.test(gradle)) {
  throw Error('A fresh, unchanged Android project is required');
}
gradle = gradle.replace(/^(\s*versionCode )1$/m, (_, prefix) => prefix + release.versionCode)
  .replace(/^(\s*versionName )"1.0"$/m, '$1"' + release.versionName + '"');
fs.writeFileSync(file, gradle);
console.log(`Prepared ${release.package}, versionCode ${release.versionCode}, versionName ${release.versionName}`);
