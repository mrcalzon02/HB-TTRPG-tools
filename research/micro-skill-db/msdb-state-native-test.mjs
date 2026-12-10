/** Independent CLI process handoff test for exact evolutionary search state. */
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import * as fs from 'node:fs';
import * as path from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';
const dir=fs.mkdtempSync(path.join(tmpdir(),'msdb-state-native-'));
const source=path.join(dir,'source'),worker=path.join(dir,'worker'),empty=path.join(dir,'empty');
const digest=x=>createHash('sha256').update(x).digest('hex'),json=JSON.stringify;
let checks=0,processes=0;
function eq(a,b){assert.deepEqual(a,b);checks++}
function cli(module,args,failure){const file=fileURLToPath(new URL(module,import.meta.url));const r=spawnSync(process.execPath,[file,...args],{encoding:'utf8',timeout:120000,maxBuffer:16*1024*1024});processes++;if(r.error)throw r.error;eq(r.signal,null);if(failure){eq(r.status,1);assert.match(r.stderr,failure);checks++;return}assert.equal(r.status,0,r.stderr||r.stdout);checks++;return JSON.parse(r.stdout)}
const ext=(...args)=>cli('msdb-extension.mjs',args),state=(...args)=>cli('msdb-vector-resume.mjs',args),bundle=(...args)=>cli('msdb-state-bundle.mjs',args);
const file=name=>path.join(dir,name+'.json'),put=(name,value)=>{const f=file(name);fs.writeFileSync(f,json(value),{flag:'wx'});return f},read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
try{
const bit={type:'boolean',shape:[],encoding:'bit'},inputs=[bit,bit],provenance={origin:'authored',source:'independent native CLI truth table'},common={provenance,inputs,output:bit};
const leaf=ext('--register',source,'macro.ext.handoff_eq@1',put('leaf',{...common,description:'Equality leaf',nodes:[{id:'eq',op:'eq',args:['in:0','in:1']}],result:'node:eq',examples:[{args:[true,true],expected:true}]}));
const child={...common,nodes:[{id:'eq',op:'call',skill:leaf.id,hash:leaf.hash,args:['in:0','in:1']}]};
const xnor=ext('--register',source,'macro.ext.handoff_xnor@1',put('xnor',{...child,description:'XNOR',result:'node:eq',examples:[{args:[true,false],expected:false}]}));
const xor=ext('--register',source,'macro.ext.handoff_xor@1',put('xor',{...child,description:'XOR',nodes:[...child.nodes,{id:'not',op:'not',args:['node:eq']}],result:'node:not',examples:[{args:[true,false],expected:true}]}));
const c={inputs,outputs:[{name:'xor',port:bit,tolerance:1e-9,reference:xor.id,referenceHash:xor.hash},{name:'xnor',port:bit,tolerance:1e-9,reference:xnor.id,referenceHash:xnor.hash}],layers:[{weights:[[Math.PI,Math.PI],[-Math.PI,-Math.PI],[Math.PI,Math.PI],[0,0]],bias:[0,0,0,0],activation:'cos'},{weights:[[-.25,-.25,0,0],[.25,.25,0,0]],bias:[.5,.5],activation:'identity'}]};
const spec=put('seed-spec',{seeds:[c],settings:{seed:9876,generations:8,maxCandidates:192}}),initial=file('initial'),mid=file('mid'),whole=file('whole'),packed=file('packed'),restored=file('restored'),final=file('final'),again=file('again');
const first=state('--start',source,spec,initial);eq(first.generation,0);eq(read(initial),first);
const checkpoint=state('--advance',source,initial,mid,first.stateHash,'3');eq(checkpoint.generation,3);eq(checkpoint.attempts.length,59);const expected=checkpoint.stateHash;const {stateHash,...body}=checkpoint;eq(digest(json(body)),stateHash);
const uninterrupted=state('--advance',source,initial,whole,first.stateHash,'8');eq(uninterrupted.generation,8);eq(uninterrupted.attempts.length,136);
const exported=bundle('--pack',source,mid,expected,packed),original=fs.readFileSync(packed);eq(exported.stateHash,expected);eq(exported.references,2);
const preflight=bundle('--preflight',worker,packed,expected);eq(preflight.actions.map(a=>a.action),['publish','publish','publish']);eq(ext('--audit',worker).items.length,0);
const imported=bundle('--unpack',worker,packed,expected,restored);eq(imported.completed.length,3);eq(fs.readFileSync(restored),fs.readFileSync(mid));eq(imported.state,checkpoint);
const continued=state('--advance',worker,restored,final,expected,'8');eq(continued,uninterrupted);eq(fs.readFileSync(final),fs.readFileSync(whole));eq(continued.attempts.length-checkpoint.attempts.length,77);eq(continued.population[0].evidence.stats.parameters,7);
eq(state('--replay',worker,final,continued.stateHash),continued);
eq(bundle('--unpack',worker,packed,expected,restored).actions.map(a=>a.action),['reuse','reuse','reuse']);bundle('--pack',worker,restored,expected,again);eq(fs.readFileSync(again),original);
for(const args of [[false,false],[false,true],[true,false],[true,true]]){eq(ext('--run',worker,xor.id,json(args),'program').result,args[0]!==args[1]);eq(ext('--run',worker,xnor.id,json(args),'program').result,args[0]===args[1])}
const bad=read(packed);bad.state.rngState++;const corrupted=put('corrupted',bad);
cli('msdb-state-bundle.mjs',['--unpack',empty,corrupted,expected,file('invalid')],/bundle hash/);eq(ext('--audit',empty).items.length,0);
cli('msdb-state-bundle.mjs',['--preflight',empty,packed,'0'.repeat(64)],/trusted state hash/);eq(ext('--audit',empty).items.length,0);
cli('msdb-state-bundle.mjs',['--unpack',empty,packed,expected,whole],/state output conflict/);eq(ext('--audit',empty).items.length,0);
cli('msdb-vector-resume.mjs',['--advance',worker,restored,final,expected,'1'],/immutable checkpoint conflict/);eq(fs.readFileSync(final),fs.readFileSync(whole));
const audit=ext('--audit',worker);eq(audit.errors.length,0);eq(audit.items.length,3);
console.log(json({status:'passed',checks,processes,platform:process.platform,node:process.version,sourceGenerations:3,destinationGenerations:5,priorAttempts:59,continuedAttempts:77,identicalFinalBytes:true,finalStateHash:continued.stateHash,uniqueReferenceRecords:3}));
}finally{fs.rmSync(dir,{recursive:true,force:true})}
