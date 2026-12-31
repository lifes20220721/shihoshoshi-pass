const fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const root=path.resolve(__dirname,'..'),out=path.join(root,'test-results/layout-live');fs.mkdirSync(out,{recursive:true});
const pages=['index.html',...require(root+'/scripts/reading-pages.json'),'privacy.html','contact.html','sources.html'];
(async()=>{const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});const errors=[],results=[];try{
 const context=await browser.newContext({viewport:{width:360,height:900}}),page=await context.newPage();
 page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
 for(const width of [360,1280]){
  await page.setViewportSize({width,height:900});
  for(const file of pages){const res=await page.goto('https://shihoshoshipass.com/'+(file==='index.html'?'':file));assert.equal(res.status(),200);assert.equal(await page.locator('h1').count(),1);assert.equal(await page.locator('.site-nav a').count(),8);if(file==='index.html'){assert.equal(await page.locator('#study-menu>button').count(),15);assert.equal(await page.locator('#home').evaluate(e=>getComputedStyle(e).backgroundColor),'rgba(0, 0, 0, 0)');assert.equal(await page.locator('.home-orientation').evaluate(e=>getComputedStyle(e).borderRadius),'16px');}assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),file+' overflow '+width);results.push({page:file,width,passed:true});
   if(['index.html','privacy.html','contact.html','sources.html'].includes(file))await page.screenshot({path:path.join(out,file.replace('.html','')+'-'+width+'.png'),fullPage:true});
  }
 }
 await page.goto('https://www.shihoshoshipass.com/');assert.equal(page.url(),'https://shihoshoshipass.com/');
 await page.getByRole('button',{name:'✏️ 問題を解く',exact:true}).click();await page.locator('#options button').first().click();await page.evaluate(()=>show('home'));
 const saved=await page.evaluate(()=>Object.fromEntries(Object.entries(localStorage)));
 await page.locator('#learning-guides a[href="exam.html"]').click();await page.locator('.site-nav a[href="./"]').click();await page.waitForFunction(()=>typeof renderStats==='function');assert.deepEqual(await page.evaluate(()=>Object.fromEntries(Object.entries(localStorage))),saved);
 await page.getByRole('button',{name:'📚 過去５年の過去問・解説',exact:true}).click();assert(await page.locator('#v15QuestionSelect').isVisible());
 for(const file of ['app-icons/icon-192.png','app-icons/apple-touch-icon.png','app-privacy/shihoshoshi.html','ads.txt']){const r=await context.request.get('https://shihoshoshipass.com/'+file);assert.equal(r.status(),200);}
 const health=await context.request.get('https://xs968799.xsrv.jp/pass-review/healthz');assert.equal(health.status(),200);assert.equal((await health.json()).ok,true);
 assert.deepEqual(errors,[]);
 const result={passed:true,pages:pages.length,viewports:[360,1280],pageViewportChecks:results.length,commonNavigation:true,noOverflow:true,historyPreserved:true,pastExamVisible:true,iconsAppPrivacyAdsHealthy:true,healthz:true,wwwCanonical:true,tlsVerificationDisabled:false};
 fs.writeFileSync(path.join(out,'result.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1});
