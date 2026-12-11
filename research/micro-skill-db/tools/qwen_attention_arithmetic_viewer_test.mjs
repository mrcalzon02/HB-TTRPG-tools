import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
import {readFileSync,mkdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const [html,receipt,out]=process.argv.slice(2);mkdirSync(out,{recursive:true});
const a=JSON.parse(readFileSync(receipt,'utf8')),browser=await chromium.launch({headless:false,args:['--no-sandbox']});let checks=0;
const eq=(x,y)=>{assert.deepEqual(x,y);checks++},yes=x=>{assert.ok(x);checks++};
try{
 const p=await browser.newPage({viewport:{width:1440,height:1100}}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(pathToFileURL(html).href);
 await p.locator('#arithmeticFile').setInputFiles(receipt);await p.waitForFunction(()=>document.querySelector('#arithmeticStatus').textContent.includes('22 audited captures'));
 eq(await p.locator('#arithmeticCapture option').count(),22);eq(await p.locator('#arithmeticHead option').count(),14);
 eq(await p.locator('#arithmeticRows tr').count(),4);
 const matrix=()=>p.locator('#arithmeticRows tr').evaluateAll(rs=>rs.map(r=>Array.from(r.cells).slice(1).map(c=>c.textContent)));
 const expected=(r,h,k)=>r[k][h].map((row,i)=>row.map((v,j)=>j>i?'—':(v===0?'0':Number(v).toPrecision(6))+(k==='probabilityDelta'&&r.scoreDelta[h][i][j]===0&&v!==0?'*':'')));
 const row=a.cases[0].arms[6];
 eq(await matrix(),expected(row,7,'scoreDelta'));
 await p.locator('#arithmeticMetric').selectOption('probabilityDelta');eq(await matrix(),expected(row,7,'probabilityDelta'));
 const flat=a.cases.flatMap(c=>c.arms);let target=null;
 for(let i=0;i<flat.length&&!target;i++)for(let h=7;h<14;h++)if(flat[i].probabilityDelta[h].some((q,j)=>q.some((v,k)=>k<=j&&v!==0&&flat[i].scoreDelta[h][j][k]===0))){target=[i,h];break}
 yes(target);await p.locator('#arithmeticCapture').selectOption(String(target[0]));await p.locator('#arithmeticHead').selectOption(String(target[1]));
 yes((await matrix()).flat().some(v=>v.endsWith('*')));eq(await matrix(),expected(flat[target[0]],target[1],'probabilityDelta'));
 await p.screenshot({path:out+'/softmax-redistribution.png',fullPage:true});
 await p.locator('#arithmeticHead').selectOption('0');eq(await matrix(),expected(flat[target[0]],0,'probabilityDelta'));
 await p.setViewportSize({width:390,height:844});await p.screenshot({path:out+'/arithmetic-mobile.png',fullPage:true});yes(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));eq(errors,[]);
 console.log(JSON.stringify({checks,scope:'actual signed score and probability matrices, redistribution markers, masks and mobile'}));
}finally{await browser.close()}
