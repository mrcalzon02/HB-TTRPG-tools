// RAAN-0005: amplitude, utility, bounded gain and context-dependent topology.
// node scripts/raan/experiment-0005.mjs
function run(){
"use strict";
const assert=(x,m)=>{if(!x)throw Error(m)},N=12,C=3,B=2,seeds=[7,19,41,83,131];
const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};};
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,clip=(x,a,b)=>Math.max(a,Math.min(b,x));
const trueGain=[[1.6,.7],[.6,1.8],[1.2,.55]];
function fixture(seed){
 const r=rng(seed);
 function make(n){const out=[];for(let c=0;c<C;c++)for(let k=0;k<n;k++){
  const x=Array(N).fill(0),rare=r()<.125;
  x[c]=.6*Math.tanh(2*r()-1);
  x[C+c]=rare?.06*(r()<.5?-1:1):0;
  for(let j=6;j<N;j++)x[j]=Math.tanh(3*(2*r()-1));
  out.push({c,x,rare,y:x[c]+12*x[C+c],shift:trueGain[c][0]*x[c]+12*trueGain[c][1]*x[C+c]});
 }return out;}
 return {train:make(128),cal:make(96),test:make(256)};
}
function fit(train){const w=Array(N).fill(0),energy=w.map((_,i)=>mean(train.map(p=>p.x[i]**2)));
 for(let ep=0;ep<240;ep++){const e=train.map(p=>p.x.reduce((s,v,i)=>s+w[i]*v,0)-p.y);for(let i=0;i<N;i++)w[i]-=.08*mean(train.map((p,k)=>e[k]*p.x[i]))/(energy[i]+1e-9);}
 return w;
}
function top(scores){return scores.map((v,i)=>({v,i})).sort((a,b)=>b.v-a.v||a.i-b.i).slice(0,B).map(x=>x.i).sort((a,b)=>a-b);}
function metrics(data,w,masks,gains,shift){const err=p=>{const m=masks[p.c],q=m.reduce((s,i)=>s+w[i]*p.x[i]*(gains?gains[p.c][i]:1),0);return (q-(shift?p.shift:p.y))**2;};return {mse:mean(data.map(err)),rare_mse:mean(data.filter(p=>p.rare).map(err)),common_mse:mean(data.filter(p=>!p.rare).map(err)),rare_n:data.filter(p=>p.rare).length,by_context:Array.from({length:C},(_,c)=>mean(data.filter(p=>p.c===c).map(err)))};}
function trial(seed){
 const f=fixture(seed),w=fit(f.train);
 function scores(data,type){
  if(type==="amplitude")return w.map((_,i)=>mean(data.map(p=>p.x[i]**2)));
  const base=mean(data.map(p=>(p.x.reduce((s,v,i)=>s+w[i]*v,0)-p.y)**2));
  return w.map((_,i)=>mean(data.map(p=>(p.x.reduce((s,v,j)=>s+(i===j?0:w[j]*v),0)-p.y)**2))-base);
 }
 const masks={
  global_amplitude:Array.from({length:C},()=>top(scores(f.cal,"amplitude"))),
  contextual_amplitude:Array.from({length:C},(_,c)=>top(scores(f.cal.filter(p=>p.c===c),"amplitude"))),
  global_utility:Array.from({length:C},()=>top(scores(f.cal,"utility"))),
  contextual_utility:Array.from({length:C},(_,c)=>top(scores(f.cal.filter(p=>p.c===c),"utility")))
 };
 const comparisons=Object.entries(masks).map(([mode,m])=>({mode,masks:m,base:metrics(f.test,w,m,null,false),shifted:metrics(f.test,w,m,null,true)}));
 // Gain adaptation does not modify base weights or topology, uses calibration only.
 const m=masks.contextual_utility,gains=Array.from({length:C},()=>Array(N).fill(1));
 const trajectory=[];
 for(let step=1;step<=60;step++){
  for(let c=0;c<C;c++){
   const p=f.cal.filter(p=>p.c===c);
   const e=p.map(z=>m[c].reduce((s,i)=>s+w[i]*z.x[i]*gains[c][i],0)-z.shift);
   for(const i of m[c]){
    const energy=mean(p.map(z=>(w[i]*z.x[i])**2));
    const grad=mean(p.map((z,j)=>e[j]*w[i]*z.x[i]));
    const target=clip(gains[c][i]-.2*grad/(energy+1e-9),.5,2);
    gains[c][i]=.8*gains[c][i]+.2*target;
   }
  }
  if([1,10,30,60].includes(step))trajectory.push({step,heldout:metrics(f.test,w,m,gains,true),active_gains:m.map((ids,c)=>ids.map(i=>gains[c][i]))});
 }
 const dynamic=metrics(f.test,w,m,gains,true);
 // Context ordering intentionally cycles; count actual active mask changes.
 const contexts=[0,1,2,0,2,1,0];let activations=0,deactivations=0;
 for(let k=1;k<contexts.length;k++){const a=m[contexts[k-1]],b=m[contexts[k]];activations+=b.filter(i=>!a.includes(i)).length;deactivations+=a.filter(i=>!b.includes(i)).length;}
 assert(Object.values(masks).every(a=>a.every(x=>x.length===B&&new Set(x).size===B)),"active budget");
 assert(gains.every(row=>row.every(x=>x>=.5-1e-12&&x<=2+1e-12)),"gain bounds");
 assert(activations===deactivations,"swap symmetry");
 return {seed,weights:w,comparisons,adapted:{active_gains:m.map((ids,c)=>ids.map(i=>({node:i,gain:gains[c][i]}))),metrics:dynamic,trajectory},topology:{contexts,activations,deactivations,active_count:B,stored_candidate_nodes:N},context_calibration:Array.from({length:C},(_,c)=>({c,amplitude_scores:scores(f.cal.filter(p=>p.c===c),"amplitude"),utility_scores:scores(f.cal.filter(p=>p.c===c),"utility")}))};
}
const runs=seeds.map(trial),modes=runs[0].comparisons.map(x=>x.mode);
const summary=modes.map(mode=>{const a=runs.map(r=>r.comparisons.find(x=>x.mode===mode));return {mode,base_mse:mean(a.map(x=>x.base.mse)),base_rare_mse:mean(a.map(x=>x.base.rare_mse)),shifted_mse:mean(a.map(x=>x.shifted.mse)),shifted_rare_mse:mean(a.map(x=>x.shifted.rare_mse)),rare_slots_selected:a.reduce((s,x)=>s+x.masks.reduce((q,ids,c)=>q+Number(ids.includes(C+c)),0),0),possible_rare_slots:seeds.length*C};});
summary.push({mode:"contextual_utility_adaptive_gain",base_mse:null,base_rare_mse:null,shifted_mse:mean(runs.map(r=>r.adapted.metrics.mse)),shifted_rare_mse:mean(runs.map(r=>r.adapted.metrics.rare_mse)),rare_slots_selected:summary[3].rare_slots_selected,possible_rare_slots:seeds.length*C});
const gainFixture=[.8,1,1.2].map(g=>({gain:g,amplitude_after_16:g**16,amplitude_after_64:g**64}));
assert(summary.every(m=>Number.isFinite(m.shifted_mse)),"finite");
assert(summary[3].rare_slots_selected===seeds.length*C,"rare utility selection fixture");
assert(summary[4].shifted_mse<summary[3].shifted_mse,"calibrated gain improves shifted synthetic task");
return {experiment:"RAAN-0005",date:"2026-12-06",architecture:{contexts:C,stored_feature_nodes:N,active_nodes_per_query:B,shared_trained_readout_coefficients:N,active_gain_coefficients_per_query:B,stored_context_gain_values:C*B,seeds,training_examples_per_context:128,calibration_examples_per_context:96,heldout_examples_per_context:256,rare_probability:.125,rare_amplitude:.06,teacher_rare_weight:12,shifted_teacher_gains:trueGain},summary,runs,gain_fixture:gainFixture,checks:["fixed mask budget","bounded gain","balanced topology swap","finite loss","rare utility retention fixture","gain improvement under declared shift"],limits:["Synthetic supplied context labels and deliberately rare low-amplitude useful features. No learned context recognition or language inference.","All 12 fixed features and learned readout coefficients remain stored; calibration computes full feature bank; only two selected readout terms per query. No actual hidden node deletion, GPU speedup or peak-memory proof.","Utility masks use calibration ablation of baseline prediction loss. Gain adaptation uses labeled shifted calibration targets, not unsupervised inference. Topology is context-selected from fixed masks, not free-form graph evolution.","Gain range and teacher shifts were intentionally compatible; no general superiority or stability guarantee. Five seeds, no hardware benchmark."]};
}
console.log(JSON.stringify(run(),null,2));
