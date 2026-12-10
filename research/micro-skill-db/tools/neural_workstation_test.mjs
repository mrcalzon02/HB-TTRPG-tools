import {chromium} from 'playwright';
import {mkdirSync,readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const [atlas,out]=process.argv.slice(2);mkdirSync(out,{recursive:true});
const browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;const yes=(v,m)=>{assert.ok(v,m);checks++},eq=(a,b)=>{assert.deepEqual(a,b);checks++};
try{
const p=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:8765/workstation');await p.locator('#file').setInputFiles(atlas);await p.waitForFunction(()=>document.querySelector('#counts').textContent.includes('630,167,424'));
const counts=await p.evaluate(()=>{let n=0;for(const t of data.tensors)for(const cap of [100,400,1600]){const b=tileBins(t,cap);if(b.length>cap||b.reduce((s,x)=>s+x.count,0)!==t.count)throw Error('tile conservation '+t.name);n++}return n});eq(counts,873);
const before=await p.evaluate(()=>JSON.stringify(world(12)));await p.locator('#focus').selectOption('7');eq(await p.evaluate(()=>JSON.stringify(world(12))),before);
await p.locator('#lod').selectOption('2');await p.locator('#cap').selectOption('100');yes((await p.locator('#counts').textContent()).includes('100 tile bins'));await p.screenshot({path:out+'/workstation-3d.png',fullPage:true});
await p.locator('#tensor').selectOption('blk.7.ffn_down.weight');await p.locator('#openEditor').click();const editor=p.frameLocator('#structural');await editor.locator('#tensor').waitFor();await p.waitForFunction(()=>document.querySelector('#structural').contentDocument?.querySelector('#tensor')?.value==='blk.7.ffn_down.weight');eq(await editor.locator('#focus').inputValue(),'7');yes(await editor.locator('#add').isEnabled(),'atlas handed off');await editor.locator('#add').click();yes((await editor.locator('#edits').textContent()).includes('blk.7.ffn_down.weight'),'draft created');await p.locator('[data-tab=overview]').click();await p.locator('#openEditor').click();yes((await editor.locator('#edits').textContent()).includes('blk.7.ffn_down.weight'),'draft preserved');
await p.locator('[data-tab=pulse]').click();const pulse=p.frameLocator('#pulse');await pulse.locator('#prompt').fill('persistent draft');await p.locator('[data-tab=overview]').click();await p.locator('[data-tab=pulse]').click();eq(await pulse.locator('#prompt').inputValue(),'persistent draft');
await p.locator('[data-tab=compare]').click();await p.frameLocator('#compare').locator('#file').waitFor();await p.locator('[data-tab=scalar]').click();await p.frameLocator('#scalar').locator('#file').waitFor();
await p.locator('[data-tab=overview]').click();eq(await p.locator('#tensor').inputValue(),'blk.7.ffn_down.weight');await p.setViewportSize({width:390,height:844});await p.screenshot({path:out+'/workstation-mobile.png',fullPage:true});yes(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'mobile overflow');
eq(errors,[]);console.log(JSON.stringify({checks,tileConservationConfigurations:counts,scope:'actual archived atlas, stable world coordinates, persistent tool tabs, headed desktop/mobile'}));
}finally{await browser.close()}
