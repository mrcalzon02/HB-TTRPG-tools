import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
import {readFileSync,mkdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const [html,receipt,out]=process.argv.slice(2);mkdirSync(out,{recursive:true});
const a=JSON.parse(readFileSync(receipt,'utf8')),browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;
const eq=(x,y)=>{assert.deepEqual(x,y);checks++},yes=x=>{assert.ok(x);checks++};
try{const p=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(pathToFileURL(html).href);
await p.locator('#file').setInputFiles(receipt);await p.waitForFunction(()=>document.querySelector('#identity').textContent.includes('12 full-logit capture gates'));
eq(await p.locator('#models tr').count(),3);eq(await p.locator('#cases tr').count(),12);
for(let i=0;i<3;i++){const row=a.models[i];eq(await p.locator('#models tr').nth(i).locator('td').nth(3).textContent(),row.instrumentationPassed?'Passed':'FAILED');await p.locator('#specimen').selectOption(String(i));for(let j=0;j<2;j++){await p.locator('#case').selectOption(String(j));for(const k of ['initial','afterSourceText']){await p.locator('#prefix').selectOption(k);const detail=await p.locator('#detail').textContent();yes(detail.includes(row.transfer[j][k].traceSha256));yes(detail.includes(row.transfer[j][k].passed?'PASSED':'FAILED'));}}}
await p.locator('#mode').selectOption('chat');eq(await p.locator('#cases tr').count(),6);await p.locator('#mode').selectOption('raw');eq(await p.locator('#cases tr').count(),6);
await p.screenshot({path:out+'/scale-comparison-desktop.png',fullPage:true});await p.setViewportSize({width:390,height:844});await p.screenshot({path:out+'/scale-comparison-mobile.png',fullPage:true});yes(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));eq(errors,[]);console.log(JSON.stringify({checks,scope:'actual cross-scale audited corpus, all 12 capture gates, raw/chat filters and mobile'}));
}finally{await browser.close()}
