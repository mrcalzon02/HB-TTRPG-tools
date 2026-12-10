import {chromium} from 'playwright';
import {readFileSync,mkdirSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const [html,atlas,out]=process.argv.slice(2);
assert.ok(html&&atlas&&out);
mkdirSync(out,{recursive:true});
const browser=await chromium.launch({headless:false,args:['--no-sandbox']});
let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++},yes=v=>{assert.ok(v);checks++};
try{
const page=await browser.newPage({viewport:{width:1440,height:960},acceptDownloads:true});
const errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto(pathToFileURL(html).href);
yes((await page.locator('#identity').textContent()).includes('630,167,424'));
const invariant=await page.evaluate(()=>{let max=0;for(let focus=0;focus<24;focus++)for(const [b,f] of [[0,0],[3,4],[23,23]])for(const budget of [32,96,128]){const v=viewport(base,focus,b,f,3,budget);if(v.nodes.length>budget)throw Error('node cap');const c=v.nodes.filter(n=>n.type!=='tensor').reduce((s,n)=>s+n.count,0);if(c!==base.weightCount)throw Error('aggregate count');const ids=new Set(v.nodes.map(n=>n.id));if(!v.edges.every(e=>ids.has(e.from)&&ids.has(e.to)))throw Error('dangling edge');max=Math.max(max,v.nodes.length)}return max});
yes(invariant<=128);
await page.locator('#file').setInputFiles(atlas);
await page.waitForFunction(()=>document.querySelector('#source').textContent.includes('Measured atlas loaded'));
yes(await page.locator('#add').isEnabled());
await page.locator('#detail').evaluate(e=>{e.value=1;e.dispatchEvent(new Event('input'))});
await page.locator('svg g[data-node="blk.11.attn_q.weight"]').click();
eq(await page.locator('#tensor').inputValue(),'blk.11.attn_q.weight');
await page.locator('#focus').evaluate(e=>{e.value=12;e.dispatchEvent(new Event('input'))});
await page.locator('#add').click();
yes((await page.locator('#edits').textContent()).includes('blk.12.attn_q.weight'));
await page.locator('#add').click();yes((await page.locator('#error').textContent()).includes('Duplicate tile'));
await page.locator('#factor').fill('-1');await page.locator('#col').fill('1');await page.locator('#col').dispatchEvent('change');await page.locator('#add').click();
eq(await page.locator('#edits .edit').count(),2);
const downloadPromise=page.waitForEvent('download');await page.locator('#export').click();const download=await downloadPromise;await download.saveAs(out+'/overlay.json');
const p=JSON.parse(readFileSync(out+'/overlay.json','utf8'));eq(p.edits.length,2);eq(p.edits.map(x=>x.factor),[0,-1]);eq(p.modelSha256,JSON.parse(readFileSync(atlas,'utf8')).sha256);
await page.locator('#mode').selectOption('tile_mean');
await page.screenshot({path:out+'/viewer-desktop.png',fullPage:true});
await page.setViewportSize({width:390,height:844});await page.screenshot({path:out+'/viewer-mobile.png',fullPage:true});
yes(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
await page.locator('#clear').click();yes(await page.locator('#export').isDisabled());
eq(errors,[]);console.log(JSON.stringify({checks,maxVisibleNodes:invariant,scope:'headed Chromium desktop/mobile screenshots; real measured atlas input and overlay export'}))
}finally{await browser.close()}
