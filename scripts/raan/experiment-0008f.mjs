// RAAN-0008F: gradient routing x adaptive amplitude gain
import {readFileSync} from 'node:fs';
const parents=JSON.parse(readFileSync(new URL('../../docs/raan/experiment-0008d-results.json',import.meta.url),'utf8'));
function campaign(parents,selection=null){
 const N=49,D=4,R=4,I=8,O=4,size=7,epochs=300,seeds=[103,211,307,419,523],phases=["A","B","A"],fixtures=["local","coupled"],routes=["full","random","global","regional_fixed","regional_adaptive"],K=6;
 const assert=(v,m)=>{if(!v)throw Error(m)},rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296}},mean=a=>a.reduce((s,x)=>s+x,0)/a.length,stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)}),mod=x=>((x%size)+size)%size;
 const V=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%size)/size,y=2*Math.PI*Math.floor(i/size)/size;return[Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)]});
 const edge=(n,r,t,f)=>{const rel=t==="A"?r:[2,3,0,1][r];let x=n%size,y=Math.floor(n/size);const u=f==="local"?1:y+1,v=f==="local"?1:x+1;if(rel===0)x+=u;else if(rel===1)x-=u;else if(rel===2)y+=v;else y-=v;return mod(y)*size+mod(x)};
 const dist=(a,b)=>{let s=0;for(let i=0;i<D;i++)s+=(a[i]-b[i])**2;return s};
 const decode=x=>{let best=0,d=Infinity;for(let i=0;i<N;i++){const z=dist(x,V[i]);if(z<d){d=z;best=i}}return best};
 for(const f of fixtures)for(const t of ["A","B"])for(let r=0;r<R;r++)assert(new Set(V.map((_,n)=>edge(n,r,t,f))).size===N,"bijective teacher");
 function dataFor(seed){
  const rnd=rng(seed+48001),train=[],val=[],test=[];
  for(let r=0;r<R;r++){const ids=Array.from({length:N},(_,i)=>i);for(let j=N-1;j>0;j--){const k=Math.floor(rnd()*(j+1));[ids[j],ids[k]]=[ids[k],ids[j]]}for(let j=0;j<N;j++)(j<7?test:j<14?val:train).push([ids[j],r])}
  assert(train.length===140&&val.length===28&&test.length===28&&new Set([...train,...val,...test].map(x=>x.join(":"))).size===N*R,"disjoint splits");
  const paths=Array.from({length:112},(_,i)=>{const [n,r]=test[i%test.length];return{n,rels:[r,...Array.from({length:15},()=>Math.floor(rnd()*R))]}});
  return{train,val,test,paths};
 }
 function model(fixture,seed,route,adaptive){
  const f=dataFor(seed),H=route==="narrow6"?6:11,S=13,P=H*S+O,ids=Array.from({length:H},(_,i)=>i),budget=route==="full"?H:K;
  const p=new Float64Array(P),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),ages=new Int32Array(P),a=new Float64Array(H),out=new Float64Array(O),err=new Float64Array(O),actEnergy=new Float64Array(H),ema=new Float64Array(H).fill(.25),gain=new Float64Array(H).fill(1),counts=new Int32Array(H),phaseCounts=new Int32Array(H),scores=new Float64Array(H);
  const rnd=rng(seed+81013),routingRnd=rng(seed+66031);
  for(let j=0;j<H;j++){const b=j*S;for(let i=0;i<I;i++)p[b+i]=(2*rnd()-1)*Math.sqrt(6/(I+H));for(let k=0;k<O;k++)p[b+I+1+k]=(2*rnd()-1)*Math.sqrt(6/(H+O))}
  const oneHot=Array.from({length:R},(_,r)=>Array.from({length:R},(_,i)=>Number(i===r)));
  const c1=Array.from({length:901},(_,i)=>1-Math.pow(.9,i)),c2=Array.from({length:901},(_,i)=>1-Math.pow(.999,i));
  let steps=0,hiddenUpdates=0,paramUpdates=0,forwardHidden=0,gradientHidden=0,gainUpdates=0,scoreGroupComputations=0;
  const qhist={};
  function forward(x,r){for(let l=0;l<O;l++)out[l]=p[H*S+l];for(let j=0;j<H;j++){const b=j*S;let z=p[b+I];for(let i=0;i<D;i++)z+=p[b+i]*x[i];for(let i=0;i<R;i++)z+=p[b+D+i]*oneHot[r][i];const h=Math.tanh(z);a[j]=h;for(let l=0;l<O;l++)out[l]+=p[b+I+1+l]*(gain[j]*h)}return out}
  function build(pairs,t){return pairs.map(([n,r])=>({x:V[n],r,y:V[edge(n,r,t,fixture)]}))}
  function loss(data){let e=0;for(const q of data)e+=dist(forward(q.x,q.r),q.y);return e/(data.length*D)}
  function gradient(data){g.fill(0);actEnergy.fill(0);const scale=2/(data.length*D);for(const q of data){forward(q.x,q.r);for(let l=0;l<O;l++){err[l]=(out[l]-q.y[l])*scale;g[H*S+l]+=err[l]}for(let j=0;j<H;j++){const b=j*S,h=a[j],gh=gain[j]*h;actEnergy[j]+=h*h;let z=0;for(let l=0;l<O;l++){g[b+I+1+l]+=err[l]*gh;z+=err[l]*p[b+I+1+l]}z*=gain[j]*(1-h*h);g[b+I]+=z;for(let i=0;i<D;i++)g[b+i]+=z*q.x[i];for(let i=0;i<R;i++)g[b+D+i]+=z*oneHot[q.r][i]}}}
  function gradcheck(data,nonunit=false){if(nonunit)for(let j=0;j<H;j++)gain[j]=.6+.9*j/(H-1);gradient(data);const gg=Array.from(g);let max=0;for(let i=0;i<P;i++){const z=p[i],eps=1e-5;p[i]=z+eps;const up=loss(data);p[i]=z-eps;const dn=loss(data);p[i]=z;max=Math.max(max,Math.abs((up-dn)/(2*eps)-gg[i]))}gain.fill(1);assert(max<1e-7,"gradient "+route+" "+max);return max}
  function choose(){
   if(route==="full"||route==="narrow6")return ids;
   if(route==="random"){const a=ids.slice();for(let i=H-1;i>0;i--){const j=Math.floor(routingRnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a.slice(0,K)}
   for(let j=0;j<H;j++){let s=0;for(let i=0;i<S;i++)s+=g[j*S+i]**2;scores[j]=s}scoreGroupComputations+=H;
   const rank=a=>a.slice().sort((i,j)=>scores[j]-scores[i]||i-j);
   if(route==="global")return rank(ids).slice(0,K);
   const l=ids.slice(0,5),r=ids.slice(5),el=l.reduce((s,j)=>s+scores[j],0),er=r.reduce((s,j)=>s+scores[j],0);
   const q=route==="regional_fixed"?3:Math.max(1,Math.min(5,Math.round(K*(el+er>0?el/(el+er):.5))));
   const key=q+":"+(K-q);qhist[key]=(qhist[key]||0)+1;
   return rank(l).slice(0,q).concat(rank(r).slice(0,K-q));
  }
  function step(data){
   gradient(data);steps++;forwardHidden+=data.length*H;gradientHidden+=data.length*H;
   const selected=choose();assert(selected.length===budget&&new Set(selected).size===budget,"update budget");
   const update=i=>{const age=++ages[i];m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/c1[age])/(Math.sqrt(v[i]/c2[age])+1e-8);paramUpdates++};
   for(const j of selected){counts[j]++;phaseCounts[j]++;hiddenUpdates++;for(let i=0;i<S;i++)update(j*S+i)}for(let i=H*S;i<P;i++)update(i);
   if(adaptive){
    for(let j=0;j<H;j++)ema[j]=.9*ema[j]+.1*actEnergy[j]/data.length;
    if(steps%10===0){const rms=Array.from(ema,z=>Math.sqrt(z)),avg=mean(rms);for(let j=0;j<H;j++){const target=Math.max(.6,Math.min(1.5,avg>1e-12?rms[j]/avg:1));gain[j]=.8*gain[j]+.2*target}gainUpdates+=H}
   }
  }
  function evaluate(pairs,t){let e=0,ok=0;const rel=Array.from({length:R},()=>({n:0,err:0,ok:0}));for(const [n,r] of pairs){const target=edge(n,r,t,fixture),x=forward(V[n],r),z=dist(x,V[target]),c=Number(decode(x)===target);e+=z;ok+=c;rel[r].n++;rel[r].err+=z;rel[r].ok+=c}return{mse:e/(pairs.length*D),accuracy:ok/pairs.length,per_relation:rel.map(q=>({mse:q.err/(q.n*D),accuracy:q.ok/q.n}))}}
  function roll(t){return[2,4,8,16].map(depth=>{let e=0,ok=0;for(const path of f.paths){let n=path.n,x=V[n];for(let j=0;j<depth;j++){const r=path.rels[j];n=edge(n,r,t,fixture);x=Array.from(forward(x,r))}e+=dist(x,V[n]);ok+=Number(decode(x)===n)}return{depth,mse:e/(f.paths.length*D),accuracy:ok/f.paths.length}})}
  const train={A:build(f.train,"A"),B:build(f.train,"B")},small=train.A.slice(0,4),ge=gradcheck(small),gainGe=gradcheck(small,true),results=[];
  for(let phase=0;phase<3;phase++){
   phaseCounts.fill(0);const t=phases[phase],timeline=[];
   for(let ep=1;ep<=epochs;ep++){step(train[t]);if([1,60,150,300].includes(ep))timeline.push({epoch:ep,validation:evaluate(f.val,t),gain:Array.from(gain),updates:Array.from(phaseCounts)})}
   assert(Array.from(p).every(Number.isFinite)&&Array.from(gain).every(z=>Number.isFinite(z)&&z>=.6-1e-12&&z<=1.5+1e-12),"finite/gain bounds");
   const test=evaluate(f.test,t),paths=roll(t);assert(Number.isFinite(test.mse)&&paths.every(x=>Number.isFinite(x.mse)),"finite metrics");
   results.push({task:t,phase:phase+1,train:evaluate(f.train,t),validation:evaluate(f.val,t),test,paths,old_A:phase===1?evaluate(f.test,"A"):null,gain:Array.from(gain),node_updates:Array.from(phaseCounts),timeline})
  }
  assert(steps===900&&hiddenUpdates===steps*budget&&paramUpdates===steps*(S*budget+O)&&ages.slice(H*S).every(x=>x===steps)&&counts.every((x,j)=>ages.slice(j*S,(j+1)*S).every(y=>x===y)),"optimizer cadence");
  if(!adaptive)assert(gain.every(x=>x===1)&&gainUpdates===0,"unit gain");
  const total=hiddenUpdates,share=Array.from(counts,x=>x/total),effective=1/share.reduce((s,x)=>s+x*x,0);
  const gm=mean(Array.from(gain)),cm=mean(Array.from(counts)),cov=mean(ids.map(j=>(gain[j]-gm)*(counts[j]-cm))),gvar=mean(ids.map(j=>(gain[j]-gm)**2)),cvar=mean(ids.map(j=>(counts[j]-cm)**2)),corr=gvar>1e-20&&cvar>1e-20?cov/Math.sqrt(gvar*cvar):null;
  return{fixture,seed,route,adaptive,mode:route+(adaptive?"_gain":"_unit"),H,budget,parameters:P,extra_inference_gain_values:adaptive?H:0,weight_products_per_hop:H*(I+O),extra_gain_products_per_hop:adaptive?H:0,hiddenUpdates,paramUpdates,forwardHidden,gradientHidden,gainUpdates,scoreGroupComputations,counts:Array.from(counts),effective_updated_nodes:effective,min_node_updates:Math.min(...counts),max_node_updates:Math.max(...counts),gain_update_correlation:corr,quota_histogram:qhist,weight_gradient_error:ge,nonunit_gain_gradient_error:gainGe,phases:results,final_weights:Array.from(p),final_gain:Array.from(gain),optimizer_ages:Array.from(ages)};
 }
 const modes=[...routes.flatMap(r=>[false,true].map(g=>[r,g])),["narrow6",false]];
 const runs=selection?selection:fixtures.flatMap(f=>seeds.flatMap(seed=>modes.map(([r,g])=>model(f,seed,r,g))));
 const summary=[],factorial=[],paired=[],replay=[];
 const metrics={mse:q=>q.phases[2].test.mse,one:q=>q.phases[2].test.accuracy,path8:q=>q.phases[2].paths[2].accuracy,path16:q=>q.phases[2].paths[3].accuracy,earlyA:q=>q.phases[2].timeline[1].validation.mse,forgetA:q=>q.phases[1].old_A.mse,eff:q=>q.effective_updated_nodes,minUpdates:q=>q.min_node_updates,maxUpdates:q=>q.max_node_updates};
 const select=(f,r,g)=>seeds.map(s=>runs.find(x=>x.fixture===f&&x.seed===s&&x.route===r&&x.adaptive===g));
 for(const f of fixtures)for(const [r,g] of modes){
  const a=select(f,r,g);assert(a.every(Boolean),"complete seed coverage");const z=a[0],values={};for(const [k,fn] of Object.entries(metrics))values[k]=stats(a.map(fn));const cor=a.map(q=>q.gain_update_correlation).filter(x=>x!==null),hist={};for(const q of a)for(const [k,v] of Object.entries(q.quota_histogram))hist[k]=(hist[k]||0)+v;
  summary.push({fixture:f,route:r,adaptive:g,mode:z.mode,parameters:z.parameters,extra_gain_values:z.extra_inference_gain_values,weight_products:z.weight_products_per_hop,extra_gain_products:z.extra_gain_products_per_hop,hiddenUpdates:z.hiddenUpdates,paramUpdates:z.paramUpdates,training_forward_hidden:z.forwardHidden,training_gradient_hidden:z.gradientHidden,gainUpdates:z.gainUpdates,...values,gain_update_correlation:cor.length?stats(cor):null,quota_histogram:hist,final_gain_range:[Math.min(...a.flatMap(q=>q.final_gain)),Math.max(...a.flatMap(q=>q.final_gain))]})
 }
 for(const f of fixtures){const a=select(f,"full",false),old=parents.summary.find(q=>q.fixture===f&&q.architecture==="standard11"&&q.frame==="identity");const delta=Math.max(...["mse","one","path8","path16"].map(k=>Math.abs(mean(a.map(metrics[k]))-old[k].mean)));assert(delta<1e-10,"parent baseline replay "+f+" "+delta);replay.push({fixture:f,max_aggregate_delta:delta});
  for(const r of routes.slice(1)){
   const b=select(f,r,false),c=select(f,"full",true),d=select(f,r,true),out={};for(const k of ["mse","one","path8","path16","earlyA","forgetA"]){const fn=metrics[k],lower=["mse","earlyA","forgetA"].includes(k),xs=seeds.map((_,i)=>[fn(a[i]),fn(b[i]),fn(c[i]),fn(d[i])]);out[k]={routing_effect:stats(xs.map(x=>x[1]-x[0])),gain_full_effect:stats(xs.map(x=>x[2]-x[0])),gain_routed_effect:stats(xs.map(x=>x[3]-x[1])),interaction:stats(xs.map(x=>x[3]-x[1]-x[2]+x[0])),combined_better_than_both:xs.filter(x=>lower?x[3]<Math.min(x[1],x[2]):x[3]>Math.max(x[1],x[2])).length}}factorial.push({fixture:f,route:r,effects:out})
  }
  for(const gain of [false,true])for(const [r,c] of [["global","random"],["regional_fixed","random"],["regional_adaptive","random"],["regional_adaptive","regional_fixed"],["regional_adaptive","global"],...(!gain?[["random","narrow6"],["regional_adaptive","narrow6"]]:[])]){
   const x=select(f,r,gain),y=select(f,c,gain),out={};for(const k of ["mse","path8","path16","eff"]){const fn=metrics[k],d=x.map((q,i)=>fn(q)-fn(y[i]));out[k]={...stats(d),wins:d.filter(z=>k==="mse"?z<0:z>0).length}}paired.push({fixture:f,adaptive:gain,variant:r,control:c,effects:out})
  }
 }
 assert(runs.length===110,"complete run count");
 return{experiment:"RAAN-0008F",date:"2026-12-06",parent_commit:"5b38e08e188fadd087688b525c006c6a80faedb2",baseline_parent:"1024a74c21609b2493d0930b742a7f9f26b583fd",fixture:{size,concepts:N,coordinates:D,relations:R,seeds,epochs_per_phase:epochs,phases,split_seed_offset:48001,local:"independent +/-1 shifts",coupled:"x +/- (y+1), y +/- (x+1)",train_edges:140,val_edges:28,test_edges:28,path_probes:112,precision:"Float64",routing_budget:K,regions:[5,6],gain:{min:.6,max:1.5,energy_ema:.9,initial_energy:.25,gain_smoothing:.8,cadence:10}},summary,factorial,paired,replay,checks:{runs:runs.length,optimizer_steps:runs.length*900,hidden_updates:runs.reduce((s,q)=>s+q.hiddenUpdates,0),parameter_updates:runs.reduce((s,q)=>s+q.paramUpdates,0),max_gradient_error:Math.max(...runs.map(q=>q.weight_gradient_error)),max_nonunit_gain_gradient_error:Math.max(...runs.map(q=>q.nonunit_gain_gradient_error)),disjoint_splits:true,budget_assertions:true,finite:true,gain_bounds:true,per_parameter_clocks:true},limits:["Same synthetic 7x7 seeds/splits as 0008D; no fresh independent confirmation or natural-language tasks. Baseline aggregate replay checked against 0008D.","All dense11 modes evaluate all 11 hidden nodes and compute all gradients before mask; six updated nodes does not mean six active inference nodes or cheaper backward pass. Dense6 separately trained, different initialization scale and capacity. No actual sparse execution.","Adaptive gain depends on unscaled hidden activation RMS, not task labels; changes every 10 training steps with EMA and fixed bounds, frozen at evaluation. It changes gradient magnitudes and can reinforce allocation. Gain metadata adds 11 FP64 values plus training EMA state. Fixed gain values could in principle be folded into output weights for inference.","Two fixed regions 5/6, fixed 3:3 or adaptive quota via summed gradient energy; at least one update per region. All weights use individual Adam clocks. Fixed hyperparameters, no test tuning, five seeds descriptive. Gain update correlation is descriptive, not causality.","Weight product/parameter update counts are partial operations; no equal FLOP/total storage, runtime RSS, target hardware, or standalone Node verification. Full gradients, Adam states and gain EMA are retained in harness. Final weights/gains/ages not complete optimizer checkpoints."],runs};
}
console.log(JSON.stringify(campaign(parents),null,2));
