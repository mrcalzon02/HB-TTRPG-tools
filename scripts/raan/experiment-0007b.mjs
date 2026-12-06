// RAAN-0007B: isolated shared cores, frames, truncation and residual bypasses.
// node scripts/raan/experiment-0007b.mjs > raan-0007b-rerun.json
import { readFileSync } from 'node:fs';
const prior=JSON.parse(readFileSync(new URL('../../docs/raan/experiment-0007a-results.json',import.meta.url),'utf8'));
function campaign(prior){
"use strict";
const N=36,D=4,R=4,epochs=300,seeds=[7,19,41,83,131],phaseNames=["A","B","A"];
const assert=(ok,m)=>{if(!ok)throw Error(m)};
const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296;};};
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)});
const shuffle=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const vectors=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%6)/6,y=2*Math.PI*Math.floor(i/6)/6;return [Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)];});
const edge=(n,r,task)=>{const rel=task==="A"?r:[2,3,0,1][r];let x=n%6,y=Math.floor(n/6);if(rel===0)x++;if(rel===1)x--;if(rel===2)y++;if(rel===3)y--;return ((y+6)%6)*6+(x+6)%6;};
const eye=()=>Array.from({length:D},(_,i)=>Array.from({length:D},(_,j)=>Number(i===j)));
const perms=[[0,2,1,3],[3,0,2,1],[1,3,0,2],[2,1,3,0]];
const rotations=Array.from({length:R},(_,r)=>{
 const m=eye();
 for(const [a,b,t] of [[0,2,.31+.23*r],[1,3,-.47+.19*r],[0,3,.21-.13*r]]){
  const c=Math.cos(t),s=Math.sin(t),u=m[a].slice(),v=m[b].slice();
  for(let k=0;k<D;k++){m[a][k]=c*u[k]-s*v[k];m[b][k]=s*u[k]+c*v[k];}
 }return m;
});
function frame(x,r,kind,back=false){
 if(!kind)return Array.from(x);
 if(kind==="permutation"){const out=Array(D);if(back)for(let i=0;i<D;i++)out[perms[r][i]]=x[i];else for(let i=0;i<D;i++)out[i]=x[perms[r][i]];return out;}
 const m=rotations[r];return Array.from({length:D},(_,i)=>{let z=0;for(let j=0;j<D;j++)z+=(back?m[j][i]:m[i][j])*x[j];return z;});
}
for(const kind of ["permutation","rotation"])for(let r=0;r<R;r++)for(const v of vectors){
 const z=frame(v,r,kind),w=frame(z,r,kind,true);
 assert(v.every((q,i)=>Math.abs(q-w[i])<1e-12),"frame inverse");
 assert(Math.abs(v.reduce((a,b)=>a+b*b,0)-z.reduce((a,b)=>a+b*b,0))<1e-12,"frame norm");
}
function fixture(seed){const r=rng(seed),train=[],val=[],test=[];for(let rel=0;rel<R;rel++){const ids=shuffle(Array.from({length:N},(_,i)=>i),r);for(let j=0;j<N;j++)(j<4?test:j<8?val:train).push([ids[j],rel]);}
 assert(new Set([...train,...val,...test].map(p=>p.join(":"))).size===144&&train.length===112&&val.length===16&&test.length===16,"split");
 const paths=Array.from({length:64},(_,i)=>{const [n,rel]=test[i%test.length];return {n,rels:[rel,...Array.from({length:7},()=>Math.floor(r()*R))]};});
 const rr=rng(seed+991),init=Array.from({length:12},()=>Array(13).fill(0));for(let j=0;j<12;j++){for(let i=0;i<8;i++)init[j][i]=(2*rr()-1)*Math.sqrt(6/16);for(let k=0;k<4;k++)init[j][9+k]=(2*rr()-1)*Math.sqrt(6/12);}
 const br=rng(seed+7201),blockInit=Array.from({length:8},()=>Array(10).fill(0));for(let j=0;j<8;j++){for(let i=0;i<7;i++)blockInit[j][i]=(2*br()-1)*Math.sqrt(6/11);for(let k=0;k<2;k++)blockInit[j][8+k]=(2*br()-1)*Math.sqrt(6/6);}
 return {train,val,test,paths,init,blockInit};
}
const modes=[
 {name:"standard6",h:6},{name:"standard7",h:7},{name:"standard8",h:8},{name:"standard12",h:12},
 {name:"full_permutation8",h:8,frame:"permutation"},{name:"full_rotation8",h:8,frame:"rotation"},{name:"full_residual8",h:8,residual:true},
 {name:"truncate8",h:8,truncate:true},{name:"truncate_residual8",h:8,truncate:true,residual:true},
 {name:"block_independent4",h:4,block:true,independent:true},{name:"block_shared4",h:4,block:true},
 {name:"block_shared8",h:8,block:true},{name:"block_shared_permutation4",h:4,block:true,frame:"permutation"},
 {name:"block_shared_rotation4",h:4,block:true,frame:"rotation"}
];
function network(f,mode){
 const H=mode.h,I=mode.block?7:mode.truncate?6:8,O=mode.block?2:4,stride=I+1+O,unit=H*stride+O,passes=mode.block?2:1,banks=mode.independent?2:1,P=unit*banks;
 const p=new Float64Array(P),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),a=new Float64Array(H),out=new Float64Array(O),err=new Float64Array(O);
 for(let bank=0;bank<banks;bank++)for(let j=0;j<H;j++){
  const b=bank*unit+j*stride;
  if(mode.block){for(let i=0;i<I;i++)p[b+i]=f.blockInit[j][i];for(let k=0;k<O;k++)p[b+I+1+k]=f.blockInit[j][8+k];}
  else{for(let i=0;i<I;i++)p[b+i]=f.init[j][mode.truncate&&i>=2?i+2:i];for(let k=0;k<O;k++)p[b+I+1+k]=f.init[j][9+k];}
 }
 let steps=0,trainHidden=0,evalHidden=0;
 function encode(x,r){const z=frame(x,r,mode.frame),one=Array.from({length:R},(_,i)=>Number(i===r));if(mode.block)return {x:z,inputs:[[z[0],z[1],...one,-1],[z[2],z[3],...one,1]]};return {x:z,inputs:[[...z.slice(0,mode.truncate?2:4),...one]]};}
 function sample(x,r,y){const e=encode(x,r);return {inputs:e.inputs,base:e.x,target:frame(y,r,mode.frame)};}
 function forward(input,bank){const start=bank*unit;for(let k=0;k<O;k++)out[k]=p[start+H*stride+k];for(let j=0;j<H;j++){const b=start+j*stride;let z=p[b+I];for(let i=0;i<I;i++)z+=p[b+i]*input[i];a[j]=Math.tanh(z);for(let k=0;k<O;k++)out[k]+=p[b+I+1+k]*a[j];}}
 function loss(data){let s=0;for(const q of data)for(let pass=0;pass<passes;pass++){const bank=mode.independent?pass:0;forward(q.inputs[pass],bank);for(let k=0;k<O;k++){const i=pass*O+k;s+=(out[k]+(mode.residual?q.base[i]:0)-q.target[i])**2;}}return s/(data.length*D);}
 function gradient(data){g.fill(0);for(const q of data)for(let pass=0;pass<passes;pass++){const bank=mode.independent?pass:0,start=bank*unit;forward(q.inputs[pass],bank);for(let k=0;k<O;k++){const i=pass*O+k;err[k]=2*(out[k]+(mode.residual?q.base[i]:0)-q.target[i])/(data.length*D);g[start+H*stride+k]+=err[k];}for(let j=0;j<H;j++){const b=start+j*stride;let d=0;for(let k=0;k<O;k++){g[b+I+1+k]+=err[k]*a[j];d+=err[k]*p[b+I+1+k];}d*=1-a[j]*a[j];g[b+I]+=d;for(let i=0;i<I;i++)g[b+i]+=d*q.inputs[pass][i];}}}
 function gradcheck(data){gradient(data);const gg=Array.from(g);let max=0;for(let i=0;i<P;i++){const old=p[i],eps=1e-5;p[i]=old+eps;const a=loss(data);p[i]=old-eps;const b=loss(data);p[i]=old;max=Math.max(max,Math.abs((a-b)/(2*eps)-gg[i]));}assert(max<1e-7,"gradient "+mode.name+" "+max);return max;}
 function step(data){gradient(data);trainHidden+=data.length*H*passes;steps++;const c1=1-Math.pow(.9,steps),c2=1-Math.pow(.999,steps);for(let i=0;i<P;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/c1)/(Math.sqrt(v[i]/c2)+1e-8);}}
 function predict(x,r){const q=encode(x,r),z=[];for(let pass=0;pass<passes;pass++){forward(q.inputs[pass],mode.independent?pass:0);for(let k=0;k<O;k++)z.push(out[k]+(mode.residual?q.x[pass*O+k]:0));}evalHidden+=H*passes;return frame(z,r,mode.frame,true);}
 function decode(x){let best=0,bd=Infinity;for(let j=0;j<N;j++){let s=0;for(let k=0;k<D;k++)s+=(x[k]-vectors[j][k])**2;if(s<bd){best=j;bd=s;}}return best;}
 function evaluate(pairs,t){let mse=0,correct=0;for(const [n,r] of pairs){const goal=edge(n,r,t),y=predict(vectors[n],r);for(let k=0;k<D;k++)mse+=(y[k]-vectors[goal][k])**2;correct+=Number(decode(y)===goal);}return{mse:mse/(pairs.length*D),correct,total:pairs.length,accuracy:correct/pairs.length};}
 function rollout(t){return[2,4,8].map(depth=>{let correct=0,mse=0;for(const path of f.paths){let n=path.n,x=vectors[n].slice();for(let i=0;i<depth;i++){n=edge(n,path.rels[i],t);x=predict(x,path.rels[i]);}correct+=Number(decode(x)===n);for(let k=0;k<D;k++)mse+=(x[k]-vectors[n][k])**2;}return{depth,correct,total:f.paths.length,accuracy:correct/f.paths.length,mse:mse/(f.paths.length*D)};});}
 const data=Object.fromEntries(["A","B"].map(t=>[t,f.train.map(([n,r])=>sample(vectors[n],r,vectors[edge(n,r,t)]))]));
 const gradError=gradcheck(data.A.slice(0,4)),phases=[];
 for(let phase=0;phase<3;phase++){const t=phaseNames[phase],start=evaluate(f.test,t),timeline=[];
 for(let ep=1;ep<=epochs;ep++){step(data[t]);if([1,60,150,300].includes(ep))timeline.push({epoch:ep,validation:evaluate(f.val,t),test:evaluate(f.test,t)});}
 assert(Array.from(p).every(Number.isFinite),"finite weights");phases.push({phase:phase+1,task:t,start,train:evaluate(f.train,t),validation:evaluate(f.val,t),test:evaluate(f.test,t),paths:rollout(t),timeline});
 }
 assert(steps===900,"steps");
 return {mode:mode.name,parameters:P,weight_bytes_fp64:P*8,weight_bytes_fp32_equiv:P*4,hidden_width_per_call:H,passes,independent_banks:banks,input_width:I,output_width:O,forward_weight_products_per_query:passes*H*(I+O),hidden_activations_per_query:passes*H,frame_products_per_query:mode.frame==="rotation"?2*D*D:0,frame_metadata_values:mode.frame==="rotation"?R*D*D:mode.frame==="permutation"?R*D:0,train_hidden_evaluations:trainHidden,evaluation_hidden_evaluations:evalHidden,optimizer_steps:steps,optimizer_parameter_updates:steps*P,finite_difference_max_error:gradError,phases,final_weights:Array.from(p)};
}
const fixtures=seeds.map(fixture),runs=modes.flatMap(mode=>seeds.map((seed,i)=>({seed,...network(fixtures[i],mode)})));
const summary=modes.map(mode=>{const a=runs.filter(x=>x.mode===mode.name),z=a[0];return{mode:mode.name,parameters:z.parameters,weight_bytes_fp64:z.weight_bytes_fp64,passes:z.passes,hidden_width_per_call:z.hidden_width_per_call,forward_weight_products_per_query:z.forward_weight_products_per_query,hidden_activations_per_query:z.hidden_activations_per_query,frame_products_per_query:z.frame_products_per_query,frame_metadata_values:z.frame_metadata_values,train_hidden_evaluations:z.train_hidden_evaluations,optimizer_parameter_updates:z.optimizer_parameter_updates,phase_mse:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].test.mse))),phase_accuracy:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].test.accuracy))),phase_path8:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].paths[2].accuracy))),return_validation_mse:stats(a.map(q=>q.phases[2].validation.mse)),max_gradient_error:Math.max(...a.map(q=>q.finite_difference_max_error))};});
const comparisons=[["full_permutation8","standard8"],["full_rotation8","standard8"],["full_residual8","standard8"],["truncate8","standard8"],["truncate_residual8","truncate8"],["truncate_residual8","full_residual8"],["truncate_residual8","standard7"],["block_shared4","block_independent4"],["block_shared8","block_independent4"],["block_shared8","standard6"],["block_shared_permutation4","block_shared4"],["block_shared_rotation4","block_shared4"]];
const paired=comparisons.map(([a,b])=>{const x=runs.filter(q=>q.mode===a),y=runs.filter(q=>q.mode===b),d=x.map((q,i)=>q.phases[2].test.mse-y[i].phases[2].test.mse),p=x.map((q,i)=>q.phases[2].paths[2].accuracy-y[i].phases[2].paths[2].accuracy);return {variant:a,control:b,return_mse_difference:stats(d),mse_wins:d.filter(z=>z<0).length,path8_difference:stats(p),path8_wins:p.filter(z=>z>0).length,paired_seeds:seeds.length};});
const baselineReplay=["standard8","standard12"].map(mode=>{const now=summary.find(x=>x.mode===mode),old=prior.summary.find(x=>x.mode===mode);const d=Math.max(...now.phase_mse.map((q,i)=>Math.abs(q.mean-old.phase_mse[i].mean)),...now.phase_accuracy.map((q,i)=>Math.abs(q.mean-old.phase_accuracy[i].mean)),...now.phase_path8.map((q,i)=>Math.abs(q.mean-old.phase_path8[i].mean)));assert(d<1e-9,"baseline replay "+mode+" "+d);return{mode,max_absolute_metric_difference:d};});
assert(runs.length===70&&runs.every(q=>q.phases.every(p=>Number.isFinite(p.test.mse))),"complete finite runs");
assert(summary.find(x=>x.mode==="block_shared4").parameters===42&&summary.find(x=>x.mode==="block_independent4").parameters===84&&summary.find(x=>x.mode==="block_shared8").parameters===82,"bank parameter formula");
// Hard truncation counterexample: a fixed two-coordinate window cannot distinguish
// different y positions of a torus at the same x; the fixed residual bypass retains them.
const collisions=[];for(let i=0;i<N;i++)for(let j=i+1;j<N;j++)if(vectors[i].slice(0,2).every((x,k)=>Math.abs(x-vectors[j][k])<1e-12))collisions.push([i,j]);
assert(collisions.length===90&&collisions.every(([i,j])=>Array.from({length:R},(_,r)=>edge(i,r,"A")!==edge(j,r,"A")).every(Boolean)),"truncation collisions");
return{experiment:"RAAN-0007B",date:"2026-12-06",parent:"RAAN-0007A",parent_commit:"39f64d24f65134fe7aa48a229f70f161545007bd",fixture:{concepts:N,dimensions:D,relations:R,seeds,train_edges:112,validation_edges:16,test_edges:16,paths_per_seed:64,epochs_per_phase:epochs,phase_schedule:phaseNames,precision:"FP64 weights/Adam",permutations:perms,rotations},modes,baselineReplay,summary,paired,runs,truncation_collision_fixture:{unordered_pairs:collisions.length,pairs:collisions,interpretation:"same first two coordinates, different full target under same relation; deterministic hard-window-only network cannot separate them"},checks:["disjoint edge splits","orthogonal frame roundtrip and norm","finite differences for every parameter in every run","900 steps per run","parent aggregate metric replay","shared/independent parameter counts","hard-truncation indistinguishable pairs","complete finite 70-run campaign"],limitations:["Same synthetic torus/known codebook and reused test split as parent; not fresh confirmation, semantic inference, or new graph generalization.","Fixed relation-conditioned coordinate frames are arbitrary, not learned or derived from teacher transitions. Transformation of both source and output changes inductive bias, not input information.","Residual skip preserves full state and makes identity mappings cheap; task favors local displacement. Truncated residual is not reversible, nor a proof of generic reconstruction.","Shared block cores use a supplied block-identity scalar; independent cores receive the same scalar and start identically. One shared parameter update receives gradients from both calls. Shared-width8 has more compute than independent-width4 at nearly equal parameter count.","Only raw weights and explicit approximate forward weight-product counts are reported, not full FLOPs, memory, time or hardware speed. Rotation counted as naive dense products; permutation indexing and metadata cost extra. Training precomputes frames; evaluation counts are separate. Float64 execution, FP32 equivalents only.","No cross-family stacking of multiplicative/tangent/gain/topology methods. Rotations/permutations within shared-block family are matched single-factor comparisons, and residual within truncation is matched bypass comparison.","Five seeds, one dataset family, no significance claim. Final weights are not optimizer checkpoints. Node and target-hardware execution unverified."]};
}
console.log(JSON.stringify(campaign(prior),null,2));
