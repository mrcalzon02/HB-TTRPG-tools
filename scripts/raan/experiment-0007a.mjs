// RAAN-0007A: controlled multiplicative and geometric feature node experiments.
// node scripts/raan/experiment-0007a.mjs > raan-0007a-rerun.json
import { readFileSync } from 'node:fs';
const prior=JSON.parse(readFileSync(new URL('../../docs/raan/experiment-0006-results.json',import.meta.url),'utf8'));
function campaign(prior){
"use strict";
const N=36,D=4,R=4,O=4,epochs=300,seeds=[7,19,41,83,131],phaseNames=["A","B","A"];
const assert=(ok,m)=>{if(!ok)throw Error(m)};
const rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(1664525,s)+1013904223)>>>0;return s/4294967296;};};
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(x=>(x-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)});
const shuffle=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;};
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const norm=a=>Math.sqrt(dot(a,a));
function cos(a,b){const z=norm(a)*norm(b);return z<=1e-12?0:Math.max(-1,Math.min(1,dot(a,b)/z));}
const vectors=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%6)/6,y=2*Math.PI*Math.floor(i/6)/6;return [Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)];});
const edge=(n,r,task)=>{const rel=task==="A"?r:[2,3,0,1][r];let x=n%6,y=Math.floor(n/6);if(rel===0)x++;if(rel===1)x--;if(rel===2)y++;if(rel===3)y--;return ((y+6)%6)*6+(x+6)%6;};
const anchorIds=[0,1,4,7,11,14,19,27,34],landmarkIds=[0,7,19,34],referenceIds=[0,8,17,25];
const anchors=anchorIds.map(i=>vectors[i]),landmarks=landmarkIds.map(i=>vectors[i]),refs=referenceIds.map(i=>vectors[i].map(x=>x/Math.sqrt(2)));
const profile=v=>anchors.map(a=>cos(v,a));
const landmarkProfiles=landmarks.map(profile);
function rawAux(v,r,kind){
 if(kind==="duplicate")return v.slice();
 if(kind==="direct")return landmarks.map(a=>cos(v,a));
 if(kind==="nested"){const p=profile(v);return landmarkProfiles.map(q=>cos(p,q));}
 const a=refs[r],c=dot(v,a),p=a.map(x=>c*x);
 if(kind==="parallel")return p;
 if(kind==="tangent")return v.map((x,i)=>x-p[i]);
 throw Error("unknown auxiliary");
}
const auxKinds=["duplicate","direct","nested","parallel","tangent"],scales={};
for(const kind of auxKinds){const rows=vectors.flatMap(v=>Array.from({length:R},(_,r)=>rawAux(v,r,kind)));scales[kind]=Array.from({length:D},(_,i)=>{const m=mean(rows.map(x=>x[i])),sd=Math.sqrt(mean(rows.map(x=>(x[i]-m)**2)));assert(sd>1e-10,"constant aux channel "+kind);return {mean:m,scale:Math.sqrt(.5)/sd};});}
for(const v of vectors)for(let r=0;r<R;r++){const t=rawAux(v,r,"tangent"),p=rawAux(v,r,"parallel");assert(Math.abs(dot(t,refs[r]))<1e-12&&v.every((x,i)=>Math.abs(x-p[i]-t[i])<1e-12),"tangent geometry");}
assert(rawAux([0,0,0,0],0,"nested").every(x=>x===0),"zero cosine guard");
function encode(v,r,kind){const x=[...v,...Array.from({length:R},(_,i)=>Number(i===r))];if(kind){const a=rawAux(v,r,kind);for(let i=0;i<D;i++)x.push((a[i]-scales[kind][i].mean)*scales[kind][i].scale);}return x;}
function fixture(seed){const r=rng(seed),train=[],val=[],test=[];for(let rel=0;rel<R;rel++){const ids=shuffle(Array.from({length:N},(_,i)=>i),r);for(let j=0;j<N;j++)(j<4?test:j<8?val:train).push([ids[j],rel]);}
 const key=a=>a.join(":");assert(new Set([...train,...val,...test].map(key)).size===N*R&&train.length===112&&val.length===16&&test.length===16,"split");
 const paths=Array.from({length:64},(_,i)=>{const [n,rel]=test[i%test.length];return{n,rels:[rel,...Array.from({length:7},()=>Math.floor(r()*R))]};});
 const rr=rng(seed+991),init=Array.from({length:12},()=>Array(13).fill(0));
 for(let j=0;j<12;j++){for(let i=0;i<8;i++)init[j][i]=(2*rr()-1)*Math.sqrt(6/(8+8));for(let k=0;k<4;k++)init[j][9+k]=(2*rr()-1)*Math.sqrt(6/(8+4));}
 return{train,val,test,paths,init};
}
const modes=[
{name:"standard8",h:8},{name:"standard10",h:10},{name:"standard12",h:12},
{name:"multiplicative_residual8",h:8,op:"residual"},
{name:"multiplicative_product8",h:8,op:"product"},
{name:"duplicate_aux8",h:8,aux:"duplicate"},{name:"direct_cosine_aux8",h:8,aux:"direct"},
{name:"nested_cosine_aux8",h:8,aux:"nested"},{name:"longitudinal_aux8",h:8,aux:"parallel"},
{name:"tangential_aux8",h:8,aux:"tangent"}
];
function network(f,mode){
 const H=mode.h,I=mode.aux?12:8,stride=I+1+O,P=H*stride+O,offset=H*stride;
 const p=new Float64Array(P),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),a=new Float64Array(H),sx=new Float64Array(H),sr=new Float64Array(H),out=new Float64Array(O),err=new Float64Array(O);
 for(let j=0;j<H;j++){const b=j*stride;for(let i=0;i<8;i++)p[b+i]=f.init[j][i];for(let k=0;k<O;k++)p[b+I+1+k]=f.init[j][9+k];}
 let trainForward=0,evalForward=0,updates=0;
 function forward(x){
  for(let k=0;k<O;k++)out[k]=p[offset+k];
  for(let j=0;j<H;j++){
   const b=j*stride;let z=p[b+I];
   if(mode.op){let u=0,w=0;for(let i=0;i<D;i++)u+=p[b+i]*x[i];for(let i=D;i<8;i++)w+=p[b+i]*x[i];sx[j]=u;sr[j]=w;z+=mode.op==="residual"?u+w+u*w:u*w;}
   else for(let i=0;i<I;i++)z+=p[b+i]*x[i];
   a[j]=Math.tanh(z);
   for(let k=0;k<O;k++)out[k]+=p[b+I+1+k]*a[j];
  }
 }
 function gradient(data){
  g.fill(0);
  for(const q of data){
   forward(q.x);for(let k=0;k<O;k++){err[k]=2*(out[k]-q.y[k])/(data.length*O);g[offset+k]+=err[k];}
   for(let j=0;j<H;j++){
    const b=j*stride;let d=0;for(let k=0;k<O;k++){g[b+I+1+k]+=err[k]*a[j];d+=err[k]*p[b+I+1+k];}
    d*=1-a[j]*a[j];g[b+I]+=d;
    if(mode.op){const residual=mode.op==="residual"?1:0;for(let i=0;i<D;i++)g[b+i]+=d*xval(q,i)*(residual+sr[j]);for(let i=D;i<8;i++)g[b+i]+=d*xval(q,i)*(residual+sx[j]);}
    else for(let i=0;i<I;i++)g[b+i]+=d*q.x[i];
   }
  }
 }
 const xval=(q,i)=>q.x[i];
 function loss(data){let s=0;for(const q of data){forward(q.x);for(let k=0;k<O;k++)s+=(out[k]-q.y[k])**2;}return s/(data.length*O);}
 function gradcheck(data){gradient(data);const actual=Array.from(g);let max=0;for(let i=0;i<P;i++){const old=p[i],eps=1e-5;p[i]=old+eps;const a=loss(data);p[i]=old-eps;const b=loss(data);p[i]=old;const expected=(a-b)/(2*eps);max=Math.max(max,Math.abs(expected-actual[i]));}assert(max<1e-7,"finite-difference gradient "+mode.name+" "+max);return max;}
 function step(data){gradient(data);trainForward+=data.length*H;updates++;for(let i=0;i<P;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/(1-Math.pow(.9,updates)))/(Math.sqrt(v[i]/(1-Math.pow(.999,updates)))+1e-8);}}
 function decode(x){let best=0,bd=Infinity;for(let j=0;j<N;j++){let s=0;for(let k=0;k<O;k++)s+=(x[k]-vectors[j][k])**2;if(s<bd){best=j;bd=s;}}return best;}
 function evaluate(data){let loss=0,correct=0;for(const q of data){forward(q.x);for(let k=0;k<O;k++)loss+=(out[k]-q.y[k])**2;correct+=Number(decode(out)===q.target);}evalForward+=data.length*H;return{mse:loss/(data.length*O),accuracy:correct/data.length,correct,total:data.length};}
 function rollout(task){return[2,4,8].map(depth=>{let ok=0,loss=0;for(const path of f.paths){let node=path.n,x=vectors[node].slice();for(let t=0;t<depth;t++){node=edge(node,path.rels[t],task);forward(encode(x,path.rels[t],mode.aux));x=Array.from(out);evalForward+=H;}ok+=Number(decode(x)===node);for(let k=0;k<O;k++)loss+=(x[k]-vectors[node][k])**2;}return{depth,accuracy:ok/f.paths.length,correct:ok,total:f.paths.length,mse:loss/(f.paths.length*O)};});}
 const mk=(pairs,t)=>pairs.map(([n,r])=>({x:encode(vectors[n],r,mode.aux),y:vectors[edge(n,r,t)],target:edge(n,r,t)}));
 const data={A:{train:mk(f.train,"A"),val:mk(f.val,"A"),test:mk(f.test,"A")},B:{train:mk(f.train,"B"),val:mk(f.val,"B"),test:mk(f.test,"B")}};
 const finiteDifference=gradcheck(data.A.train.slice(0,4));
 const phases=[];
 for(let phase=0;phase<3;phase++){const task=phaseNames[phase],d=data[task],start=evaluate(d.test),timeline=[];
  for(let ep=1;ep<=epochs;ep++){step(d.train);if([1,60,150,300].includes(ep))timeline.push({epoch:ep,test:evaluate(d.test),validation:evaluate(d.val)});}
  assert(Array.from(p).every(Number.isFinite),"weights finite");
  phases.push({phase:phase+1,task,start,train:evaluate(d.train),validation:evaluate(d.val),test:evaluate(d.test),paths:rollout(task),timeline});
 }
 assert(updates===900,"optimizer steps");
 return{mode:mode.name,parameters:P,weight_bytes_fp64:p.byteLength,weight_bytes_fp32_equivalent:P*4,input_width:I,hidden_width:H,finite_difference_max_error:finiteDifference,training_hidden_evaluations:trainForward,evaluation_hidden_evaluations:evalForward,optimizer_steps:updates,phases,final_weights:Array.from(p)};
}
const fixtures=seeds.map(fixture),runs=modes.flatMap(mode=>seeds.map((seed,i)=>({seed,...network(fixtures[i],mode)})));
const summary=modes.map(mode=>{const a=runs.filter(x=>x.mode===mode.name);return{mode:mode.name,parameters:a[0].parameters,weight_bytes_fp64:a[0].weight_bytes_fp64,input_width:a[0].input_width,hidden_width:a[0].hidden_width,phase_mse:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].test.mse))),phase_accuracy:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].test.accuracy))),phase_path8:phaseNames.map((_,i)=>stats(a.map(q=>q.phases[i].paths[2].accuracy))),return_validation_mse:stats(a.map(q=>q.phases[2].validation.mse)),mean_early_return_mse:mean(a.map(q=>q.phases[2].timeline[1].test.mse)),training_hidden_evaluations:a[0].training_hidden_evaluations,max_gradient_error:Math.max(...a.map(q=>q.finite_difference_max_error))};});
const comparisons=[["multiplicative_residual8","standard8"],["multiplicative_product8","standard8"],["nested_cosine_aux8","direct_cosine_aux8"],["direct_cosine_aux8","duplicate_aux8"],["nested_cosine_aux8","duplicate_aux8"],["tangential_aux8","longitudinal_aux8"],["tangential_aux8","duplicate_aux8"],["longitudinal_aux8","duplicate_aux8"]];
const paired=comparisons.map(([a,b])=>{const x=runs.filter(q=>q.mode===a),y=runs.filter(q=>q.mode===b),d=x.map((q,i)=>q.phases[2].test.mse-y[i].phases[2].test.mse),p=x.map((q,i)=>q.phases[2].paths[2].accuracy-y[i].phases[2].paths[2].accuracy);return{variant:a,control:b,return_mse_difference:stats(d),mse_wins:d.filter(z=>z<0).length,path8_difference:stats(p),path8_wins:p.filter(z=>z>0).length,paired_seeds:seeds.length};});
const baselineReplay=["standard8","standard12"].map(mode=>{const current=summary.find(x=>x.mode===mode),old=prior.summary.find(x=>x.mode===mode),err=Math.max(...current.phase_mse.map((x,i)=>Math.abs(x.mean-old.phase_mse[i])),...current.phase_accuracy.map((x,i)=>Math.abs(x.mean-old.phase_accuracy[i])),...current.phase_path8.map((x,i)=>Math.abs(x.mean-old.phase_path8_accuracy[i])));assert(err<1e-9,"parent replay "+mode+" "+err);return{mode,max_absolute_metric_difference:err};});
assert(runs.length===50&&runs.every(x=>x.phases.every(p=>Number.isFinite(p.test.mse))),"complete finite");
return{experiment:"RAAN-0007A",date:"2026-12-06",parent:"RAAN-0006",parent_commit:"5871bda4e339344b7a8fb5fae1b9da837ad3e915",fixture:{concepts:N,dimensions:D,relation_count:R,seeds,train_edges:112,validation_edges:16,test_edges:16,paths_per_seed:64,epochs_per_phase:epochs,phase_schedule:phaseNames,precision:"FP64 weights and Adam",anchorIds,landmarkIds,referenceIds,scales,aux_target_rms:Math.sqrt(.5),cosine_zero_policy:"auxiliary score 0 if either norm product <=1e-12; then apply fixed centering/scaling"},modes,baselineReplay,summary,paired,runs,checks:["disjoint edge splits","tangential orthogonality and reconstruction","explicit zero-profile guard","finite difference for every trainable parameter in every run","900 steps per run","parent baseline metric replay","complete finite 50-run campaign"],limitations:["Same torus and exposed concept codebook as RAAN-0006; no fresh confirmation set, unseen concepts, learned embeddings or semantic language evidence.","Fixed features, not trainable nested/tangent operators. Anchor/reference identities were chosen without relation targets but are not optimized. Standardization uses all known concept coordinates and all relation IDs, not targets or edges; transductive fixture.","Auxiliary models add four inputs and 32 weights; compare matched 140-parameter duplicate control and 108/134/160-parameter standard width controls. Fixed feature calculations and anchor storage extra; not matched compute.","Multiplicative variants have same parameter count as standard8 but extra multiplications and different initial functions; no exact equal-FLOP claim.","Final weights are stored, not optimizer/checkpoint state. Node execution and measured peak memory/wall time on owner hardware remain unverified.","One synthetic family, five paired seeds, no significance testing; standard deviation is descriptive population SD. No cross-family combined tests."]};
}
console.log(JSON.stringify(campaign(prior),null,2));
