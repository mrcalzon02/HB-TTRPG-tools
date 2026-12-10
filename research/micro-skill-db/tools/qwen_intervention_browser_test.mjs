import {chromium} from 'playwright';
import {readFileSync,readdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const [patch,root,out]=process.argv.slice(2);
const expected=JSON.parse(readFileSync(patch,'utf8')),browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;
const yes=(v,m)=>{assert.ok(v,m);checks++},eq=(a,b)=>{assert.deepEqual(a,b);checks++};
try{
const page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto('http://127.0.0.1:8765/');
await page.locator('#overlayFile').setInputFiles(patch);
await page.waitForFunction(()=>document.querySelector('#overlayStatus').textContent.startsWith('Loaded'));
eq(await page.locator('#enableOverlay').isChecked(),false);await page.locator('#enableOverlay').check();
await page.locator('#prompt').fill('1+2=');await page.locator('#run').click();
await page.waitForFunction(()=>document.querySelector('#recordedOverlay').textContent.startsWith('Recorded experimental execution'),{},{timeout:240000});
const d=readdirSync(root);eq(d.length,1);const r=JSON.parse(readFileSync(root+'/'+d[0]+'/session.json','utf8'));
eq(r.prompt,'1+2=');eq(r.intervention.affectedScalars,expected.affectedScalars);yes(r.intervention.applied[0].changedScalars>0,'actual modified values');eq(r.intervention.applied[0].factor,expected.edits[0].factor);
await page.locator('#stage').evaluate(e=>{e.value=2;e.dispatchEvent(new Event('input'))});
await page.locator('#inspectScalar').click();
await page.waitForFunction(()=>document.querySelector('#scalarStatus').textContent.includes('256 actual products'),{},{timeout:120000});
yes((await page.locator('#scalarStatus').textContent()).includes('256 zero products'),'ablated live slice verified');
yes(await page.locator('#downloadScalar').isEnabled(),'receipt export available');
const denied=await page.evaluate(async()=>{const r=await fetch('/inspect',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sessionId:'../',pulse:0,stage:'0:attn_q',row:0,col:0,rows:16,cols:16})});return r.status});eq(denied,400);
await page.screenshot({path:out+'/overlay-desktop.png',fullPage:true});
await page.setViewportSize({width:390,height:844});await page.screenshot({path:out+'/overlay-mobile.png',fullPage:true});yes(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'mobile overflow');
await page.locator('#clearOverlay').click();eq(await page.locator('#enableOverlay').isChecked(),false);yes((await page.locator('#overlayStatus').textContent()).includes('Original model only'),'draft cleared');yes((await page.locator('#recordedOverlay').textContent()).includes('Recorded experimental execution'),'clearing draft does not relabel past execution');eq(errors,[]);console.log(JSON.stringify({checks,scope:'headed live editor-to-inference integration, explicit opt-in and immutable trace label'}));
}finally{await browser.close()}
