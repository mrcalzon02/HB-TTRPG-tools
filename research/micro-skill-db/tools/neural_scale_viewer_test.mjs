import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
import {readFileSync,mkdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const [workstation,pulse,root,out]=process.argv.slice(2);mkdirSync(out,{recursive:true});
const browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;
const eq=(a,b)=>{assert.deepEqual(a,b);checks++},yes=a=>{assert.ok(a);checks++};
try{
 const p=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
 for(const [id,blocks] of [['1.5b',28],['3b',36]]){
  const dir=root+'/'+id,report=JSON.parse(readFileSync(dir+'/scale-transfer.json','utf8')),manifest=JSON.parse(readFileSync(dir+'/manifest.json','utf8'));
  await p.goto(pathToFileURL(workstation).href);await p.locator('#file').setInputFiles(dir+'/atlas.json');
  await p.waitForFunction(c=>document.querySelector('#counts').textContent.includes(c.toLocaleString('en-US')),manifest.storedScalars,{timeout:60000});
  eq(await p.locator('#focus option').count(),blocks);eq(await p.locator('#back').getAttribute('max'),String(blocks-1));yes(await p.locator('#openEditor').isDisabled());
  const configs=await p.evaluate(()=>{let k=0;for(const t of data.tensors)for(const cap of [100,400,1600]){const b=tileBins(t,cap);if(b.length>cap||b.reduce((s,x)=>s+x.count,0)!==t.count)throw Error('tile conservation '+t.name);k++}return k});
  eq(configs,manifest.tensorCount*3);
  await p.locator('#focus').selectOption(String(blocks-1));await p.locator('#lod').selectOption('2');await p.locator('#cap').selectOption('100');await p.locator('#fit').click();await p.screenshot({path:out+'/'+id+'-atlas.png',fullPage:true});
  await p.goto(pathToFileURL(pulse).href);
  await p.locator('#file').setInputFiles(dir+'/transfer/raw-add/after-source-text/trace.json');
  await p.waitForFunction(n=>document.querySelector('#map').children.length===n+2,blocks,{timeout:60000});
  eq(await p.locator('#stage').getAttribute('max'),String(15*blocks+2));await p.locator('#stage').evaluate(e=>{e.value=e.max;e.dispatchEvent(new Event('input'))});yes((await p.locator('#stats').textContent()).includes(blocks+':logits'));yes(await p.locator('#inspectScalar').isDisabled());
  await p.screenshot({path:out+'/'+id+'-inference.png',fullPage:true});await p.setViewportSize({width:390,height:844});await p.screenshot({path:out+'/'+id+'-mobile.png',fullPage:true});yes(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));await p.setViewportSize({width:1440,height:1000});
  console.log('SCALE_VIEWER_CASE',JSON.stringify({id,configs,stages:15*blocks+3,reportedFidelity:report.instrumentationPassed}));
 }
 eq(errors,[]);console.log(JSON.stringify({checks,scope:'actual larger-model full tensor atlases and transferred trace imports; read-only guard and mobile'}));
}finally{await browser.close()}
