// RAAN-0004: sparse topology adaptation, loss culling, and recoverable readout nodes.
// node scripts/raan/experiment-0004.mjs
function run(){
"use strict";
const assert=(x,m)=>{if(!x)throw Error(m)};
const N=24,B=8,D=9,regions=3,epochs=120,phases=["A","B","A"],seeds=[7,19,41,83,131];
const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};};
const sq=x=>x*x;
function fixture(seed){
 const r=rng(seed);
 // Fixed nonlinear feature nodes; regions have separate 3-D input subspaces.
 // Only readout coefficients and masks are learned, not the hidden feature weights.
 const features=Array.from({length:N},(_,i)=>({region:Math.floor(i/8),w:Array.from({length:3},()=>2*r()-1),bias:(2*r()-1)*.3}));
 const teacherA=Array(N).fill(0),teacherB=Array(N).fill(0);
 for(const [i,v] of [[0,1.3],[2,-.85],[4,.9],[6,-1.1],[9,.8],[12,-.7]])teacherA[i]=v;
 for(const [i,v] of [[8,1.05],[11,-.85],[16,1.3],[18,-.9],[21,1.05],[23,-.7]])teacherB[i]=v;
 const make=count=>Array.from({length:count},()=>{const x=Array.from({length:D},()=>2*r()-1);return features.map(f=>Math.tanh(f.bias+f.w.reduce((s,w,j)=>s+w*x[f.region*3+j],0)));});
 const train=make(192),validation=make(96),test=make(128);
 const y=(set,t)=>set.map(x=>x.reduce((s,v,i)=>s+v*t[i],0));
 return {features,train,validation,test,target:{A:{train:y(train,teacherA),validation:y(validation,teacherA),test:y(test,teacherA)},B:{train:y(train,teacherB),validation:y(validation,teacherB),test:y(test,teacherB)}},teacherA,teacherB};
}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
function score(set,y,w,active){return mean(set.map((x,k)=>sq(active.reduce((s,i)=>s+w[i]*x[i],0)-y[k])));}
function residuals(set,y,w,active){return set.map((x,k)=>active.reduce((s,i)=>s+w[i]*x[i],0)-y[k]);}
function shuffled(r){const a=Array.from({length:N},(_,i)=>i);for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
function train(f,seed,mode){
 const r=rng(seed+101),active=shuffled(r).slice(0,B).sort((a,b)=>a-b),w=Array(N).fill(0),archive=new Map(),results=[];
 let restorations=0,rejected=0,probeCount=0,negativeDrops=0,totalChurn=0,acceptedWarmAtReturn=0;
 const count=()=>Array.from({length:regions},(_,j)=>active.filter(i=>Math.floor(i/8)===j).length);
 const check=()=>{assert(active.length===B&&new Set(active).size===B,"active budget");assert(w.every((v,i)=>active.includes(i)||v===0),"inactive weight leakage");assert(archive.size<=N,"archive bound");};
 for(let phase=0;phase<phases.length;phase++){
 const name=phases[phase],t=f.target[name],start=score(f.test,t.test,w,active),timeline=[];
 for(let ep=1;ep<=epochs;ep++){
  const res=residuals(f.train,t.train,w,active);
  const grad=active.map(i=>2*mean(f.train.map((x,k)=>res[k]*x[i])));
  active.forEach((i,j)=>{w[i]-=.16*grad[j];});
  if(mode!=="static"&&ep%10===0&&ep<epochs){
   const baseline=score(f.train,t.train,w,active);
   const ranked=active.map(i=>({i,v:mode==="random"?Math.abs(w[i]):score(f.train,t.train,w,active.filter(j=>j!==i))-baseline})).sort((a,b)=>a.v-b.v||a.i-b.i);
   const drop=ranked[0].i,actualDrop=score(f.train,t.train,w,active.filter(i=>i!==drop))-baseline;
   if(actualDrop<0)negativeDrops++;
   if(mode==="archive"){const old=archive.get(drop)||{};old[name]=w[drop];archive.set(drop,old);}
   active.splice(active.indexOf(drop),1);w[drop]=0;
   const rr=residuals(f.train,t.train,w,active);
   let candidates=Array.from({length:N},(_,i)=>i).filter(i=>!active.includes(i)&&i!==drop);
   if(mode==="random"){candidates=[candidates[Math.floor(r()*candidates.length)]];}
   else {candidates=candidates.map(i=>{const g=mean(f.train.map((x,k)=>rr[k]*x[i]));const energy=mean(f.train.map(x=>sq(x[i])));probeCount++;return {i,benefit:g*g/(energy+1e-12)};}).sort((a,b)=>b.benefit-a.benefit||a.i-b.i).map(x=>x.i);}
   const add=candidates[0];active.push(add);active.sort((a,b)=>a-b);totalChurn++;
   if(mode==="archive"){
    const archived=archive.get(add)?.[name];
    if(archived!==undefined){
     const zeroLoss=score(f.validation,t.validation,w,active);
     w[add]=archived;
     const restoredLoss=score(f.validation,t.validation,w,active);
     if(restoredLoss<zeroLoss-1e-12){restorations++;if(phase===2)acceptedWarmAtReturn++;}
     else {w[add]=0;rejected++;}
    }
   }
   check();
  }
  if([1,10,30,60,120].includes(ep))timeline.push({epoch:ep,heldout_mse:score(f.test,t.test,w,active),regional_counts:count()});
 }
 results.push({phase:phase+1,task:name,start_mse:start,final_mse:score(f.test,t.test,w,active),regional_counts:count(),active:active.slice(),timeline});
 }
 return {mode,seed,active_budget:B,regions,phases:results,restorations,rejected_restorations:rejected,accepted_warm_at_return:acceptedWarmAtReturn,candidate_probes:probeCount,negative_loss_drops:negativeDrops,rewires:totalChurn,archive_records:archive.size};
}
const modes=["static","random","gradient","archive"];
const runs=seeds.flatMap(seed=>{const f=fixture(seed);return modes.map(m=>train(f,seed,m));});
const summary=modes.map(mode=>{const r=runs.filter(x=>x.mode===mode);return{mode,mean_final_mse:phases.map((_,i)=>mean(r.map(x=>x.phases[i].final_mse))),mean_early_return_mse:mean(r.map(x=>x.phases[2].timeline.find(t=>t.epoch===30).heldout_mse)),mean_region_counts:phases.map((_,p)=>Array.from({length:regions},(_,j)=>mean(r.map(x=>x.phases[p].regional_counts[j])))),restorations:r.reduce((s,x)=>s+x.restorations,0),rejected_restorations:r.reduce((s,x)=>s+x.rejected_restorations,0),accepted_warm_at_return:r.reduce((s,x)=>s+x.accepted_warm_at_return,0),negative_loss_drops:r.reduce((s,x)=>s+x.negative_loss_drops,0),candidate_probes:r.reduce((s,x)=>s+x.candidate_probes,0)};});
 // Exact removal fixture: a signed weight may help or hurt independently of its sign.
const x=[[1,1],[-1,-1],[.5,.5]],y=[-1,1,-.5],w=[-1,.6],active=[0,1];
const base=score(x,y,w,active),deltaHelpfulNegative=score(x,y,w,[1])-base,deltaHarmfulPositive=score(x,y,w,[0])-base;
assert(deltaHelpfulNegative>0&&deltaHarmfulPositive<0,"negative weight vs negative contribution");
assert(runs.every(r=>r.phases.every(p=>p.active.length===B&&p.regional_counts.reduce((s,v)=>s+v,0)===B&&Number.isFinite(p.final_mse))),"budget and finite loss");
assert(runs.filter(r=>r.mode==="static").every(r=>r.rewires===0&&r.phases.every(p=>JSON.stringify(p.active)===JSON.stringify(r.phases[0].active))),"static mask");
assert(runs.filter(r=>r.mode!=="static").every(r=>r.rewires===33),"rewire cadence");
return {experiment:"RAAN-0004",date:"2026-12-06",architecture:{input_dimensions:D,fixed_nonlinear_features:N,regions,active_nodes:B,trainable_active_readout_coefficients:B,epochs_per_phase:epochs,train_examples:192,validation_examples:96,test_examples:128,phase_schedule:phases,seeds},summary,runs,ablation_fixture:{baseline_mse:base,helpful_negative_weight:-1,delta_loss_removing_helpful_negative:deltaHelpfulNegative,harmful_positive_weight:.6,delta_loss_removing_harmful_positive:deltaHarmfulPositive},checks:["fixed active budget and finite loss","static topology unchanged","rewire cadence","negative weight is not harmful contribution","archive cap and inactive weights zero"],limitations:["Synthetic fixed tanh feature bank and trainable linear readout, not end-to-end hidden-layer training or RAAN angular semantic inference.","Full feature bank is retained and materialized for candidate probing. Active coefficients are not total model bytes, sparse hardware speed or peak RAM.","Random mode uses magnitude pruning; gradient modes use exact loss ablation and normalized gradient growth, so comparison does not isolate growth criterion alone.","Archive reuses a coefficient from same-task history if validation improves over zero. No test-set selection; no guarantee of benefit. Returning task identity is supplied.","Only five seeds, synthetic A/B/A tasks, no timing or target hardware benchmark. Full validation may be repeatedly consulted."]};
}
console.log(JSON.stringify(run(),null,2));
