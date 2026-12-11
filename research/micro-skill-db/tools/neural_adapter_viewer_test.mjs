import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {readFileSync,mkdirSync} from 'node:fs';
const [html,qwen,smol,out]=process.argv.slice(2);mkdirSync(out,{recursive:true});
const browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++},yes=v=>{assert.ok(v);checks++};
try{const page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto(pathToFileURL(html).href);
for(const [dir,blocks,expected,name] of [[qwen,24,true,'qwen'],[smol,30,false,'smol']]){
 const data=JSON.parse(readFileSync(dir+'/case-0/trace.json','utf8'));
 await page.locator('#file').setInputFiles(dir+'/case-0/trace.json');
 await page.waitForFunction(n=>document.querySelector('#map').children.length===n+2,blocks);
 eq(await page.locator('#stage').getAttribute('max'),String(15*blocks+2));
 await page.locator('#fidelityFile').setInputFiles(dir+'/fidelity.json');
 await page.waitForFunction(()=>document.querySelector('#fidelityStatus').textContent.startsWith('Matched receipt:'));
 yes((await page.locator('#fidelityStatus').textContent()).includes(expected?'case passed':'case FAILED'));
 await page.locator('#map button').last().click();yes((await page.locator('#stats').textContent()).includes(blocks+':output_norm'));
 await page.locator('#stage').evaluate(e=>{e.value=e.max;e.dispatchEvent(new Event('input'))});
 yes((await page.locator('#stats').textContent()).includes(blocks+':logits'));
 eq(await page.locator('#attention table tr').count(),20);
 eq(await page.locator('#inspectScalar').isDisabled(),true);
 await page.screenshot({path:out+'/'+name+'-trace.png',fullPage:true});
 if(name==='smol'){await page.setViewportSize({width:390,height:844});await page.screenshot({path:out+'/smol-mobile.png',fullPage:true});yes(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))}
}
await page.locator('#fidelityFile').setInputFiles(qwen+'/fidelity.json');await page.waitForFunction(()=>document.querySelector('#fidelityStatus').textContent.startsWith('No independent receipt matched'));checks++;
eq(errors,[]);console.log(JSON.stringify({checks,scope:'actual qualified Qwen and failed SmolLM2 evidence, dynamic stage navigation, mismatched receipt and mobile'}));
}finally{await browser.close()}
