// RAAN-0007E-2: controlled archive optimizer-state restoration; derived from RAAN-0006 (blob db341fe69421a81ca8a6108cb93fc0dcaf0a47cc).
// node scripts/raan/experiment-0007e-archive.mjs > raan-0007e-archive-rerun.json
import {readFileSync} from 'node:fs';
const prior=JSON.parse(readFileSync(new URL('../../docs/raan/experiment-0006-results.json',import.meta.url),'utf8'));
function campaign(){
"use strict";
const N=36,D=4,R=4,I=D+R,H=12,O=D,P=H*(I+1+O)+O,activeBudget=8,epochs=300,seeds=[7,19,41,83,131],phaseNames=["A","B","A"];
const assert=(x,m)=>{if(!x)throw Error(m)};
const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};};
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const clip=(v,a,b)=>Math.max(a,Math.min(b,v));
const shuffle=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const vectors=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%6)/6,y=2*Math.PI*Math.floor(i/6)/6;return [Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)];});
const edge=(n,r,task)=>{const rel=task==="A"?r:[2,3,0,1][r];let x=n%6,y=Math.floor(n/6);if(rel===0)x++;if(rel===1)x--;if(rel===2)y++;if(rel===3)y--;return ((y+6)%6)*6+(x+6)%6;};
const encode=(v,r)=>[...v,...Array.from({length:R},(_,i)=>Number(i===r))];
function fixture(seed){const r=rng(seed),train=[],val=[],test=[];for(let rel=0;rel<R;rel++){const ids=shuffle(Array.from({length:N},(_,i)=>i),r);for(let j=0;j<N;j++)(j<4?test:j<8?val:train).push([ids[j],rel]);}
 const keys=a=>new Set(a.map(p=>p.join(":")));
 assert(keys(train).size+keys(val).size+keys(test).size===N*R&&[...keys(test)].every(k=>!keys(train).has(k)&&!keys(val).has(k))&&[...keys(val)].every(k=>!keys(train).has(k)),"split leakage");
 const mk=(pairs,t)=>pairs.map(([n,rel])=>({n,rel,x:encode(vectors[n],rel),y:vectors[edge(n,rel,t)],target:edge(n,rel,t)}));
 const paths=Array.from({length:64},(_,i)=>{const [n,rel]=test[i%test.length];return {n,rels:[rel,...Array.from({length:7},()=>Math.floor(r()*R))]};});
 const initR=rng(seed+991),init=Array.from({length:P},()=>0),stride=I+1+O;
 for(let j=0;j<H;j++){for(let i=0;i<I;i++)init[j*stride+i]=(2*initR()-1)*Math.sqrt(6/(I+activeBudget));for(let k=0;k<O;k++)init[j*stride+I+1+k]=(2*initR()-1)*Math.sqrt(6/(activeBudget+O));}
 return {pairs:{train,val,test},paths,init,data:{A:{train:mk(train,"A"),val:mk(val,"A"),test:mk(test,"A")},B:{train:mk(train,"B"),val:mk(val,"B"),test:mk(test,"B")}}};
}
const modes=[
 {name:"standard8",initial:8},
 {name:"gradient_regrowth",initial:8,swap:"gradient"},
 {name:"retroactive_repopulation",initial:8,swap:"gradient",archive:true},
 {name:"retroactive_optimizer",initial:8,swap:"gradient",archive:true,restoreMoments:true}
];
function train(f,seed,mode){
 const stride=I+1+O,p=Float64Array.from(f.init),m=new Float64Array(P),v=new Float64Array(P),g=new Float64Array(P),age=new Int32Array(P),active=Array.from({length:mode.initial},(_,i)=>i),gain=new Float64Array(H).fill(1),amp=new Float64Array(H),a=new Float64Array(H),out=new Float64Array(O),err=new Float64Array(O),r=rng(seed+2048);
 const archive=new Map(),events=[],results=[];let hiddenUpdates=0,forwardNodeEvaluations=0,probeNodeEvaluations=0,ablationCandidates=0,negativeDrops=0,accepted=0,rejected=0;
 function forward(x){for(let k=0;k<O;k++)out[k]=p[H*stride+k];for(const j of active){const b=j*stride;let z=p[b+I];for(let i=0;i<I;i++)z+=p[b+i]*x[i];a[j]=Math.tanh(z);const q=a[j]*gain[j];for(let k=0;k<O;k++)out[k]+=p[b+I+1+k]*q;}forwardNodeEvaluations+=active.length;}
 function decode(x){let best=0,bd=Infinity;for(let j=0;j<N;j++){let s=0;for(let k=0;k<O;k++)s+=(x[k]-vectors[j][k])**2;if(s<bd){best=j;bd=s;}}return best;}
 function evaluate(data){let loss=0,correct=0;for(const q of data){forward(q.x);for(let k=0;k<O;k++)loss+=(out[k]-q.y[k])**2;correct+=Number(decode(out)===q.target);}return {mse:loss/(data.length*O),correct,total:data.length,accuracy:correct/data.length};}
 function rollout(task){return [2,4,8].map(depth=>{let ok=0,err2=0;for(const path of f.paths){let node=path.n,x=vectors[node].slice();for(let t=0;t<depth;t++){node=edge(node,path.rels[t],task);forward(encode(x,path.rels[t]));x=Array.from(out);}ok+=Number(decode(x)===node);for(let k=0;k<O;k++)err2+=(x[k]-vectors[node][k])**2;}return {depth,correct:ok,total:f.paths.length,accuracy:ok/f.paths.length,mse:err2/(f.paths.length*O)};});}
 function update(i){age[i]++;m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/(1-Math.pow(.9,age[i])))/(Math.sqrt(v[i]/(1-Math.pow(.999,age[i])))+1e-8);}
 function trainStep(data){g.fill(0);const cur=new Float64Array(H);for(const q of data){forward(q.x);for(let k=0;k<O;k++){err[k]=2*(out[k]-q.y[k])/(data.length*O);g[H*stride+k]+=err[k];}for(const j of active){const b=j*stride;let d=0;cur[j]+=a[j]*a[j]/data.length;for(let k=0;k<O;k++){g[b+I+1+k]+=err[k]*a[j]*gain[j];d+=err[k]*p[b+I+1+k]*gain[j];}d*=1-a[j]*a[j];g[b+I]+=d;for(let i=0;i<I;i++)g[b+i]+=d*q.x[i];}}
  for(const j of active)amp[j]=.9*amp[j]+.1*cur[j];
  let selected=active.slice();
  if(mode.mask){if(mode.mask==="random")selected=shuffle(selected,r).slice(0,4);else selected=selected.map(j=>{let s=0;for(let k=0;k<stride;k++)s+=g[j*stride+k]**2;return{j,s};}).sort((a,b)=>b.s-a.s||a.j-b.j).slice(0,4).map(q=>q.j);}
  for(const j of selected){for(let k=0;k<stride;k++)update(j*stride+k);hiddenUpdates++;}
  for(let k=0;k<O;k++)update(H*stride+k);
 }
 function ablations(data){const deltas=new Float64Array(H);for(const q of data){forward(q.x);for(const j of active){const b=j*stride;let d=0;for(let k=0;k<O;k++){const e=out[k]-q.y[k],contrib=p[b+I+1+k]*a[j]*gain[j];d+=(e-contrib)**2-e*e;}deltas[j]+=d/(data.length*O);}}ablationCandidates+=active.length;return deltas;}
 function resetNode(j){const b=j*stride;for(let k=0;k<stride;k++){p[b+k]=k>I?0:f.init[b+k];m[b+k]=v[b+k]=0;age[b+k]=0;}amp[j]=0;gain[j]=1;}
 function snapshot(j){const b=j*stride,e=b+stride;const s={weights:Array.from(p.slice(b,e))};if(mode.restoreMoments){s.first=Array.from(m.slice(b,e));s.second=Array.from(v.slice(b,e));s.age=Array.from(age.slice(b,e));}return s;}
 function restore(j,s){const b=j*stride;p.set(s.weights,b);if(mode.restoreMoments){assert(s.first.length===stride&&s.second.length===stride&&s.age.length===stride,"archive optimizer shape");m.set(s.first,b);v.set(s.second,b);age.set(s.age,b);for(let k=0;k<stride;k++)assert(p[b+k]===s.weights[k]&&m[b+k]===s.first[k]&&v[b+k]===s.second[k]&&age[b+k]===s.age[k],"exact optimizer restore");}else for(let k=0;k<stride;k++)assert(m[b+k]===0&&v[b+k]===0&&age[b+k]===0,"cold optimizer restore");}
 function dropNode(j){active.splice(active.indexOf(j),1);resetNode(j);}
 function growNode(data,drop,kind){const choices=Array.from({length:H},(_,i)=>i).filter(j=>j!==drop&&!active.includes(j));assert(choices.length>0,"candidate pool");if(kind==="random")return choices[Math.floor(r()*choices.length)];
  const grad=choices.map(()=>new Float64Array(O)),ener=new Float64Array(choices.length);
  for(const q of data){forward(q.x);for(let i=0;i<choices.length;i++){const b=choices[i]*stride;let z=f.init[b+I];for(let k=0;k<I;k++)z+=f.init[b+k]*q.x[k];z=Math.tanh(z);ener[i]+=z*z/data.length;for(let k=0;k<O;k++)grad[i][k]+=(out[k]-q.y[k])*z/data.length;}}
  probeNodeEvaluations+=choices.length*data.length;
  return choices.map((j,i)=>({j,score:Array.from(grad[i]).reduce((s,z)=>s+z*z,0)/(ener[i]+1e-12)})).sort((a,b)=>b.score-a.score||a.j-b.j)[0].j;
 }
 function check(){assert(active.length>=6&&active.length<=mode.initial&&new Set(active).size===active.length,"active count");assert(Array.from(gain).every(z=>z>=.6-1e-12&&z<=1.5+1e-12),"gain range");assert(Array.from(p).every(Number.isFinite),"finite weights");assert(archive.size<=2*H,"archive cap");}
 for(let phase=0;phase<phaseNames.length;phase++){const task=phaseNames[phase],data=f.data[task],start=evaluate(data.test),timeline=[];
  for(let ep=1;ep<=epochs;ep++){
   trainStep(data.train);
   if(mode.gain&&ep%10===0){const avg=mean(active.map(j=>Math.sqrt(amp[j])));for(const j of active){const relative=Math.sqrt(amp[j])/(avg+1e-12);const target=mode.gain==="decay"?clip(relative,.6,1):clip(relative,1,1.5);gain[j]=.8*gain[j]+.2*target;}}
   if(mode.cull&&phase===0&&[120,240].includes(ep)){
    const delta=ablations(data.train);const j=active.slice().sort((a,b)=>(mode.cull==="amplitude"?amp[a]-amp[b]:delta[a]-delta[b])||a-b)[0];
    if(mode.cull!=="negative"||delta[j]<-1e-12){if(delta[j]<0)negativeDrops++;events.push({phase:phase+1,epoch:ep,type:"cull",node:j,delta:delta[j]});dropNode(j);}else events.push({phase:phase+1,epoch:ep,type:"declined_negative_cull",best_delta:delta[j]});
   }
   if(mode.swap&&[60,120,180,240].includes(ep)){
    const delta=ablations(data.train),j=active.slice().sort((a,b)=>delta[a]-delta[b]||a-b)[0];if(delta[j]<0)negativeDrops++;
    if(mode.archive)archive.set(task+":"+j,snapshot(j));
    dropNode(j);const add=growNode(data.train,j,mode.swap);resetNode(add);active.push(add);active.sort((a,b)=>a-b);
    let restoration="none",restoredState=null;
    if(mode.archive&&archive.has(task+":"+add)){
     const cold=evaluate(data.val).mse,old=archive.get(task+":"+add);restore(add,old);const warm=evaluate(data.val).mse;
     if(warm<cold-1e-12){restoration="accepted";accepted++;restoredState={validation_cold:cold,validation_warm:warm,optimizer_restored:!!mode.restoreMoments,mean_restored_age:mode.restoreMoments?mean(old.age):0};}else{resetNode(add);restoration="rejected";rejected++;const b=add*stride;for(let k=0;k<stride;k++)assert(m[b+k]===0&&v[b+k]===0&&age[b+k]===0,"rejected restoration resets state");}
    }
    events.push({phase:phase+1,epoch:ep,type:"swap",drop:j,add,delta:delta[j],restoration,restored_state:restoredState});
   }
   if([1,60,150,300].includes(ep))timeline.push({epoch:ep,test:evaluate(data.test),active:active.length});
   check();
  }
  results.push({phase:phase+1,task,start,test:evaluate(data.test),validation:evaluate(data.val),train:evaluate(data.train),paths:rollout(task),active:active.slice(),gains:active.map(j=>gain[j]),timeline});
 }
 const expectedSwaps=mode.swap?12:0;assert(events.filter(e=>e.type==="swap").length===expectedSwaps,"rewire cadence");assert(!mode.swap||active.length===8,"swap budget");
 return {seed,mode:mode.name,phases:results,events,hidden_updates:hiddenUpdates,forward_node_evaluations:forwardNodeEvaluations,probe_node_evaluations:probeNodeEvaluations,ablation_candidates:ablationCandidates,negative_drops:negativeDrops,accepted_restores:accepted,rejected_restores:rejected,archive_records:archive.size,archived_parameter_values:archive.size*stride,archived_optimizer_values:mode.restoreMoments?archive.size*stride*3:0,archive_numeric_payload_bytes:archive.size*stride*(mode.restoreMoments?28:8),optimizer_restores:events.filter(e=>e.restored_state?.optimizer_restored).length,return_a_restores:events.filter(e=>e.phase===3&&e.restoration==="accepted").length};
}
const fixtures=seeds.map(s=>fixture(s));
const runs=modes.flatMap(mode=>seeds.map((seed,i)=>train(fixtures[i],seed,mode)));
const summary=modes.map(mode=>{const a=runs.filter(q=>q.mode===mode.name);return {mode:mode.name,phase_mse:phaseNames.map((_,i)=>mean(a.map(q=>q.phases[i].test.mse))),phase_accuracy:phaseNames.map((_,i)=>mean(a.map(q=>q.phases[i].test.accuracy))),phase_path8_accuracy:phaseNames.map((_,i)=>mean(a.map(q=>q.phases[i].paths.find(p=>p.depth===8).accuracy))),early_return_mse:mean(a.map(q=>q.phases[2].timeline.find(x=>x.epoch===60).test.mse)),mean_final_active:mean(a.map(q=>q.phases[2].active.length)),mean_hidden_updates:mean(a.map(q=>q.hidden_updates)),mean_forward_node_evaluations:mean(a.map(q=>q.forward_node_evaluations)),mean_candidate_node_evaluations:mean(a.map(q=>q.probe_node_evaluations)),mean_ablation_candidates:mean(a.map(q=>q.ablation_candidates)),negative_drops:a.reduce((s,q)=>s+q.negative_drops,0),accepted_restores:a.reduce((s,q)=>s+q.accepted_restores,0),rejected_restores:a.reduce((s,q)=>s+q.rejected_restores,0),mean_archive_parameter_values:mean(a.map(q=>q.archived_parameter_values)),mean_archive_numeric_payload_bytes:mean(a.map(q=>q.archive_numeric_payload_bytes)),optimizer_restores:a.reduce((s,q)=>s+q.optimizer_restores,0),return_a_restores:a.reduce((s,q)=>s+q.return_a_restores,0)};});
assert(runs.length===modes.length*seeds.length,"run count");
assert(summary.every(m=>m.phase_mse.every(Number.isFinite)),"finite metrics");
assert(runs.filter(q=>q.mode==="standard8").every(q=>q.events.length===0&&q.phases.every(p=>p.active.length===8)),"static baseline");
assert(runs.filter(q=>q.mode==="negative_only_cull").every(q=>q.events.filter(e=>e.type==="cull").every(e=>e.delta<0)),"negative cull");
assert(runs.filter(q=>q.mode==="preferential_gradient_mask"||q.mode==="random_gradient_mask").every(q=>q.hidden_updates===4*epochs*phaseNames.length),"mask budget");
return {experiment:"RAAN-0007E-2",date:"2026-12-06",architecture:{nodes:N,concept_dimensions:D,relation_count:R,inputs:I,hidden_bank:H,outputs:O,weight_bank_parameters:P,active8_parameters:8*(I+1+O)+O,active6_parameters:6*(I+1+O)+O,train_edges:112,validation_edges:16,test_edges:16,path_probes:64,epochs_per_phase:epochs,phase_schedule:phaseNames,seeds,precision:"Float64 weights and Adam states",teacher:"six-by-six torus; B exchanges horizontal and vertical relation labels"},protocol:{initialization:"same fixed bank and disjoint split per seed, first 8/6/12 active as specified; all active incoming and outgoing weights trained end-to-end",evaluation:"held-out one-hop source-relation pairs; eight-hop rollouts begin with a held-out edge; test not used for selection",controls:"standard8, standard6, standard12; random gradient mask vs gradient-ranked mask; amplitude versus exact training ablation; negative-only culling; random vs normalized gradient regrowth with same exact utility removal; archive vs same cold regrowth",note:"Consecutive isolated variants branch from identical initialization, not cumulative feature stacking. Regrowth necessarily contains a matched removal step; archive is a matched extension. No cross-family combined methods yet."},summary,runs,checks:["disjoint splits","active and archive budget","finite weights and metrics","gain range","rewire cadence","negative-only culling","matched gradient update budget","static baseline","complete run count"],limitations:["Synthetic torus with hand-specified coordinate embeddings and task switch; no text/semantic task, no learned node embeddings.","No learned input context; task identity supplied only to archive lookup; A/B/A shifts targets rather than general continual-learning benchmark.","All candidates remain in stored bank, Float64 arithmetic; active count and update counts are not measured RAM or speed. Probe costs and archive counted separately; forward counter includes evaluation and training ablation.","No matched total compute claim; variants differ in training probes, gradient masks and active count. Dense 12 and fixed 6 are width controls.","Single dataset family, five seeds, no significance tests. Rare-route behavior is not assessed here; earlier fixture remains separate. Test metrics reported at checkpoints but not used to choose weights or topology.","Source executed in available JavaScript runtime; standalone Node and owner hardware not benchmarked."]};
}
function enrich(r,prior){
 const a=r.runs.filter(q=>q.mode==="retroactive_optimizer"),b=r.runs.filter(q=>q.mode==="retroactive_repopulation");
 const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
 const stats=x=>({mean:mean(x),sd:Math.sqrt(mean(x.map(v=>(v-mean(x))**2))),min:Math.min(...x),max:Math.max(...x)});
 const diff=(get)=>a.map(x=>get(x)-get(b.find(y=>y.seed===x.seed)));
 const final=diff(q=>q.phases[2].test.mse),early=diff(q=>q.phases[2].timeline.find(t=>t.epoch===60).test.mse),path=diff(q=>q.phases[2].paths.find(t=>t.depth===8).accuracy);
 const replay=["standard8","gradient_regrowth","retroactive_repopulation"].map(mode=>{const x=r.summary.find(q=>q.mode===mode),y=prior.summary.find(q=>q.mode===mode);const max=Math.max(...["phase_mse","phase_accuracy","phase_path8_accuracy"].flatMap(k=>x[k].map((v,i)=>Math.abs(v-y[k][i]))));if(max>1e-9||x.accepted_restores!==y.accepted_restores||x.rejected_restores!==y.rejected_restores)throw Error("Replay mismatch "+mode);return{mode,max_metric_difference:max,restoration_counts_match:true};});
 if(r.runs.length!==20||a.some(x=>x.optimizer_restores!==x.accepted_restores)||b.some(x=>x.optimizer_restores!==0))throw Error("Archive run or restore accounting");
 return {...r,protocol:{parent:"RAAN-0006",comparison:"Identical gradient-directed swap and acceptance policy; compare cold regrowth, warm weights/reset Adam, warm weights/restored first/second moments and per-parameter age.",archive_storage:"Numeric payload estimate only: weight 8 bytes, first and second moment 8 bytes each, age 4 bytes; actual JS object memory unmeasured.",notes:"Validation gate sees only immediate loss. Restored moments affect subsequent optimization, so accepted/rejected trajectories can diverge. Task identity supplied; no automatic context recognition combined."},checks:["disjoint splits","active/archive budgets","finite weights and metrics","rewire cadence","exact restoration of weights/moments/age","cold optimizer on weights-only restore","reset optimizer on rejected proposal","parent baseline and archive replays","20-run coverage and optimizer restore accounting"],limitations:["Synthetic torus reused from RAAN-0006, not fresh confirmation or language inference.","Forced gradient regrowth with fixed bank; not true node allocation/deallocation. Task identity supplied to archives.","Full-state restoration may retain stale momentum because other nodes changed. Same immediate validation criterion is not a guarantee of future utility.","Reported numeric archive payload excludes JS container overhead, indexes and live buffers. Five seeds, no significance claim, no target hardware RAM or timing."],parent_replay:replay,paired_optimizer_vs_weight:{return_mse:stats(final),return_mse_wins:final.filter(x=>x<0).length,early_return_mse:stats(early),early_return_mse_wins:early.filter(x=>x<0).length,path8:stats(path),path8_wins:path.filter(x=>x>0).length}};
}
console.log(JSON.stringify(enrich(campaign(),prior),null,2));
