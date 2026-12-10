import {chromium} from 'playwright';
import {mkdirSync,readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const [html,variant,identity,out]=process.argv.slice(2);mkdirSync(out,{recursive:true});
const browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++},yes=v=>{assert.ok(v);checks++};
try{const p=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(pathToFileURL(html).href);await p.locator('#file').setInputFiles(variant);await p.waitForFunction(()=>document.querySelector('#identity').textContent.includes('0:attention_context'));
await p.locator('#first').click();yes((await p.locator('#stats').textContent()).includes('0:attention_context'));eq(await p.evaluate(()=>report.firstRecordedDivergence),'0:attention_context');
const r=JSON.parse(readFileSync(variant,'utf8'));eq(r.output.argmaxA,17);eq(r.output.argmaxB,19);
const i=r.stages.findIndex(s=>s.rmsContributionDelta?.some(row=>row.some(v=>v!==0)));yes(i>=0);await p.locator('#step').evaluate((e,i)=>{e.value=i;e.dispatchEvent(new Event('input'))},i);await p.locator('#threshold').evaluate(e=>{e.value=0;e.dispatchEvent(new Event('input'))});await p.locator('#cap').selectOption('32');const counts=await p.locator('#counts').textContent();const m=counts.match(/(\d+) \/ (\d+) nonzero changed/);yes(m&&Number(m[1])>0&&Number(m[1])<=32&&Number(m[2])>=Number(m[1]));
await p.screenshot({path:out+'/comparison-projection.png',fullPage:true});
await p.locator('#mode').selectOption('cosine');yes((await p.locator('#stats').textContent()).includes('Cosine:'));await p.screenshot({path:out+'/comparison-cosine.png',fullPage:true});
await p.locator('#mode').selectOption('norm');yes((await p.locator('#counts').textContent()).includes('no cross-pulse flow edges'));await p.screenshot({path:out+'/comparison-norms.png',fullPage:true});
await p.setViewportSize({width:390,height:844});await p.screenshot({path:out+'/comparison-mobile.png',fullPage:true});yes(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
await p.locator('#file').setInputFiles(identity);await p.waitForFunction(()=>document.querySelector('#identity').textContent.includes('first divergence none'));await p.locator('#mode').selectOption('delta');yes((await p.locator('#counts').textContent()).includes('16 exact-zero cubes omitted'));eq(await p.evaluate(()=>report.output.jensenShannonNats),0);
eq(errors,[]);console.log(JSON.stringify({checks,scope:'real comparison artifact, identity control, headed desktop/mobile proof'}));}finally{await browser.close()}
