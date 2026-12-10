// N09o exact local and finite ensemble transport across fixed chart transitions.
import * as K from './kernel.mjs';
function createChartTransport(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,q=x=>parseRational(x,96),str=v=>v.map(fmt),out=A=>A.map(str),sum=a=>a.reduce(add,Z),dot=(a,b)=>a.reduce((s,x,i)=>zero(x)||zero(b[i])?s:add(s,mul(x,b[i])),Z),scale=(a,c)=>a.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),matrix=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),tr=A=>matrix(A[0].length,A.length,(i,j)=>A[j][i]),mm=(A,B)=>{const Bt=tr(B);return A.map(row=>Bt.map(col=>dot(row,col)))},congruence=(J,C)=>mm(mm(J,C),tr(J)),same=(a,b)=>a.length===b.length&&a.every((x,i)=>cmp(x,b[i])===0),sameM=(A,B)=>A.length===B.length&&A.every((r,i)=>same(r,B[i]));
 function vec(x,n){if(!arr(x)||x.length!==n)return null;const v=x.map(q);return v.every(Boolean)?v:null}
 function config(scope,input,keys){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32))return {error:bad("scope")};
  if(!exact(input,keys))return {error:bad("record")};
  const n=scope.dimension;
  function chart(c){if(!exact(c,["id","frame","center","scale"])||!label(c.id)||c.frame!==scope.frame)return null;const a=q(c.scale),C=vec(c.center,n);return a&&cmp(a,Z)>0&&C?{id:c.id,frame:c.frame,a,C}:null}
  const from=chart(input.from),to=chart(input.to);
  if(!from||!to)return {error:bad("chart-domain")};
  if(from.id===to.id&&(!same(from.C,to.C)||cmp(from.a,to.a)!==0))return {error:bad("chart-id-conflict")};
  return {n,b:n+1,k:2*n,l:2*(n+1),from,to};
 }
 const chartOut=c=>({id:c.id,frame:c.frame,center:str(c.C),scale:fmt(c.a)});
 function readState(s,b){
  if(!exact(s,["position","momentum"]))return {error:bad("state-record")};
  const U=vec(s.position,b),P=vec(s.momentum,b);if(!U||!P)return {error:bad("state-vector")};
  if(cmp(dot(U,U),O)!==0)return {error:bad("not-unit-sphere")};if(!zero(dot(U,P)))return {error:bad("not-tangent")};
  if(zero(add(O,U.at(-1))))return {error:bad("source-infinity","undefined")};return {U,P};
 }
 function recover(c,U,P){
  const z=scale(U.slice(0,-1),neg(div(O,add(O,U.at(-1))))),d=add(O,dot(z,z));
  return {X:plus(c.C,scale(z,c.a)),p:scale(plus(P.slice(0,-1),scale(z,P.at(-1))),neg(div(T,mul(c.a,d))))};
 }
 function embed(c,X,p){
  const x=minus(X,c.C),a=c.a,A=mul(a,a),r=dot(x,x),d=add(A,r),s=div(mul(T,a),d),b=dot(x,p);
  const U=[...scale(x,neg(s)),div(sub(A,r),d)],P=[...plus(scale(p,neg(div(d,mul(T,a)))),scale(x,div(b,a))),neg(b)];
  function variation(h,k){const F=rat(4n),d2=mul(d,d),xh=dot(x,h),db=add(dot(h,p),dot(x,k));
   const du=[...plus(scale(h,neg(s)),scale(x,div(mul(mul(F,a),xh),d2))),neg(div(mul(mul(F,A),xh),d2))];
   const dp=[...scale(plus(minus(plus(scale(h,b),scale(x,db)),scale(p,xh)),scale(k,neg(div(d,T)))),div(O,a)),neg(db)];return [...du,...dp]}
  return {U,P,variation};
 }
 function differential(c,X,p){const e=embed(c,X,p),n=X.length,b=n+1,k=2*n,l=2*b;
  const J=tr(Array.from({length:k},(_,j)=>{const v=Array.from({length:k},(_,i)=>i===j?O:Z);return e.variation(v.slice(0,n),v.slice(n))}));
  const L=matrix(k,l,(i,j)=>{const v=J[j<b?j+b:j-b][i<n?i+n:i-n];return (i<n)===(j<b)?v:neg(v)});
  return {...e,J,L};
 }
 function psd(C){const A=C.map(r=>r.slice());let rank=0;for(let i=0;i<A.length;i++){const p=A[i][i];if(cmp(p,Z)<0)return null;if(zero(p)){if(A[i].slice(i+1).some(x=>!zero(x)))return null;continue}rank++;for(let j=i+1;j<A.length;j++)for(let k=j;k<A.length;k++){const x=sub(A[j][k],div(mul(A[j][i],A[i][k]),p));A[j][k]=x;A[k][j]=x}}return rank}
 const stateOut=(U,P)=>({position:str(U),momentum:str(P)});
 function local(scope,input){
  const c=config(scope,input,["from","to","state","covariance"]);if(c.error)return c.error;const {n,b,k,l,from,to}=c,s=readState(input.state,b);if(s.error)return s.error;
  if(!arr(input.covariance)||input.covariance.length!==l)return bad("covariance-shape");const C=input.covariance.map(r=>vec(r,l));if(C.some(r=>!r))return bad("covariance-rational");
  if(!sameM(C,tr(C)))return bad("covariance-not-symmetric");const rank=psd(C);if(rank===null)return bad("covariance-not-psd");
  const {X,p}=recover(from,s.U,s.P),f=differential(from,X,p),t=differential(to,X,p),physical=congruence(f.L,C);
  if(!sameM(congruence(f.J,physical),C))return bad("covariance-not-tangent");
  const J=mm(t.J,f.L),L=mm(f.J,t.L),D=congruence(J,C),back=congruence(L,D),recovered=congruence(t.L,D),id=matrix(k,k,(i,j)=>i===j?O:Z);
  if(!sameM(mm(f.L,f.J),id)||!sameM(mm(t.L,t.J),id)||!sameM(back,C)||!sameM(recovered,physical)||!sameM(D,congruence(t.J,physical)))throw Error("chart covariance transport invariant");
  return R("ok",{scope,method:"exact-rational-local-chart-differential",from:chartOut(from),to:chartOut(to),source:{...stateOut(s.U,s.P),covariance:out(C),rank},target:{...stateOut(t.U,t.P),covariance:out(D),rank},physical:{position:str(X),momentum:str(p),covariance:out(physical),rank},transitionJacobian:out(J),reverseTangentMap:out(L),roundtripCovariance:out(back),limitations:{firstOrderOnly:true,finiteDistributionExact:false,frameUncertaintyIncluded:false,timeEvolutionIncluded:false,hardRegionCertified:false}});
 }
 function moments(values,w){const mean=values[0].map((_,i)=>sum(values.map((v,j)=>mul(v[i],w[j])))),d=values.map(v=>minus(v,mean));return {mean,cov:matrix(mean.length,mean.length,(i,j)=>sum(d.map((v,k)=>mul(w[k],mul(v[i],v[j])))))}}
 function momentOut(m,b){return {meanPosition:str(m.mean.slice(0,b)),meanMomentum:str(m.mean.slice(b)),covariance:out(m.cov)}}
 function ensemble(scope,input){
  const c=config(scope,input,["from","to","samples"]);if(c.error)return c.error;const {n,b,from,to}=c;
  if(!arr(input.samples)||input.samples.length<1||input.samples.length>64)return bad("samples");
  const ids=new Set(),weights=[],atoms=[],f=[],t=[],physical=[];
  for(const a of input.samples){if(!exact(a,["id","weight","position","momentum"])||!label(a.id)||ids.has(a.id))return bad("sample-record");ids.add(a.id);
   const w=q(a.weight);if(!w||cmp(w,Z)<=0)return bad("sample-weight");const s=readState({position:a.position,momentum:a.momentum},b);if(s.error)return s.error;
   const {X,p}=recover(from,s.U,s.P),d=embed(to,X,p),back=recover(to,d.U,d.P);
   if(!same(X,back.X)||!same(p,back.p))throw Error("atom roundtrip invariant");
   weights.push(w);f.push([...s.U,...s.P]);t.push([...d.U,...d.P]);physical.push([...X,...p]);atoms.push({id:a.id,weight:fmt(w),source:stateOut(s.U,s.P),target:stateOut(d.U,d.P),physical:stateOut(X,p)});
  }
  const total=sum(weights),w=weights.map(x=>div(x,total)),fm=moments(f,w),tm=moments(t,w),pm=moments(physical,w);
  function balance(m){const U=m.mean.slice(0,b),P=m.mean.slice(b),sphere=add(dot(U,U),sum(m.cov.slice(0,b).map((r,i)=>r[i]))),tangent=add(dot(U,P),sum(m.cov.slice(0,b).map((r,i)=>r[i+b])));if(cmp(sphere,O)!==0||!zero(tangent))throw Error("ensemble moment constraint invariant");return {sphere:fmt(sphere),tangency:fmt(tangent)}}
  return R("ok",{scope,method:"exact-finite-atom-chart-transport",from:chartOut(from),to:chartOut(to),weightTotal:fmt(total),samples:atoms.map((a,i)=>({...a,normalizedWeight:fmt(w[i])})),source:momentOut(fm,b),target:momentOut(tm,b),physical:momentOut(pm,n),constraintBalances:{source:balance(fm),target:balance(tm)},limitations:{finiteEnsembleOnly:true,populationInferred:false,frameUncertaintyIncluded:false,timeEvolutionIncluded:false,hardRegionCertified:false}});
 }
 return Object.freeze({local,ensemble});
}
export const {local,ensemble}=createChartTransport(K);
