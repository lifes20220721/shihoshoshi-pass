'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const {chromium} = require('playwright');
const root = path.resolve(__dirname,'..');
const readings = require('../scripts/reading-pages.json');
const qualityPages=['index.html',...readings,'contact.html','sources.html','privacy.html'];
const mime = {'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.webmanifest':'application/manifest+json','.png':'image/png'};
const server = http.createServer((req,res)=>{
  const name=decodeURIComponent(new URL(req.url,'http://localhost').pathname).replace(/^\/+/, '')||'index.html';
  const file=path.join(root,name);
  if(name.split('/').includes('..')||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404).end();return;}
  res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream'});
  fs.createReadStream(file).pipe(res);
});
(async()=>{
  await new Promise((resolve,reject)=>{server.on('error',reject);server.listen(0,'127.0.0.1',resolve);});
  let browser;
  try {
    browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
    const context=await browser.newContext({viewport:{width:390,height:844}});
    const page=await context.newPage();const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('response',r=>{if(r.status()>=400)errors.push(`${r.status()} ${r.url()}`)});
    const base=`http://127.0.0.1:${server.address().port}/`;
    await page.goto(base);await page.waitForFunction(()=>typeof startQuiz==='function');
    await page.getByRole('button',{name:'✏️ 問題を解く',exact:true}).click();
    await page.locator('#options button').first().click();
    await page.evaluate(()=>show('home'));
    const saved=await page.evaluate(()=>Object.fromEntries(Object.entries(localStorage)));
    await page.locator('#learning-guides a[href="exam.html"]').click();
    assert((await page.title()).includes('司法書士試験の概要'));
    await page.locator('a[href="#section-1"]').click();
    assert(new URL(page.url()).hash==='#section-1');
    await page.locator('.guide-related a[href="./"]').click();
    await page.waitForFunction(()=>typeof renderStats==='function');
    assert.deepEqual(await page.evaluate(()=>Object.fromEntries(Object.entries(localStorage))),saved,'reading navigation preserves all study data');
    for(const width of [360,390,1280]) {
      await page.setViewportSize({width,height:900});
      for(const file of qualityPages) {
        assert.equal((await page.goto(base+file)).status(),200);
        assert.equal(await page.locator('h1').count(),1);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),`${file} has no overflow at ${width}px`);
      }
    }
    const staticContext=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
    const staticPage=await staticContext.newPage();
    for(const file of readings){await staticPage.goto(base+file);assert(await staticPage.locator('main h1').isVisible());assert(await staticPage.locator('.guide-sources').isVisible());}
    fs.mkdirSync(path.join(root,'test-results'),{recursive:true});
    await staticPage.goto(base+'guides.html');await staticPage.screenshot({path:path.join(root,'test-results/guides-mobile.png'),fullPage:true});
    await page.goto(base+'exam.html');await page.screenshot({path:path.join(root,'test-results/exam-desktop.png'),fullPage:true});
    await page.evaluate(()=>navigator.serviceWorker.ready);
    await context.setOffline(true);await page.goto(base+'civil-law.html');
    assert(await page.locator('main h1').isVisible(),'article is available offline');
    assert.equal(await page.evaluate(()=>getComputedStyle(document.body).margin),'0px','article CSS is available offline');
    await context.setOffline(false);
    assert.deepEqual(errors,[]);
    console.log(JSON.stringify({passed:true,readingPages:readings.length,viewports:[360,1280],javascriptDisabled:true,historyPreserved:true,checks:['home-to-article and back','table of contents','no horizontal overflow','no asset errors','static content without JavaScript']},null,2));
  } finally {if(browser)await browser.close();await new Promise(resolve=>server.close(resolve));}
})().catch(e=>{console.error(e);process.exitCode=1});
