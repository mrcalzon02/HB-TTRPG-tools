// RAAN-0008A: first pairwise factorial, multiplicative nodes × shared weights.
// node scripts/raan/experiment-0008a.mjs > raan-0008a-rerun.json
// Optional arguments: fixture(local|coupled|all) followed by mode names.
function campaign(selectedFixtures,selectedModes,precomputed){
 const size=7,N=size*size,D=4,R=4,seeds=[103,211,307,419,523],epochs=300,phases=["A","B","A"];
 const assert=(v,m)=>{if(!v)throw Error(m)};
 const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296;};};
 const shuffle=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
 const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
 const stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)});
 const mod=x=>((x%size)+size)%size;
 const V=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%size)/size,y=2*Math.PI*Math.floor(i/size)/size;return[Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)];});
 const dist=(a,b)=>{let s=0;for(let i=0;i<D;i++)s+=(a[i]-b[i])**2;return s;};
 const decode=x=>{let b=0,d=Infinity;for(let i=0;i<N;i++){const z=dist(x,V[i]);if(z<d){d=z;b=i;}}return b;};
 function edge(n,r,task,fixture){const rel=task==="A"?r:[2,3,0,1][r];let x=n%size,y=Math.floor(n/size);const u=fixture==="local"?1:y+1,v=fixture==="local"?1:x+1;if(rel===0)x+=u;else if(rel===1)x-=u;else if(rel===2)y+=v;else y-=v;return mod(y)*size+mod(x);}
 const fixtures=["local","coupled"];
 for(const f of fixtures)for(const t of phases)for(let r=0;r<R;r++)assert(new Set(V.map((_,n)=>edge(n,r,t,f))).size===N,"bijective teacher");
 // These collisions are exact structural information loss: a local block's input
 // is identical although its correct local output changes with the other block.
 const ambiguity={};for(const f of fixtures){let ambiguous=0,total=0;for(let b=0;b<2;b++)for(let r=0;r<R;r++)for(let k=0;k<size;k++){const nodes=Array.from({length:N},(_,n)=>n).filter(n=>(b===0?n%size:Math.floor(n/size))===k);const goals=new Set(nodes.map(n=>{const y=edge(n,r,"A",f);return b===0?y%size:Math.floor(y/size);}));ambiguous+=Number(goals.size>1);total++;}ambiguity[f]={ambiguous_block_relation_groups:ambiguous,total_groups:total};}
 assert(ambiguity.local.ambiguous_block_relation_groups===0&&ambiguity.coupled.ambiguous_block_relation_groups===28,"coupled information loss");
 const modes=[];
 for(const h of [3,6,8,12])for(const op of ["add","multiply"])modes.push({name:`full_${op}_${h}`,h,op,block:false,shared:false});
 for(const h of [4,8])for(const shared of [false,true])for(const op of ["add","multiply"])modes.push({name:`${shared?"shared":"independent"}_${op}_${h}`,h,op,block:true,shared});
 function dataFor(seed,fixture){
  const r=rng(seed+48001),train=[],val=[],test=[];
  for(let rel=0;rel<R;rel++){const ids=shuffle(Array.from({length:N},(_,i)=>i),r);for(let j=0;j<N;j++)(j<7?test:j<14?val:train).push([ids[j],rel]);}
  assert(new Set([...train,...val,...test].map(q=>q.join(":"))).size===N*R&&train.length===140&&val.length===28&&test.length===28,"disjoint splits");
  const paths=Array.from({length:112},(_,i)=>{const [n,rel]=test[i%test.length];return{n,rels:[rel,...Array.from({length:15},()=>Math.floor(r()*R))]};});
  return{train,val,test,paths,fixture,seed};
 }
 function model(f,mode){
  const H=mode.h,coord=mode.block?2:4,I=mode.block?7:8,O=mode.block?2:4,calls=mode.block?2:1,banks=mode.block&&!mode.shared?2:1,stride=I+1+O,unit=H*stride+O,P=banks*unit;
  const p=new Float64Array(P),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),a=new Float64Array(H),u=new Float64Array(H),w=new Float64Array(H),out=new Float64Array(O),err=new Float64Array(O);
  const r=rng(f.seed+(mode.block?91007:81013)),init=new Float64Array(unit);
  for(let j=0;j<H;j++){const b=j*stride;for(let i=0;i<I;i++)init[b+i]=(2*r()-1)*Math.sqrt(6/(I+H));for(let k=0;k<O;k++)init[b+I+1+k]=(2*r()-1)*Math.sqrt(6/(H+O));}
  for(let b=0;b<banks;b++)p.set(init,b*unit);
  let steps=0,trainingCalls=0,evalCalls=0;
  const c1=Array.from({length:901},(_,i)=>1-Math.pow(.9,i)),c2=Array.from({length:901},(_,i)=>1-Math.pow(.999,i));
  const oneHot=Array.from({length:R},(_,r)=>Array.from({length:R},(_,i)=>Number(i===r)));
  function inputs(x,rel){return mode.block?[[x[0],x[1],...oneHot[rel],-1],[x[2],x[3],...oneHot[rel],1]]:[[...x,...oneHot[rel]]];}
  function forward(x,bank){const s=bank*unit;for(let k=0;k<O;k++)out[k]=p[s+H*stride+k];for(let j=0;j<H;j++){const b=s+j*stride;let z=p[b+I],s0=0,s1=0;for(let i=0;i<coord;i++)s0+=p[b+i]*x[i];for(let i=coord;i<I;i++)s1+=p[b+i]*x[i];u[j]=s0;w[j]=s1;z+=mode.op==="multiply"?s0*s1:s0+s1;a[j]=Math.tanh(z);for(let k=0;k<O;k++)out[k]+=p[b+I+1+k]*a[j];}}
  function build(pairs,task){return pairs.map(([n,r])=>({inputs:inputs(V[n],r),target:V[edge(n,r,task,f.fixture)]}));}
  function gradient(data){g.fill(0);const den=data.length*D;for(const q of data)for(let c=0;c<calls;c++){const bank=banks===1?0:c,s=bank*unit,x=q.inputs[c];forward(x,bank);for(let k=0;k<O;k++){err[k]=2*(out[k]-q.target[c*O+k])/den;g[s+H*stride+k]+=err[k];}for(let j=0;j<H;j++){const b=s+j*stride;let d=0;for(let k=0;k<O;k++){g[b+I+1+k]+=err[k]*a[j];d+=err[k]*p[b+I+1+k];}d*=1-a[j]*a[j];g[b+I]+=d;const f0=mode.op==="multiply"?w[j]:1,f1=mode.op==="multiply"?u[j]:1;for(let i=0;i<coord;i++)g[b+i]+=d*x[i]*f0;for(let i=coord;i<I;i++)g[b+i]+=d*x[i]*f1;}}}
  function loss(data){let e=0;for(const q of data)for(let c=0;c<calls;c++){forward(q.inputs[c],banks===1?0:c);for(let k=0;k<O;k++)e+=(out[k]-q.target[c*O+k])**2;}return e/(data.length*D);}
  function gradcheck(data){gradient(data);const gg=Array.from(g);let max=0;for(let i=0;i<P;i++){const z=p[i],e=1e-5;p[i]=z+e;const up=loss(data);p[i]=z-e;const dn=loss(data);p[i]=z;max=Math.max(max,Math.abs((up-dn)/(2*e)-gg[i]));}assert(max<1e-7,"gradient "+mode.name+" "+max);return max;}
  function step(data){gradient(data);steps++;for(let i=0;i<P;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/c1[steps])/(Math.sqrt(v[i]/c2[steps])+1e-8);}trainingCalls+=data.length*calls;}
  function predict(x,rel){const ins=inputs(x,rel),z=[];for(let c=0;c<calls;c++){forward(ins[c],banks===1?0:c);for(let k=0;k<O;k++)z.push(out[k]);}evalCalls+=calls;return z;}
  function evaluate(pairs,t){let e=0,ok=0;for(const [n,r] of pairs){const target=edge(n,r,t,f.fixture),x=predict(V[n],r);e+=dist(x,V[target]);ok+=Number(decode(x)===target);}return{mse:e/(pairs.length*D),accuracy:ok/pairs.length,correct:ok,total:pairs.length};}
  function paths(t){return[2,4,8,16].map(depth=>{let e=0,ok=0;for(const q of f.paths){let x=V[q.n].slice(),n=q.n;for(let k=0;k<depth;k++){const r=q.rels[k];n=edge(n,r,t,f.fixture);x=predict(x,r);}e+=dist(x,V[n]);ok+=Number(decode(x)===n);}return{depth,mse:e/(f.paths.length*D),accuracy:ok/f.paths.length,correct:ok,total:f.paths.length};});}
  const datasets=Object.fromEntries(["A","B"].map(t=>[t,build(f.train,t)]));
  const gradientError=gradcheck(datasets.A.slice(0,4)),results=[];
  for(let phase=0;phase<phases.length;phase++){const t=phases[phase],timeline=[];for(let ep=1;ep<=epochs;ep++){step(datasets[t]);if([60,150,300].includes(ep))timeline.push({epoch:ep,validation:evaluate(f.val,t),test:evaluate(f.test,t)});}assert(Array.from(p).every(Number.isFinite),"finite weights");results.push({phase:phase+1,task:t,train:evaluate(f.train,t),validation:evaluate(f.val,t),test:evaluate(f.test,t),paths:paths(t),timeline});}
  assert(steps===900,"cadence");
  return {fixture:f.fixture,seed:f.seed,mode:mode.name,parameters:P,raw_fp64_weight_bytes:P*8,raw_fp32_equiv_bytes:P*4,hidden_per_call:H,core_calls_per_hop:calls,banks,weight_products_per_hop:calls*H*(I+O),extra_gate_products_per_hop:mode.op==="multiply"?calls*H:0,hidden_activations_per_hop:calls*H,training_core_calls:trainingCalls,evaluation_core_calls:evalCalls,optimizer_steps:steps,parameter_updates:steps*P,gradient_error:gradientError,phases:results,final_weights:Array.from(p)};
 }
 const fs=fixtures.filter(f=>!selectedFixtures||selectedFixtures.includes(f)),ms=modes.filter(m=>!selectedModes||selectedModes.includes(m.name));assert(fs.length&&ms.length,"selection");
 const runs=precomputed||fs.flatMap(f=>seeds.flatMap(seed=>{const data=dataFor(seed,f);return ms.map(m=>model(data,m));}));
 const summary=[];
 for(const f of fixtures)for(const mode of modes){const a=runs.filter(q=>q.fixture===f&&q.mode===mode.name);if(!a.length)continue;assert(a.map(q=>q.seed).sort((a,b)=>a-b).join(",")===seeds.join(","),"seed completeness");const z=a[0];summary.push({fixture:f,mode:mode.name,parameters:z.parameters,raw_fp64_weight_bytes:z.raw_fp64_weight_bytes,weight_products_per_hop:z.weight_products_per_hop,extra_gate_products_per_hop:z.extra_gate_products_per_hop,hidden_activations_per_hop:z.hidden_activations_per_hop,core_calls_per_hop:z.core_calls_per_hop,phase_mse:phases.map((_,i)=>stats(a.map(x=>x.phases[i].test.mse))),phase_accuracy:phases.map((_,i)=>stats(a.map(x=>x.phases[i].test.accuracy))),return_path8:stats(a.map(x=>x.phases[2].paths[2].accuracy)),return_path16:stats(a.map(x=>x.phases[2].paths[3].accuracy)),return_validation_mse:stats(a.map(x=>x.phases[2].validation.mse)),max_gradient_error:Math.max(...a.map(x=>x.gradient_error))});}
 const factorial=[];
 for(const f of fixtures)for(const h of [4,8]){
  const names=[`independent_add_${h}`,`independent_multiply_${h}`,`shared_add_${h}`,`shared_multiply_${h}`],a=names.map(n=>runs.filter(q=>q.fixture===f&&q.mode===n));if(a.some(x=>!x.length))continue;
  const get=(run,key)=>key==="mse"?run.phases[2].test.mse:run.phases[2].paths[2].accuracy;
  const effects={};for(const key of ["mse","path8"]){const values=seeds.map(seed=>a.map(x=>get(x.find(q=>q.seed===seed),key)));const calc=fn=>stats(values.map(fn));effects[key]={multiplication_without_sharing:calc(x=>x[1]-x[0]),sharing_without_multiplication:calc(x=>x[2]-x[0]),combined_vs_baseline:calc(x=>x[3]-x[0]),combined_vs_multiplication_only:calc(x=>x[3]-x[1]),combined_vs_sharing_only:calc(x=>x[3]-x[2]),interaction_difference_in_differences:calc(x=>x[3]-x[2]-x[1]+x[0]),combined_better_than_both_count:values.filter(x=>key==="mse"?x[3]<Math.min(x[1],x[2]):x[3]>Math.max(x[1],x[2])).length};}
  factorial.push({fixture:f,hidden_per_call:h,cell_order:names,effects});
 }
 const complete=summary.length===fixtures.length*modes.length;assert(!complete||runs.length===160,"complete campaign");assert(runs.every(q=>q.phases.every(p=>Number.isFinite(p.test.mse))),"finite metrics");
 return{experiment:"RAAN-0008A",date:"2026-12-06",parent_commit:"59234694c504a43c1b7e5cfc57ed294c065de9d4",complete,fixture:{size,concepts:N,coordinates:D,relations:R,seeds,train_edges:140,validation_edges:28,test_edges:28,path_probes:112,max_path_depth:16,epochs_per_phase:epochs,phase_schedule:phases,precision:"Float64",seed_split_offset:48001,local:"independent +/-1 shifts",coupled:"x +/- (y+1), y +/- (x+1)",ambiguity},modes,summary,factorial,runs,checks:["fresh seeds and 7x7 geometry","disjoint source-relation splits","bijective local and coupled teacher","cross-block ambiguity fixture","finite difference gradients for each parameter in each run","finite trained weights and metrics","900 optimizer steps/run","complete seed coverage"],limits:["Two synthetic 7x7 geometries; codebook is supplied; no language inference or unseen concept generalization. New seeds/splits/size relative to 0007, still closely related fixtures.","Factorial baseline is untied additive block MLP, not the full conventional MLP. Shared/untied models have identical per-query core calls and width; sharing halves independent weights and changes gradient aggregation. Product splits concept and relation/block-ID projections, uses same parameters as additive but one extra multiplication per node. Extra backward arithmetic not counted.","Block models receive only their local coordinates, relation ID, block identity; coupled teacher deliberately violates separability. Loss of cross-block access is structural, not proof that sharing itself fails. A cross-block mixer is a separate future intervention.","Parameter comparisons are raw weights only; no measured RSS, latency or FLOP parity. All calculations Float64, FP32 bytes illustrative. Independent/shared initial banks start identically within a width; full-width controls use different fan-in and initialization. No significance or universal superiority claim.","No other RAAN mechanism combined here. Final weights not optimizer checkpoints. Test results do not tune model or select thresholds; 0009 independent confirmation remains pending. Standalone Node and target hardware execution unverified."]};
}
const args=process.argv.slice(2);const fs=args.length&&args[0]!=="all"?[args[0]]:null;const ms=args.length>1?args.slice(1):null;
console.log(JSON.stringify(campaign(fs,ms,null),null,2));
