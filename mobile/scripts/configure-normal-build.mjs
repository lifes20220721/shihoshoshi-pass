import fs from 'node:fs';
import {validateReviewConfig} from '../src/reviewer-access.mjs';

const root = new URL('../', import.meta.url);
const release = JSON.parse(fs.readFileSync(new URL('normal-release.json', root)));
const config = JSON.parse(fs.readFileSync(new URL('review-access.public.json', root)));
if (release.package !== 'com.shihoshoshipass.app' || release.versionCode !== 5 ||
    release.versionName !== '1.2.0' || release.referralTrialEnabled !== false ||
    release.connectionTestEnabled !== false) throw Error('Unexpected approved normal release');
const review = config.shihoshoshi?.reviewAccess;
if (!validateReviewConfig(review) || review.endpoint !== 'https://xs968799.xsrv.jp/pass-review' ||
    review.issuer !== review.endpoint) throw Error('Expected existing reviewer configuration');
config.shihoshoshi.referralTrialEnabled = false;
config.shihoshoshi.connectionTestEnabled = false;
fs.writeFileSync(new URL('store-config.local.json', root), JSON.stringify(config, null, 2) + '\n', {mode:0o600});
console.log('Normal build configured: reviewer preserved; connection UI and referral benefits disabled.');
