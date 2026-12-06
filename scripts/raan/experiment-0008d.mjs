// RAAN-0008D: frame x reversible coupling; node scripts/raan/experiment-0008d.mjs > raan-0008d-rerun.json
function campaign(){
 const N=49,D=4,R=4,size=7,seeds=[103,211,307,419,523],phases=["A","B","A"],epochs=300,fixtures=["local","coupled"],frames=["identity","permutation","rotation"],architectures=["standard11","reversible4"];
 const assert=(v,m)=>{if(!v)throw Error(m)},rng=seed=>{let s=seed>>>0;return()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}},mean=a=>a.reduce((s,x)=>s+x,0)/a.length,stats=a=>({mean:mean(a),sd:Math.sqrt(mean(a.map(v=>(v-mean(a))**2))),min:Math.min(...a),max:Math.max(...a)});
 const mod=x=>((x%size)+size)%size;
 const V=Array.from({length:N},(_,i)=>{const x=2*Math.PI*(i%size)/size,y=2*Math.PI*Math.floor(i/size)/size;return[Math.cos(x),Math.sin(x),Math.cos(y),Math.sin(y)]});
 const edge=(n,r,t,f)=>{const rel=t==="A"?r:[2,3,0,1][r];let x=n%size,y=Math.floor(n/size);const u=f==="local"?1:y+1,v=f==="local"?1:x+1;if(rel===0)x+=u;else if(rel===1)x-=u;else if(rel===2)y+=v;else y-=v;return mod(y)*size+mod(x)};
 const eye=()=>Array.from({length:D},(_,i)=>Array.from({length:D},(_,j)=>Number(i===j)));
 const perms=[[0,2,1,3],[3,0,2,1],[1,3,0,2],[2,1,3,0]];
 const rotations=Array.from({length:R},(_,r)=>{const m=eye();for(const [a,b,t] of [[0,2,.31+.23*r],[1,3,-.47+.19*r],[0,3,.21-.13*r]]){const c=Math.cos(t),s=Math.sin(t),u=m[a].slice(),v=m[b].slice();for(let k=0;k<D;k++){m[a][k]=c*u[k]-s*v[k];m[b][k]=s*u[k]+c*v[k]}}return m});
 const frame=(x,r,f,back=false)=>{if(f==="identity")return Array.from(x);if(f==="permutation"){const o=Array(D);for(let i=0;i<D;i++)if(back)o[perms[r][i]]=x[i];else o[i]=x[perms[r][i]];return o}const m=rotations[r];return Array.from({length:D},(_,i)=>{let z=0;for(let j=0;j<D;j++)z+=(back?m[j][i]:m[i][j])*x[j];return z})};
 const dist=(a,b)=>{let s=0;for(let i=0;i<D;i++)s+=(a[i]-b[i])**2;return s};
 const decode=x=>{let best=0,d=Infinity;for(let i=0;i<N;i++){const z=dist(x,V[i]);if(z<d){d=z;best=i}}return best};
 const pack=x=>[x[0],x[2],x[1],x[3]];
 const oneHot=Array.from({length:R},(_,r)=>Array.from({length:R},(_,i)=>Number(i===r)));
 let frameErr=0;
 for(const f of frames)for(let r=0;r<R;r++)for(const v of V){const z=frame(v,r,f);frameErr=Math.max(frameErr,Math.sqrt(dist(v,frame(z,r,f,true))),Math.abs(dist(v,[0,0,0,0])-dist(z,[0,0,0,0])))}
 assert(frameErr<1e-12,"frame identity");
 for(const f of fixtures)for(const t of ["A","B"])for(let r=0;r<R;r++)assert(new Set(V.map((_,n)=>edge(n,r,t,f))).size===N,"bijective teachers");
 function dataFor(seed){
  const rnd=rng(seed+48001),train=[],val=[],test=[];
  for(let r=0;r<R;r++){const ids=Array.from({length:N},(_,i)=>i);for(let j=N-1;j>0;j--){const k=Math.floor(rnd()*(j+1));[ids[j],ids[k]]=[ids[k],ids[j]]}for(let j=0;j<N;j++)(j<7?test:j<14?val:train).push([ids[j],r])}
  assert(train.length===140&&val.length===28&&test.length===28&&new Set([...train,...val,...test].map(x=>x.join(":"))).size===N*R,"disjoint splits");
  const paths=Array.from({length:112},(_,i)=>{const [n,r]=test[i%test.length];return{n,rels:[r,...Array.from({length:15},()=>Math.floor(rnd()*R))]}});
  return{train,val,test,paths};
 }
 function model(fixture,seed,kind,frm){
  const f=dataFor(seed),rev=kind==="reversible4",H=rev?4:11,I=rev?6:8,O=rev?2:4,S=rev?4:1,stride=I+1+O,U=H*stride+O,P=S*U;
  const p=new Float64Array(P),g=new Float64Array(P),m=new Float64Array(P),v=new Float64Array(P),acts=new Float64Array(S*H),inp=new Float64Array(S*I),q=new Float64Array(4),d=new Float64Array(4),out=new Float64Array(O);
  const rnd=rng(seed+(rev?15001:81013));
  for(let s=0;s<S;s++)for(let j=0;j<H;j++){const b=s*U+j*stride;for(let i=0;i<I;i++)p[b+i]=(2*rnd()-1)*Math.sqrt(6/(I+H));for(let k=0;k<O;k++)p[b+I+1+k]=(rev?.1:1)*(2*rnd()-1)*Math.sqrt(6/(H+O))}
  let steps=0;
  function apply(x,r,inverse=false){
   for(let i=0;i<D;i++)q[i]=x[i];
   for(let k=0;k<S;k++){
    const s=inverse?S-1-k:k,base=s*U,change=rev?(s%2)*2:0,other=2-change,off=s*I,ao=s*H;
    if(rev){inp[off]=q[other];inp[off+1]=q[other+1];for(let i=0;i<R;i++)inp[off+2+i]=Number(i===r)}
    else{for(let i=0;i<D;i++)inp[i]=q[i];for(let i=0;i<R;i++)inp[D+i]=Number(i===r)}
    for(let l=0;l<O;l++)out[l]=p[base+H*stride+l];
    for(let j=0;j<H;j++){const b=base+j*stride;let z=p[b+I];for(let i=0;i<I;i++)z+=p[b+i]*inp[off+i];const a=Math.tanh(z);acts[ao+j]=a;for(let l=0;l<O;l++)out[l]+=p[b+I+1+l]*a}
    for(let l=0;l<O;l++)if(rev)q[change+l]+=(inverse?-1:1)*out[l];else q[l]=out[l];
   }
   return q;
  }
  function encode(x,r){const z=frame(x,r,frm);return rev?pack(z):z}
  function predict(x,r,inverse=false){const z=Array.from(apply(encode(x,r),r,inverse));return frame(rev?pack(z):z,r,frm,true)}
  function build(pairs,t){return pairs.map(([n,r])=>({x:encode(V[n],r),r,y:encode(V[edge(n,r,t,fixture)],r)}))}
  function loss(data){let e=0;for(const a of data){apply(a.x,a.r);e+=dist(q,a.y)}return e/(data.length*D)}
  function gradient(data){
   g.fill(0);const scale=2/(data.length*D);
   for(const a of data){apply(a.x,a.r);for(let i=0;i<D;i++)d[i]=(q[i]-a.y[i])*scale;
    for(let s=S-1;s>=0;s--){const base=s*U,change=rev?(s%2)*2:0,other=2-change,off=s*I,ao=s*H;let dx0=0,dx1=0;
     for(let l=0;l<O;l++)g[base+H*stride+l]+=d[change+l];
     for(let j=0;j<H;j++){const b=base+j*stride,act=acts[ao+j];let z=0;for(let l=0;l<O;l++){const e=d[change+l];g[b+I+1+l]+=e*act;z+=e*p[b+I+1+l]}z*=1-act*act;g[b+I]+=z;for(let i=0;i<I;i++)g[b+i]+=z*inp[off+i];if(rev){dx0+=z*p[b];dx1+=z*p[b+1]}}
     if(rev){d[other]+=dx0;d[other+1]+=dx1}
    }
   }
  }
  const train={A:build(f.train,"A"),B:build(f.train,"B")},small=train.A.slice(0,4);
  gradient(small);const analytic=Array.from(g);let ge=0;
  for(let i=0;i<P;i++){const z=p[i],eps=1e-5;p[i]=z+eps;const a=loss(small);p[i]=z-eps;const b=loss(small);p[i]=z;ge=Math.max(ge,Math.abs((a-b)/(2*eps)-analytic[i]))}
  assert(ge<1e-7,"gradient "+kind+" "+frm+" "+ge);
  function step(data){gradient(data);steps++;const c1=1-Math.pow(.9,steps),c2=1-Math.pow(.999,steps);for(let i=0;i<P;i++){m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];p[i]-=.015*(m[i]/c1)/(Math.sqrt(v[i]/c2)+1e-8)}}
  function evaluate(pairs,t){let fe=0,fc=0,re=0,rc=0,cycle=0;for(const [n,r] of pairs){const target=edge(n,r,t,fixture),y=predict(V[n],r);fe+=dist(y,V[target]);fc+=Number(decode(y)===target);if(rev){const x=predict(V[target],r,true),z=predict(y,r,true);re+=dist(x,V[n]);rc+=Number(decode(x)===n);cycle=Math.max(cycle,Math.sqrt(dist(z,V[n])))}}return{forward_mse:fe/(pairs.length*D),forward_accuracy:fc/pairs.length,reverse_mse:rev?re/(pairs.length*D):null,reverse_accuracy:rev?rc/pairs.length:null,max_roundtrip_l2:rev?cycle:null}}
  function roll(t){return[2,4,8,16].map(depth=>{let fe=0,fc=0,re=0,rc=0,cycle=0;for(const path of f.paths){let n=path.n,x=V[n];for(let j=0;j<depth;j++){const r=path.rels[j];n=edge(n,r,t,fixture);x=predict(x,r)}fe+=dist(x,V[n]);fc+=Number(decode(x)===n);if(rev){let y=V[n],z=x;for(let j=depth-1;j>=0;j--){y=predict(y,path.rels[j],true);z=predict(z,path.rels[j],true)}re+=dist(y,V[path.n]);rc+=Number(decode(y)===path.n);cycle=Math.max(cycle,Math.sqrt(dist(z,V[path.n])))}}return{depth,forward_mse:fe/(f.paths.length*D),forward_accuracy:fc/f.paths.length,reverse_mse:rev?re/(f.paths.length*D):null,reverse_accuracy:rev?rc/f.paths.length:null,max_roundtrip_l2:rev?cycle:null}})}
  const results=[];
  for(let phase=0;phase<3;phase++){const t=phases[phase];for(let ep=0;ep<epochs;ep++)step(train[t]);const test=evaluate(f.test,t),paths=roll(t);assert(Array.from(p).every(Number.isFinite)&&Number.isFinite(test.forward_mse)&&paths.every(x=>Number.isFinite(x.forward_mse)&&(!rev||Number.isFinite(x.reverse_mse))),"finite");if(rev)assert(test.max_roundtrip_l2<1e-9&&paths.every(x=>x.max_roundtrip_l2<1e-6),"roundtrip");results.push({task:t,phase:phase+1,train:evaluate(f.train,t),validation:evaluate(f.val,t),test,paths})}
  assert(steps===900&&P===(rev?152:147),"steps/parameters");
  return {fixture,seed,architecture:kind,frame:frm,parameters:P,weight_bytes_fp64:P*8,weight_products_per_hop:S*H*(I+O),frame_products_per_hop:frm==="rotation"?32:0,frame_metadata_values:frm==="rotation"?64:frm==="permutation"?16:0,hidden_activations_per_hop:S*H,optimizer_steps:steps,max_gradient_error:ge,phases:results,final_weights:Array.from(p)};
 }
 const runs=fixtures.flatMap(f=>seeds.flatMap(seed=>architectures.flatMap(a=>frames.map(r=>model(f,seed,a,r)))));
 assert(runs.length===60,"run count");
 const summary=[],paired=[],factorial=[];
 const metrics={mse:q=>q.phases[2].test.forward_mse,one:q=>q.phases[2].test.forward_accuracy,path8:q=>q.phases[2].paths[2].forward_accuracy,path16:q=>q.phases[2].paths[3].forward_accuracy,revOne:q=>q.phases[2].test.reverse_accuracy,rev8:q=>q.phases[2].paths[2].reverse_accuracy,rev16:q=>q.phases[2].paths[3].reverse_accuracy};
 const select=(f,a,r)=>seeds.map(seed=>runs.find(q=>q.fixture===f&&q.seed===seed&&q.architecture===a&&q.frame===r));
 for(const f of fixtures)for(const a of architectures)for(const r of frames){const x=select(f,a,r),z=x[0],vals={};for(const [k,fn] of Object.entries(metrics)){if(fn(z)!==null)vals[k]=stats(x.map(fn))}summary.push({fixture:f,architecture:a,frame:r,parameters:z.parameters,weight_products_per_hop:z.weight_products_per_hop,frame_products_per_hop:z.frame_products_per_hop,...vals,max_roundtrip_l2:a==="reversible4"?Math.max(...x.flatMap(q=>q.phases.flatMap(p=>p.paths.map(y=>y.max_roundtrip_l2)))):null})}
 for(const f of fixtures)for(const a of architectures)for(const r of frames.slice(1)){const x=select(f,a,r),y=select(f,a,"identity"),out={};for(const [k,fn] of Object.entries(metrics)){if(fn(x[0])===null)continue;const d=x.map((q,i)=>fn(q)-fn(y[i]));out[k]={...stats(d),wins:d.filter(z=>k==="mse"?z<0:z>0).length}}paired.push({fixture:f,architecture:a,frame:r,control:"identity",effects:out})}
 for(const f of fixtures)for(const r of frames.slice(1)){const a=select(f,"standard11","identity"),b=select(f,"standard11",r),c=select(f,"reversible4","identity"),d=select(f,"reversible4",r),effects={};for(const k of ["mse","one","path8","path16"]){const fn=metrics[k],ds=seeds.map((_,i)=>fn(d[i])-fn(c[i])-fn(b[i])+fn(a[i]));effects[k]={interaction:stats(ds),combined_better_than_both:seeds.filter((_,i)=>k==="mse"?fn(d[i])<Math.min(fn(b[i]),fn(c[i])):fn(d[i])>Math.max(fn(b[i]),fn(c[i]))).length}}factorial.push({fixture:f,frame:r,effects})}
 return{experiment:"RAAN-0008D",date:"2026-12-06",parent_experiment_commit:"61f5783b2934ab9e0f28e367c1f5887b15de191e",fixture:{size,concepts:N,coordinates:D,relations:R,seeds,train_edges:140,val_edges:28,test_edges:28,path_probes:112,epochs_per_phase:epochs,phases,split_seed_offset:48001,local:"independent +/-1 shifts",coupled:"x +/- (y+1), y +/- (x+1)",frames,perms,rotations,precision:"Float64"},summary,paired,factorial,checks:{frame_roundtrip_or_norm_error:frameErr,maximum_gradient_error:Math.max(...runs.map(q=>q.max_gradient_error)),run_count:runs.length,optimizer_steps:runs.reduce((s,q)=>s+q.optimizer_steps,0),disjoint_splits:true,bijective_teachers:true,finite_results:true,parameter_formulas:true,roundtrip_bounds:true},limits:["Same fixture splits and seeds as 0008C; not independent confirmation. No exact parent model replay: standard11 and reversible4 newly trained on the 7x7 fixture. Fixed known coordinate codebook, no learned semantic embeddings.","Matched frames within each architecture; standard11=147 weights/132 products versus reversible4=152 weights/128 products, not exact parameter, activation or FLOP match. Rotation adds 32 dense frame products and 64 matrix values per configuration. Permutations require indexing. Different initialization across architecture families.","Reversible four-stage coupling alternates additive shears on packed coordinates [0,2,1,3]. Train on forward targets only; reverse from true destinations separate from numerical inversion of model-generated states. No learned inverse head, snapping, replay or other interventions.","No measured wall time, process RSS, equal hardware compute, language tasks, standalone Node or owner machine verification. Explicit backprop tape retained; no reversible memory optimization. Five seeds descriptive, no significance claim. Final weights not optimizer checkpoints."],runs};
}
console.log(JSON.stringify(campaign(),null,2));
