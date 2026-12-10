/** Native concurrent coordinator acceptance and externally anchored prefix tests. */
import assert from 'node:assert/strict';
import {spawn,spawnSync} from 'node:child_process';
import * as fs from 'node:fs';
import * as path from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';
const dir=fs.mkdtempSync(path.join(tmpdir(),'msdb-coordinator-native-'));
const refs=path.join(dir,'refs'),ledger=path.join(dir,'ledger'),alternate=path.join(dir,'alternate'),worker=path.join(dir,'worker');
const json=JSON.stringify,file=n=>path.join(dir,n+'.json'),put=(n,v)=>{const f=file(n);fs.writeFileSync(f,json(v),{flag:'wx'});return f};
let checks=0,processes=0;
function eq(a,b){assert.deepEqual(a,b);checks++}
function cli(module,args,failure){const r=spawnSync(process.execPath,[fileURLToPath(new URL(module,import.meta.url)),...args],{encoding:'utf8',timeout:120000,maxBuffer:16*1024*1024});processes++;if(r.error)throw r.error;eq(r.signal,null);if(failure){eq(r.status,1);assert.match(r.stderr,failure);checks++;return}assert.equal(r.status,0,r.stderr||r.stdout);checks++;return JSON.parse(r.stdout)}
function concurrent(module,args){processes++;return new Promise((resolve,reject)=>{const p=spawn(process.execPath,[fileURLToPath(new URL(module,import.meta.url)),...args],{stdio:['ignore','pipe','pipe']});let stdout='',stderr='',timed=false;const timer=setTimeout(()=>{timed=true;p.kill()},120000);p.stdout.on('data',b=>{stdout+=b;if(stdout.length>16*1024*1024){timed=true;p.kill()}});p.stderr.on('data',b=>{stderr+=b;if(stderr.length>1024*1024){timed=true;p.kill()}});p.on('error',e=>{clearTimeout(timer);reject(e)});p.on('close',(status,signal)=>{clearTimeout(timer);if(timed)reject(Error('concurrent subprocess budget'));else resolve({status,signal,stdout,stderr})})})}
const ext=(...a)=>cli('msdb-extension.mjs',a),coord=(...a)=>cli('msdb-coordinator.mjs',a),anchor=(...a)=>cli('msdb-ledger-anchor.mjs',a),work=(...a)=>cli('msdb-work.mjs',a);
try{
const bit={type:'boolean',shape:[],encoding:'bit'},inputs=[bit,bit],provenance={origin:'authored',source:'concurrent coordinator fixture'},common={provenance,inputs,output:bit};
const xnor=ext('--register',refs,'macro.ext.race_xnor@1',put('xnor',{...common,description:'XNOR',nodes:[{id:'eq',op:'eq',args:['in:0','in:1']}],result:'node:eq',examples:[{args:[true,false],expected:false}]}));
const xor=ext('--register',refs,'macro.ext.race_xor@1',put('xor',{...common,description:'XOR',nodes:[{id:'eq',op:'eq',args:['in:0','in:1']},{id:'not',op:'not',args:['node:eq']}],result:'node:not',examples:[{args:[true,false],expected:true}]}));
const c={inputs,outputs:[{name:'xor',port:bit,tolerance:1e-9,reference:xor.id,referenceHash:xor.hash},{name:'xnor',port:bit,tolerance:1e-9,reference:xnor.id,referenceHash:xnor.hash}],layers:[{weights:[[Math.PI,Math.PI],[-Math.PI,-Math.PI],[Math.PI,Math.PI],[0,0]],bias:[0,0,0,0],activation:'cos'},{weights:[[-.25,-.25,0,0],[.25,.25,0,0]],bias:[.5,.5],activation:'identity'}]};
const spec=put('spec',{seeds:[c],settings:{seed:9876,generations:8,maxCandidates:192}}),initial=file('initial'),s=cli('msdb-vector-resume.mjs',['--start',refs,spec,initial]);
coord('--init',ledger,refs,initial,s.stateHash);coord('--init',alternate,refs,initial,s.stateHash);
const a=coord('--assign',ledger,refs,'a','worker-a','3',file('a')),prefix=anchor('--capture',ledger,refs,file('prefix'));eq(prefix.events,2);
coord('--assign',alternate,refs,'other','worker-c','3',file('alternate-job'));
cli('msdb-ledger-anchor.mjs',['--verify',alternate,refs,file('prefix'),prefix.anchorHash],/anchored prefix changed/);
const b=coord('--assign',ledger,refs,'b','worker-b','3',file('b'));
eq(anchor('--verify',ledger,refs,file('prefix'),prefix.anchorHash).currentEvents,3);
const ra=work('--execute',worker,file('a'),a.assignmentHash,file('ra')),rb=work('--execute',worker,file('b'),b.assignmentHash,file('rb'));eq(ra.state.stateHash,rb.state.stateHash);
const results=await Promise.all([concurrent('msdb-coordinator.mjs',['--receive',ledger,refs,file('ra')]),concurrent('msdb-coordinator.mjs',['--receive',ledger,refs,file('rb')])]);
eq(results.map(x=>x.signal),[null,null]);eq(results.map(x=>x.status).sort(),[0,1]);const loser=results.find(x=>x.status===1);assert.match(loser.stderr,/concurrent ledger update|stale work assignment/);checks++;
const post=coord('--status',ledger,refs);eq(post.events,4);eq(post.generation,3);eq(post.jobs.map(x=>x.status).sort(),['accepted','stale']);eq(post.head,ra.state.stateHash);eq(anchor('--verify',ledger,refs,file('prefix'),prefix.anchorHash).currentEvents,4);
const accepted=post.jobs.find(x=>x.status==='accepted').job;eq(coord('--receive',ledger,refs,file(accepted==='a'?'ra':'rb')).status,'already-accepted');eq(coord('--status',ledger,refs).events,4);
const latest=anchor('--capture',ledger,refs,file('latest'));eq(latest.events,4);eq(anchor('--verify',ledger,refs,file('latest'),latest.anchorHash).status,'verified');
const tail=path.join(ledger,'event-0003.json'),saved=path.join(dir,'saved-tail.json');fs.renameSync(tail,saved);try{eq(coord('--status',ledger,refs).events,3);cli('msdb-ledger-anchor.mjs',['--verify',ledger,refs,file('latest'),latest.anchorHash],/truncated below trusted anchor/)}finally{fs.renameSync(saved,tail)}
cli('msdb-ledger-anchor.mjs',['--verify',ledger,refs,file('latest'),'0'.repeat(64)],/trusted anchor hash/);eq(anchor('--verify',ledger,refs,file('latest'),latest.anchorHash).head,post.head);
console.log(json({status:'passed',checks,processes,competingProcesses:2,accepted:1,rejected:1,ledgerEvents:4,alternateHistoryRejected:true,truncationRejected:true,head:post.head}));
}finally{fs.rmSync(dir,{recursive:true,force:true})}
