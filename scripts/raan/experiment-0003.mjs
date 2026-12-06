// RAAN-0003: rotated shared cores, truncation, reversible coupling.
// Run: node scripts/raan/experiment-0003.mjs
function experiment(){
"use strict";
const N=64,K=8,B=N/K,P=K*K,seed=20261206;
const assert=(ok,m)=>{if(!ok)throw Error(m)};
let s=seed;const random=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};
const rnd=()=>2*random()-1;
const vec=n=>Array.from({length:n},rnd);
const zeros=n=>Array(n).fill(0);
const sq=x=>x.reduce((a,b)=>a+b*b,0);
const dist=(x,y)=>sq(x.map((z,i)=>z-y[i]));
const sign=Array.from({length:3},()=>Array.from({length:N},()=>random()<.5?-1:1));
// H is the normalized Walsh-Hadamard transform, symmetric and orthogonal.
function had(x){let y=x.slice();for(let h=1;h<y.length;h*=2)for(let i=0;i<y.length;i+=2*h)for(let j=i;j<i+h;j++){let a=y[j],b=y[j+h];y[j]=a+b;y[j+h]=a-b;}return y.map(z=>z/Math.sqrt(y.length));}
function rotate(x,t){return t===0?x.slice():had(x.map((z,i)=>z*sign[t][i]));}
function unrotate(x,t){return t===0?x.slice():had(x).map((z,i)=>z*sign[t][i]);}
const inputs=Array.from({length:64},()=>vec(N)),train=Array.from({length:48},()=>vec(N));
function mask(z,block){return z.map((x,i)=>Math.floor(i/K)===block?x:0);}
function reconstruct(x,t,blocks){const z=rotate(x,t),sum=zeros(N);for(const b of blocks){const q=mask(z,b);for(let i=0;i<N;i++)sum[i]+=q[i];}return unrotate(sum,t);}
const truncation=[1,2,4,8].map(m=>{let en=0,err=0,repeat=0;for(const x of inputs){en+=sq(x);err+=dist(x,reconstruct(x,1,Array.from({length:m},(_,i)=>i)));repeat+=dist(x,reconstruct(x,1,[0]));}return{passes:m,coordinates_per_pass:K,retained_energy_fraction:1-err/en,repeated_same_window_retained_fraction:1-repeat/en,relative_reconstruction_error:Math.sqrt(err/en),unique_subspace_rank:m*K};});
assert(truncation[3].relative_reconstruction_error<1e-12,"complete windows recover");
const blockApply=(x,w)=>Array.from({length:x.length},(_,i)=>{let a=Math.floor(i/K)*K,r=i%K,z=0;for(let j=0;j<K;j++)z+=w[r*K+j]*x[a+j];return z;});
// Effective wide map: average of conjugated repeated small matrices.
function wide(x,w,frames=3){let out=zeros(N);for(let t=0;t<frames;t++){const y=unrotate(blockApply(rotate(x,t),w),t);for(let i=0;i<N;i++)out[i]+=y[i]/frames;}return out;}
const teacher=Array.from({length:P},(_,i)=>(Math.floor(i/K)===i%K?1:0)+.25*rnd());
const arbitrary=Array.from({length:N},()=>vec(N).map(x=>x/Math.sqrt(N)));
const arbitraryMap=x=>arbitrary.map(row=>row.reduce((a,v,i)=>a+v*x[i],0));
const basis=Array.from({length:P},(_,i)=>Array.from({length:P},(_,j)=>Number(i===j)));
const gram=Array.from({length:P},()=>zeros(P)),rhs= [zeros(P),zeros(P)];
for(const x of train){const features=basis.map(w=>wide(x,w));const ys=[wide(x,teacher),arbitraryMap(x)];for(let i=0;i<P;i++){for(let j=0;j<=i;j++){let q=0;for(let k=0;k<N;k++)q+=features[i][k]*features[j][k];gram[i][j]+=q;}for(let t=0;t<2;t++){let q=0;for(let k=0;k<N;k++)q+=features[i][k]*ys[t][k];rhs[t][i]+=q;}}}
for(let i=0;i<P;i++){for(let j=0;j<i;j++)gram[j][i]=gram[i][j];gram[i][i]+=1e-9;}
function solve(a,b){let m=a.map((row,i)=>[...row,b[i]]),n=b.length;for(let i=0;i<n;i++){let p=i;for(let j=i+1;j<n;j++)if(Math.abs(m[j][i])>Math.abs(m[p][i]))p=j;[m[i],m[p]]=[m[p],m[i]];assert(Math.abs(m[i][i])>1e-12,"singular fit");const d=m[i][i];for(let k=i;k<=n;k++)m[i][k]/=d;for(let j=0;j<n;j++)if(j!==i){let f=m[j][i];for(let k=i;k<=n;k++)m[j][k]-=f*m[i][k];}}return m.map(r=>r[n]);}
const fit=rhs.map(y=>solve(gram,y).map(Math.fround));
function evaluate(w,target){let err=0,en=0;for(const x of inputs){const y=target(x);err+=dist(y,wide(x,w));en+=sq(y);}return Math.sqrt(err/en);}
const fits=[{target:"structured teacher in model family",heldout_relative_l2:evaluate(fit[0],x=>wide(x,teacher)),weights:fit[0]},{target:"independent arbitrary dense teacher",heldout_relative_l2:evaluate(fit[1],arbitraryMap),weights:fit[1]}];
function matrixRank(a){let m=a.map(r=>r.slice()),rank=0;for(let i=0;i<m[0].length&&rank<m.length;i++){let p=rank;for(let j=rank+1;j<m.length;j++)if(Math.abs(m[j][i])>Math.abs(m[p][i]))p=j;if(Math.abs(m[p][i])<1e-9)continue;[m[rank],m[p]]=[m[p],m[rank]];for(let j=rank+1;j<m.length;j++){let f=m[j][i]/m[rank][i];for(let k=i;k<m[0].length;k++)m[j][k]-=f*m[rank][k];}rank++;}return rank;}
const eye=Array.from({length:N},(_,i)=>Array.from({length:N},(_,j)=>Number(i===j)));
const effective=eye.map(x=>wide(x,fit[0]));
const effectiveMatrix={dimensions:N,shared_trainable_parameters:P,unstructured_dense_parameters:N*N,shared_fp32_weight_bytes:P*4,dense_fp32_weight_bytes:N*N*4,frames:3,rank:matrixRank(effective),nonzero_entries:effective.flat().filter(x=>Math.abs(x)>1e-9).length,total_entries:N*N,parameter_storage_ratio:N*N/P,rotation_sign_bits:2*N,rotation_cost_note:"fixed algorithm and signs; block weights reused for each frame and each block; more operations than a single block; no wall clock comparison"};
assert(effectiveMatrix.rank===N&&fits[0].heldout_relative_l2<1e-5,"structured fit/rank");
assert(fits[1].heldout_relative_l2>.5,"arbitrary teacher counterexample");
// Stage-two inverse: orthogonal rotation undone after processing; reversible
// additive coupling uses a retained full-width state and shared nonlinear core.
// F,G need not be invertible individually.
function nonlinear(x){return blockApply(x,fit[0]).map(v=>.1*Math.tanh(v));}
function coupling(x,t,back=false,fp32=false){
  const q=fp32?Math.fround:v=>v;
  const z=rotate(x,t%3).map(q);let a=z.slice(0,N/2),b=z.slice(N/2);
  if(!back){const f=nonlinear(b);a=a.map((v,i)=>q(v+f[i]));const g=nonlinear(a);b=b.map((v,i)=>q(v+g[i]));}
  else{const g=nonlinear(a);b=b.map((v,i)=>q(v-g[i]));const f=nonlinear(b);a=a.map((v,i)=>q(v-f[i]));}
  return unrotate([...a,...b],t%3).map(q);
}
const inverseResults=[1,4,16,64].map(h=>{let en=0,e64=0,e32=0;for(const x of inputs){let p=x.slice(),q=x.map(Math.fround);for(let t=0;t<h;t++){p=coupling(p,t);q=coupling(q,t,false,true);}for(let t=h-1;t>=0;t--){p=coupling(p,t,true);q=coupling(q,t,true,true);}en+=sq(x);e64+=dist(x,p);e32+=dist(x,q);}return{stages:h,float64_relative_l2:Math.sqrt(e64/en),float32_state_relative_l2:Math.sqrt(e32/en)};});
assert(inverseResults.every(r=>r.float64_relative_l2<1e-11&&r.float32_state_relative_l2<1e-4),"coupling roundtrip");
return {experiment:"RAAN-0003",date:"2026-12-06",seed,dimensions:N,core_width:K,train_pairs:train.length,test_pairs:inputs.length,truncation,effective_matrix:effectiveMatrix,fits,inverse_coupling:inverseResults,checks:["complete disjoint windows reconstruct","structured shared-core fit","effective matrix full rank","arbitrary dense target counterexample","reversible coupling FP64 and rounded-FP32 state"],limits:["Synthetic structured teacher shares the student model class by design; arbitrary teacher is a negative control. No semantic inference task.","Linear least-squares fit, not end-to-end nonlinear neural training. Reversible coupling is a roundtrip fixture, not a trained predictor.","FP32 weights, FP64 JavaScript arithmetic; rounded FP32 states are not native FP32 execution.","Only core weights counted in weight comparison; fixed rotations, sign metadata, state, optimizer/design matrices, code and workspace cost extra.","Full-width state or accumulated outputs retained; no invertibility claim for a lossy bottleneck. No target hardware performance, RSS, or equal-compute benchmark."]};
}
console.log(JSON.stringify(experiment(),null,2));
