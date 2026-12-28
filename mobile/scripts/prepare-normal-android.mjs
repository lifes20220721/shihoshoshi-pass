import fs from 'node:fs';
const root = new URL('../', import.meta.url);
const release = JSON.parse(fs.readFileSync(new URL('normal-release.json', root)));
if (release.package !== 'com.shihoshoshipass.app' || release.versionCode !== 8 ||
    release.versionName !== '1.2.2' || release.referralTrialEnabled !== false ||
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

// Verify the generated native project, not merely the generator source.
const config = JSON.parse(fs.readFileSync(new URL('native/shihoshoshi/android/app/src/main/assets/capacitor.config.json', root)));
if (config.plugins?.SystemBars?.insetsHandling !== 'disable') throw Error('Competing Capacitor inset handling');
const activity = fs.readFileSync(new URL('native/shihoshoshi/android/app/src/main/java/com/shihoshoshipass/app/MainActivity.java', root), 'utf8');
const install = 'com.pass.shared.PassWindowInsets.install(getWindow());';
if (activity.split(install).length !== 2 || activity.indexOf(install) < activity.indexOf('super.onCreate(state);')) throw Error('Expected one native inset installation after bridge creation');
const installed = fs.readFileSync(new URL('native/shihoshoshi/android/app/src/main/java/com/pass/shared/PassWindowInsets.java', root));
const expected = fs.readFileSync(new URL('android-templates/PassWindowInsets.java', root));
if (!installed.equals(expected)) throw Error('Native inset implementation differs from tested source');
console.log('Generated native inset ownership, lifecycle and implementation verified.');
