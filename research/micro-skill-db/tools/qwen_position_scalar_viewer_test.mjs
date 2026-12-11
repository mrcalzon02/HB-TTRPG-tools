import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const [html,root]=process.argv.slice(2),browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;
const yes=x=>{assert.ok(x);checks++};
try{const p=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(pathToFileURL(html).href);
for(const pos of [0,1,3]){
 await p.locator('#file').setInputFiles(root+'/position-1-'+pos+'.json');
 await p.waitForFunction(n=>document.querySelector('#identity').textContent.includes('inspected token position '+n),pos);
 const active=pos===1;yes((await p.locator('#identity').textContent()).includes(active?'Overlay applied at inspected position':'overlay NOT applied here'));
 yes((await p.locator('#mode option[value=weights]').textContent()).includes(active?'Effective':'Stored'));
 await p.locator('#view').selectOption('edges');yes((await p.locator('#counts').textContent()).includes('92 total scalar positions'));
 if(active)await p.screenshot({path:root+'/position-scalar-edited.png',fullPage:true});
}
await p.setViewportSize({width:390,height:844});await p.screenshot({path:root+'/position-scalar-original-mobile.png',fullPage:true});yes(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));yes(errors.length===0);console.log(JSON.stringify({checks,scope:'actual position-specific scalar receipts, effective weights, 3D edges and mobile'}))
}finally{await browser.close()}
