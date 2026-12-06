// RAAN-0008C: nested cosine × tangent; matched two-slot factorial, anchor-metric identity.
// node scripts/raan/experiment-0008c.mjs > raan-0008c-rerun.json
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
 for(const h of [8,13])modes.push({name:`full_add_${h}`,h,op:"add",aux:[]});
 for(const k of ["duplicate","direct","nested","tangent"])modes.push({name:`${k}_add_8`,h:8,op:"add",aux:[k]});
 for(const a of ["duplicate","direct","nested"])for(const b of ["duplicate","tangent"])modes.push({name:`${a}_${b}_add_8`,h:8,op:"add",aux:[a,b]});
 const referenceIds=[0,8,17,25],anchorIds=[0,1,4,7,11,14,19,27,34],landmarkIds=[0,7,19,34];
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>Math.sqrt(dot(a,a)),unit=a=>{const n=norm(a);return n>1e-12?a.map(v=>v/n):a.map(()=>0);};
 const refs=referenceIds.map(i=>V[i].map(x=>x/Math.sqrt(2))),anchors=anchorIds.map(i=>unit(V[i])),landmarks=landmarkIds.map(i=>unit(V[i]));
 const gram=as=>Array.from({length:D},(_,i)=>Array.from({length:D},(_,j)=>as.reduce((s,a)=>s+a[i]*a[j],0)));
 const apply=(m,x)=>m.map(row=>dot(row,x));
 const G=gram(anchors),balanced=V.map(unit),Gbal=gram(balanced);
 const profile=(x,as)=>as.map(a=>dot(x,a));
 function nestedExplicit(x,y,as){const a=unit(profile(x,as)),b=unit(profile(y,as));return dot(a,b);}
 function nestedMetric(x,y,m){const dx=dot(x,apply(m,x)),dy=dot(y,apply(m,y));return dx<=1e-24||dy<=1e-24?0:dot(x,apply(m,y))/Math.sqrt(dx*dy);}
 const metricLandmarks=landmarks.map(l=>{const gl=apply(G,l),n=Math.sqrt(dot(l,gl));assert(n>1e-12,"landmark norm");return gl.map(v=>v/n);});
 function nestedFast(x){const gx=apply(G,x),n2=dot(x,gx);if(n2<=1e-24)return landmarks.map(()=>0);const inv=1/Math.sqrt(n2);return metricLandmarks.map(l=>dot(x,l)*inv);}
 function auxRaw(x,rel,kind){
  if(kind==="duplicate")return x.slice();
  if(kind==="direct"){const u=unit(x);return landmarks.map(l=>dot(u,l));}
  if(kind==="nested")return nestedFast(x);
  const a=refs[rel],d=dot(x,a),p=a.map(v=>d*v);return kind==="parallel"?p:x.map((v,i)=>v-p[i]);
 }
 let maxMetricError=0,maxBalancedError=0,maxFastError=0,maxAnchorDifference=0;
 const pr=rng(76521),probes=[...V,[0,0,0,0],...Array.from({length:32},()=>Array.from({length:D},()=>2*pr()-1))];
 for(const x of probes){for(const y of probes){const ex=nestedExplicit(x,y,anchors),m=nestedMetric(x,y,G),bal=nestedExplicit(x,y,balanced),raw=dot(unit(x),unit(y));maxMetricError=Math.max(maxMetricError,Math.abs(ex-m));maxBalancedError=Math.max(maxBalancedError,Math.abs(bal-raw));maxAnchorDifference=Math.max(maxAnchorDifference,Math.abs(ex-raw));}const z=nestedFast(x);for(let i=0;i<landmarks.length;i++)maxFastError=Math.max(maxFastError,Math.abs(z[i]-nestedExplicit(x,landmarks[i],anchors)));}
 assert(maxMetricError<1e-12&&maxBalancedError<1e-12&&maxFastError<1e-12,"metric identity");
 assert(maxAnchorDifference>.01,"nonisotropic anchor effect");
 assert(nestedFast([0,0,0,0]).every(x=>x===0),"zero guard");
 const balancedDeviation=Math.max(...Gbal.flatMap((row,i)=>row.map((x,j)=>Math.abs(x-(i===j?N/D:0)))));
 assert(balancedDeviation<1e-12,"balanced gram");
 for(const x of V)for(let rel=0;rel<R;rel++){const t=auxRaw(x,rel,"tangent"),p=auxRaw(x,rel,"parallel");assert(Math.abs(dot(t,refs[rel]))<1e-12&&x.every((v,i)=>Math.abs(v-t[i]-p[i])<1e-12),"tangent identity");}
 const scales={};
 for(const kind of ["duplicate","direct","nested","tangent"]){const a=V.flatMap(x=>Array.from({length:R},(_,r)=>auxRaw(x,r,kind)));scales[kind]=Array.from({length:D},(_,i)=>{const m=mean(a.map(q=>q[i])),sd=Math.sqrt(mean(a.map(q=>(q[i]-m)**2)));assert(sd>1e-12,"nonconstant auxiliary");return{mean:m,scale:Math.sqrt(.5)/sd};});}
 const geometry={anchorIds,landmarkIds,referenceIds,anchor_gram:G,balanced_gram:Gbal,balanced_gram_max_error:balancedDeviation,max_metric_equivalence_error:maxMetricError,max_balanced_vs_direct_error:maxBalancedError,max_fast_vs_explicit_error:maxFastError,max_nonuniform_nested_vs_direct_difference:maxAnchorDifference,probe_vectors:probes.length,probe_pairs:probes.length**2,metric_landmarks:metricLandmarks,feature_products_note:"counts approximate implementation products, excluding additions, indexing, zero guards, square roots and divisions; repeated slots counted independently; duplicate 4, direct 28 (4 squared norm, 4 normalization, 16 dots, 4 scaling), nested metric 44 (16 Gx,4 quadratic form,16 landmark dots,4 norm rescale,4 standardization), tangent 12; explicit nested profiles would use 89 products with normalized landmark profiles and no separate input normalization."};
 function dataFor(seed,fixture){
  const r=rng(seed+48001),train=[],val=[],test=[];
  for(let rel=0;rel<R;rel++){const ids=shuffle(Array.from({length:N},(_,i)=>i),r);for(let j=0;j<N;j++)(j<7?test:j<14?val:train).push([ids[j],rel]);}
  assert(new Set([...train,...val,...test].map(q=>q.join(":"))).size===N*R&&train.length===140&&val.length===28&&test.length===28,"disjoint splits");
  const paths=Array.from({length:112},(_,i)=>{const [n,rel]=test[i%test.length];return{n,rels:[rel,...Array.from({length:15},()=>Math.floor(r()*R))]};});
  return{train,val,test,paths,fixture,seed};
 }
 function model(f,mode){
  const H=mode.h,coord=4+4*mode.aux.length,I=coord+R,O=D,calls=1,banks=1,stride=I+1+O,unit=H*stride+O,P=unit;
  const p=new Float64Array(P),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),a=new Float64Array(H),u=new Float64Array(H),w=new Float64Array(H),out=new Float64Array(O),err=new Float64Array(O);
  const r=rng(f.seed+81013),init=new Float64Array(unit);
  for(let j=0;j<H;j++){const b=j*stride;for(let i=0;i<8;i++){const k=i>=4?i+4*mode.aux.length:i;init[b+k]=(2*r()-1)*Math.sqrt(6/(8+H));}for(let k=0;k<O;k++)init[b+I+1+k]=(2*r()-1)*Math.sqrt(6/(H+O));}
  if(mode.aux.length)assert(Array.from({length:H},(_,j)=>Array.from(init.slice(j*stride+4,j*stride+coord))).flat().every(v=>v===0),"zero aux initialization");
  for(let b=0;b<banks;b++)p.set(init,b*unit);
  let steps=0,trainingCalls=0,evalCalls=0;
  const c1=Array.from({length:901},(_,i)=>1-Math.pow(.9,i)),c2=Array.from({length:901},(_,i)=>1-Math.pow(.999,i));
  const oneHot=Array.from({length:R},(_,r)=>Array.from({length:R},(_,i)=>Number(i===r)));
  function inputs(x,rel){const a=mode.aux.flatMap(kind=>auxRaw(x,rel,kind).map((v,i)=>(v-scales[kind][i].mean)*scales[kind][i].scale));return [[...x,...a,...oneHot[rel]]];}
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
  return {fixture:f.fixture,seed:f.seed,mode:mode.name,parameters:P,raw_fp64_weight_bytes:P*8,raw_fp32_equiv_bytes:P*4,hidden_per_call:H,core_calls_per_hop:calls,banks,weight_products_per_hop:calls*H*(I+O),extra_gate_products_per_hop:mode.op==="multiply"?calls*H:0,feature_products_per_hop:mode.aux.reduce((s,k)=>s+({duplicate:4,direct:28,nested:44,tangent:12}[k]),0),hidden_activations_per_hop:calls*H,training_core_calls:trainingCalls,evaluation_core_calls:evalCalls,optimizer_steps:steps,parameter_updates:steps*P,gradient_error:gradientError,phases:results,final_weights:Array.from(p)};
 }
 const fs=fixtures.filter(f=>!selectedFixtures||selectedFixtures.includes(f)),ms=modes.filter(m=>!selectedModes||selectedModes.includes(m.name));assert(fs.length&&ms.length,"selection");
 const runs=precomputed||fs.flatMap(f=>seeds.flatMap(seed=>{const data=dataFor(seed,f);return ms.map(m=>model(data,m));}));
 const summary=[];
 for(const f of fixtures)for(const mode of modes){const a=runs.filter(q=>q.fixture===f&&q.mode===mode.name);if(!a.length)continue;assert(a.map(q=>q.seed).sort((a,b)=>a-b).join(",")===seeds.join(","),"seed completeness");const z=a[0];summary.push({fixture:f,mode:mode.name,parameters:z.parameters,raw_fp64_weight_bytes:z.raw_fp64_weight_bytes,weight_products_per_hop:z.weight_products_per_hop,extra_gate_products_per_hop:z.extra_gate_products_per_hop,feature_products_per_hop:z.feature_products_per_hop,hidden_activations_per_hop:z.hidden_activations_per_hop,core_calls_per_hop:z.core_calls_per_hop,phase_mse:phases.map((_,i)=>stats(a.map(x=>x.phases[i].test.mse))),phase_accuracy:phases.map((_,i)=>stats(a.map(x=>x.phases[i].test.accuracy))),return_path8:stats(a.map(x=>x.phases[2].paths[2].accuracy)),return_path16:stats(a.map(x=>x.phases[2].paths[3].accuracy)),return_validation_mse:stats(a.map(x=>x.phases[2].validation.mse)),max_gradient_error:Math.max(...a.map(x=>x.gradient_error))});}
 const factorial=[];
 for(const f of fixtures)for(const control of ["duplicate","direct"]){
  const names=[`${control}_duplicate_add_8`,"nested_duplicate_add_8",`${control}_tangent_add_8`,"nested_tangent_add_8"],a=names.map(n=>runs.filter(q=>q.fixture===f&&q.mode===n));if(a.some(x=>!x.length))continue;
  const get=(run,key)=>key==="mse"?run.phases[2].test.mse:key==="path8"?run.phases[2].paths[2].accuracy:run.phases[2].paths[3].accuracy;
  const effects={};for(const key of ["mse","path8","path16"]){const values=seeds.map(seed=>a.map(x=>get(x.find(q=>q.seed===seed),key)));const calc=fn=>stats(values.map(fn));effects[key]={nested_without_tangent:calc(x=>x[1]-x[0]),tangent_at_control:calc(x=>x[2]-x[0]),combined_vs_baseline:calc(x=>x[3]-x[0]),combined_vs_nested_only:calc(x=>x[3]-x[1]),combined_vs_tangent_only:calc(x=>x[3]-x[2]),interaction_difference_in_differences:calc(x=>x[3]-x[2]-x[1]+x[0]),combined_better_than_both_count:values.filter(x=>key==="mse"?x[3]<Math.min(x[1],x[2]):x[3]>Math.max(x[1],x[2])).length};}
  factorial.push({fixture:f,control,hidden_per_call:8,cell_order:names,effects});
 }
 const complete=summary.length===fixtures.length*modes.length;assert(!complete||runs.length===120,"complete campaign");assert(runs.every(q=>q.phases.every(p=>Number.isFinite(p.test.mse))),"finite metrics");
 const paired=[];
 for(const f of fixtures)for(const [a,b] of [["nested_add_8","direct_add_8"],["nested_add_8","duplicate_add_8"],["tangent_add_8","duplicate_add_8"],["nested_tangent_add_8","nested_duplicate_add_8"],["nested_tangent_add_8","duplicate_tangent_add_8"],["nested_tangent_add_8","direct_tangent_add_8"],["nested_tangent_add_8","duplicate_duplicate_add_8"],["nested_tangent_add_8","full_add_13"]]){
 const x=runs.filter(q=>q.fixture===f&&q.mode===a),y=runs.filter(q=>q.fixture===f&&q.mode===b);if(!x.length||!y.length)continue;const values=seeds.map(seed=>[x.find(q=>q.seed===seed),y.find(q=>q.seed===seed)]);const delta=values.map(([a,b])=>a.phases[2].test.mse-b.phases[2].test.mse),paths=values.map(([a,b])=>a.phases[2].paths[2].accuracy-b.phases[2].paths[2].accuracy);paired.push({fixture:f,variant:a,control:b,mse_difference:stats(delta),mse_wins:delta.filter(v=>v<0).length,path8_difference:stats(paths),path8_wins:paths.filter(v=>v>0).length});}
 return{experiment:"RAAN-0008C",date:"2026-12-06",parent_commit:"b9c5fe30e04b0319e51cf88798907648bed17979",complete,fixture:{size,concepts:N,coordinates:D,relations:R,seeds,train_edges:140,validation_edges:28,test_edges:28,path_probes:112,max_path_depth:16,epochs_per_phase:epochs,phase_schedule:phases,precision:"Float64",seed_split_offset:48001,local:"independent +/-1 shifts",coupled:"x +/- (y+1), y +/- (x+1)",referenceIds,anchorIds,landmarkIds,scales,auxiliary_rms:Math.sqrt(.5)},geometry,modes,summary,factorial,paired,runs,checks:["parent fixture splits and bijective transitions","tangent orthogonality and reconstruction","nested cosine equals anchor Gram metric","balanced anchor equivalence to direct cosine","fast metric implementation and zero guard","nonconstant auxiliary channels","zero auxiliary initialization","all-parameter finite difference gradients","finite weights and metrics","900 optimizer steps/run","complete seed coverage"],limits:["Same synthetic fixtures, seeds and splits as 0008A/B, not independent confirmation. Known codebook, no learned embeddings or language inference.","Anchors and reference IDs fixed from 0007A; transductive normalization uses known codebook coordinates and relation IDs, not targets. Nested profile cosine with common normalized anchors equals cosine under G=A^T A, not higher-dimensional independent information; nonlinear learned profiles are outside this identity. Zero and near-zero guards defined in source.","All models additive, raw input retained. Two auxiliary slots each four values; duplicate slots preserve parameter budget 172 without adding independent coordinates. Single slots 140, raw8 108, raw13 173. Input and output weights initialized identically at H=8, auxiliary weights zero; different widths use width-scaled initialization.","Feature product estimates exclude sqrt/division, addition, memory, indexing, and other arithmetic; no equal FLOP, throughput, RSS or total storage claim. Optimized Gram form uses fixed metric and landmark metadata. Test only measures fixed feature transformation, not trained nested operator.","Five seeds, descriptive paired effects not significance; test not used for training. No cross-family interventions except nested/tangent pair. Final weights not optimizer checkpoints; standalone Node and target hardware execution unverified."]};
}
const args=process.argv.slice(2);const fs=args.length&&args[0]!=="all"?[args[0]]:null;const ms=args.length>1?args.slice(1):null;
console.log(JSON.stringify(campaign(fs,ms,null),null,2));
