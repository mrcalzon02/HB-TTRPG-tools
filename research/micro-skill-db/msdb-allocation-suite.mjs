/** v0.52 — larger controlled shared-cosine allocation workloads.
 * Synthetic redundant seeds are intentional; no general training or continuous-domain claim.
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import {tmpdir} from 'node:os';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import * as base from './msdb.mjs';
import {createStore} from './msdb-store.mjs';
import {createExtensionStore,enginePin} from './msdb-extension.mjs';
import {start,pin as searchPin} from './msdb-vector-resume.mjs';
import {qualify} from './msdb-vector.mjs';
import {run as benchmark} from './msdb-allocation-benchmark.mjs';
import {read,write} from './msdb-vector-checkpoint.mjs';
const json=JSON.stringify,digest=x=>createHash('sha256').update(json(x)).digest('hex'),HASH=/^[a-f0-9]{64}$/;
function ok(v,m){if(!v)throw Error(m)}
const bit={type:'boolean',shape:[],encoding:'bit'};
function fixture(store,kind,sp){
const groups=kind==='pair-triple'?[[0,1],[1,2],[0,1,2]]:kind==='all-pairs-triple'?[[0,1],[0,2],[1,2],[0,1,2]]:null;ok(groups,'unknown workload');
const targets=groups.map((axes,i)=>({group:i,axes,complement:false}));targets.push({group:0,axes:groups[0],complement:true});if(groups.length===4)targets.push({group:3,axes:groups[3],complement:true});
const inputs=[bit,bit,bit],outputs=[];for(let i=0;i<targets.length;i++){const t=targets[i],nodes=[];let acc='in:'+t.axes[0];for(let j=1;j<t.axes.length;j++){nodes.push({id:'eq'+j,op:'eq',args:[acc,'in:'+t.axes[j]]},{id:'xor'+j,op:'not',args:['node:eq'+j]});acc='node:xor'+j}if(t.complement){nodes.push({id:'inv',op:'not',args:[acc]});acc='node:inv'}
const examples=Array.from({length:8},(_,mask)=>{const args=[0,1,2].map(j=>Boolean(mask&(1<<j))),parity=t.axes.reduce((v,j)=>v!==args[j],false);return {args,expected:t.complement?!parity:parity}});
const name='coord_'+i,id='macro.ext.'+kind.replaceAll('-','_')+'_'+name+'@1',ref=store.register(id,{description:'Independent parity reference '+name,provenance:{origin:'authored',source:'exhaustive three-bit truth table'},inputs,output:bit,nodes,result:acc,examples});outputs.push({name,port:bit,tolerance:1e-9,reference:ref.id,referenceHash:ref.hash})}
const weights=[],bias=[];for(const axes of groups){const w=[0,1,2].map(i=>axes.includes(i)?Math.PI:0);weights.push(w,w.map(x=>-x),[...w],[0,0,0]);bias.push(0,0,0,0)}
const final=targets.map(t=>weights.map((_,i)=>Math.floor(i/4)===t.group&&i%4<2?(t.complement?.25:-.25):0));
const config={inputs,outputs,layers:[{weights,bias,activation:'cos'},{weights:final,bias:targets.map(()=>.5),activation:'identity'}]},evidence=qualify(store,config);ok(evidence.status==='qualified-experimental-vector'&&evidence.jointCases===8,'fixture qualification failed');
const parent=start(store,[config],{seed:9876,populationSize:6,generations:2,maxCandidates:48},sp);return {kind,config,evidence,parent}}
function summarize(t){const a=t.adaptive,u=t.uniform;return {seed:t.seed,baselineParameters:t.first.winner.parameters,adaptiveParameters:a.winner.parameters,uniformParameters:u.winner.parameters,allocationDiffers:json(a.allocations)!==json(u.allocations),adaptiveAllocation:a.allocations.map(x=>x.candidates),uniformAllocation:u.allocations.map(x=>x.candidates),adaptiveEvaluated:a.evaluated,uniformEvaluated:u.evaluated,adaptiveWork:a.estimatedWork,uniformWork:u.estimatedWork,adaptiveNovel:a.novelSurvivors,uniformNovel:u.novelSurvivors,adaptiveShapes:a.distinctShapes,uniformShapes:u.distinctShapes,winner:t.winner}}
function run(make,ep,sp){let serial=0;const results=[];for(const kind of ['pair-triple','all-pairs-triple']){const store=make(kind),f=fixture(store,kind,sp),raw={islands:3,populationSize:6,generations:2,firstBudget:24,secondBudget:36,floor:4,seeds:[123,9876]},receipt=benchmark(store,f.parent,ep,sp,f.parent.stateHash,raw,()=>make('scratch-'+serial++));results.push({workload:kind,initial:f.evidence.stats,referenceCases:f.evidence.jointCases,referenceHashes:f.config.outputs.map(o=>o.referenceHash),report:receipt,trials:receipt.trials.map(summarize)})}
const trials=results.flatMap(x=>x.trials),body={schema:'msdb.allocation-suite@1',enginePin:ep,searchPin:sp,results,summary:{trials:trials.length,differentiatedAllocations:trials.filter(t=>t.allocationDiffers).length,adaptiveWins:trials.filter(t=>t.winner==='adaptive').length,uniformWins:trials.filter(t=>t.winner==='uniform').length,ties:trials.filter(t=>t.winner==='tie').length,adaptiveEvaluated:trials.reduce((n,t)=>n+t.adaptiveEvaluated,0),uniformEvaluated:trials.reduce((n,t)=>n+t.uniformEvaluated,0),adaptiveWork:trials.reduce((n,t)=>n+t.adaptiveWork,0),uniformWork:trials.reduce((n,t)=>n+t.uniformWork,0)},scope:'synthetic redundant parity networks; matched allocated budgets, not actual compute; descriptive only'};return {...body,suiteHash:digest(body)}}
function verify(make,ep,sp,receipt,expected){ok(receipt&&typeof expected==='string'&&HASH.test(expected),'trusted suite hash required');const {suiteHash,...body}=receipt;ok(suiteHash===expected&&digest(body)===expected,'trusted suite hash mismatch');ok(body.schema==='msdb.allocation-suite@1'&&body.enginePin===ep&&body.searchPin===sp,'suite fingerprint mismatch');const fresh=run(make,ep,sp);ok(json(fresh)===json(receipt),'suite replay mismatch');return fresh}
function selftest(root,make,ep,sp){let checks=0;function eq(a,b){ok(json(a)===json(b),'expected '+json(b)+' got '+json(a));checks++}const report=run(make,ep,sp);eq(report.results.map(x=>x.initial.parameters),[100,166]);eq(report.results.map(x=>x.initial.width),[4,6]);eq(report.results.map(x=>x.referenceCases),[8,8]);eq(report.summary.trials,4);eq(report.summary.adaptiveWins+report.summary.uniformWins+report.summary.ties,4);for(const w of report.results){eq(w.report.totals.adaptive.allocated,72);eq(w.report.totals.uniform.allocated,72);for(const t of w.trials){eq(t.adaptiveAllocation.reduce((n,x)=>n+x,0),36);eq(t.uniformAllocation,[12,12,12]);eq(t.adaptiveAllocation.every(x=>x>=4),true);eq(t.baselineParameters<=w.initial.parameters,true);eq(t.adaptiveParameters<=t.baselineParameters,true);eq(t.uniformParameters<=t.baselineParameters,true)}}
const file=path.join(root,'suite.json');write(file,report);eq(read(file),report);let e;try{verify(make,ep,sp,report,'0'.repeat(64))}catch(x){e=x}ok(e&&/trusted suite hash/.test(e.message),'incorrect suite hash accepted');checks++;
return {checks,workloads:report.results.map(w=>({workload:w.workload,initial:w.initial,trials:w.trials})),summary:report.summary,suiteHash:report.suiteHash}}
export {fixture,run,verify,selftest};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const [cmd,file,expected]=process.argv.slice(2),ep=enginePin(),sp=searchPin(),temp=fs.mkdtempSync(path.join(tmpdir(),'msdb-allocation-suite-'));let out;try{const make=name=>createExtensionStore(path.join(temp,name),ep,createStore,base);if(cmd==='--selftest')out=selftest(temp,make,ep,sp);else if(cmd==='--run'){ok(file,'suite output required');out=run(make,ep,sp);write(file,out)}else if(cmd==='--verify')out=verify(make,ep,sp,read(file),expected);else throw Error('use --selftest, --run OUTPUT or --verify RECEIPT TRUSTED_HASH')}finally{fs.rmSync(temp,{recursive:true,force:true})}console.log(JSON.stringify(out,null,2))}catch(e){console.error(e.message);process.exitCode=1}}
