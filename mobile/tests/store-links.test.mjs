import {test} from 'node:test';
import assert from 'node:assert/strict';
import {openRelatedPlayPage} from '../src/store-links.mjs';
const url = 'https://play.google.com/store/apps/details?id=com.gyoseishoshipass.app&referrer=utm_source%3Dshihoshoshi_pass%26utm_medium%3Dapp';

test('Android related button calls store plugin with exact app ID and decoded referrer', async()=>{
  const calls=[];
  await openRelatedPlayPage(url,{native:true,platform:'android',plugin:{open:async x=>calls.push(x)},openExternal:()=>assert.fail('Browser must not be used first')});
  assert.deepEqual(calls,[{packageId:'com.gyoseishoshipass.app',referrer:'utm_source=shihoshoshi_pass&utm_medium=app'}]);
});
test('Web and iOS preserve HTTPS external opening',async()=>{
  for(const opts of [{native:false,platform:'web'},{native:true,platform:'ios'}]){
    const calls=[];
    await openRelatedPlayPage(url,{...opts,plugin:{open:()=>assert.fail('Android plugin')},openExternal:async u=>calls.push(u)});
    assert.deepEqual(calls,[url]);
  }
});
test('Native errors are surfaced without a second browser launch',async()=>{
  await assert.rejects(openRelatedPlayPage(url,{native:true,platform:'android',plugin:{open:async()=>{throw Error('No handler')}},openExternal:()=>assert.fail('Native already owns fallback')}));
});
test('Related link bridge cannot launch arbitrary sites or packages',async()=>{
  for(const href of ['https://example.com/store/apps/details?id=com.gyoseishoshipass.app','market://details?id=com.gyoseishoshipass.app',url.replace('com.gyoseishoshipass.app','unknown.app'),url+'#fragment']){
    await assert.rejects(openRelatedPlayPage(href,{native:true,platform:'android',plugin:{open:()=>assert.fail('Rejected before native')},openExternal:()=>assert.fail('Rejected before browser')}));
  }
});
