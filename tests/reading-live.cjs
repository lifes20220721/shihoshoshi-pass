'use strict';
// Public, isolated browser context only. Never signs in, purchases, or resets user data.
const fs=require('node:fs');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const {chromium}=require('playwright');
const pages=require('../scripts/reading-pages.json');
const base='https://shihoshoshipass.com/';
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try {
  const context=await browser.newContext({viewport:{width:390,height:844}});const page=await context.newPage();
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(base);await page.waitForFunction(()=>typeof window.startQuiz==='function');
  assert.equal(await page.locator('#learning-guides a[href]').count(),14);
  const hash=body=>crypto.createHash('sha256').update(body).digest('hex');
  const expected=JSON.parse(fs.readFileSync('reading-placement-candidate/release/manifest.json')).files.find(f=>f.path==='index.html').sha256;
  const hosts=[];
  for(const url of [base,'https://www.shihoshoshipass.com/']){
   const response=await context.request.get(url);assert.equal(response.status(),200);assert.equal(hash(await response.body()),expected);hosts.push({url,status:200,indexSha256Match:true});
  }
  await page.getByRole('button',{name:'✏️ 問題を解く',exact:true}).click();await page.locator('#options button').first().click();await page.evaluate(()=>show('home'));
  const saved=await page.evaluate(()=>Object.fromEntries(Object.entries(localStorage)));
  await page.locator('#learning-guides a[href="exam.html"]').click();assert(await page.locator('main h1').isVisible());
  await page.locator('.guide-related a[href="./"]').click();await page.waitForFunction(()=>typeof renderStats==='function');
  assert.deepEqual(await page.evaluate(()=>Object.fromEntries(Object.entries(localStorage))),saved);
  const results=[];
  for(const file of pages){const response=await page.goto(base+file);assert.equal(response.status(),200);assert(await page.locator('main h1').isVisible());assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));results.push({path:file,status:200,visible:true});}
  const health=await context.request.get('https://xs968799.xsrv.jp/pass-review/healthz');assert.equal(health.status(),200);assert.equal((await health.json()).ok,true);
  for(const path of ['app-icons/icon-192.png','app-icons/apple-touch-icon.png','privacy.html','app-privacy/shihoshoshi.html','past-exams/r800.pdf'])assert.equal((await context.request.get(base+path)).status(),200);
  await page.goto(base);await page.waitForFunction(()=>typeof v15OpenPastExam==='function');await page.evaluate(()=>v15OpenPastExam());await page.locator('#v15Reveal').click();assert((await page.locator('#v15PastAnswer').textContent()).length>50);
  assert.deepEqual(errors,[]);
  const report={passed:true,hosts,pages:results,historyPreservedInIsolatedContext:true,pastExamVisible:true,iconsAndPrivacy200:true,healthz:{status:200,ok:true},tlsVerificationDisabled:false,serverWritesByBrowser:false};
  fs.writeFileSync('reading-placement-live.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
 } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1});
