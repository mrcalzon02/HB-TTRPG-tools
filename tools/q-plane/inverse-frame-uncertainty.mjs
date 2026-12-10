// N08d joint observer and source phase covariance.
import * as K from './kernel.mjs';
function createFrameUncertainty(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,parse=x=>parseRational(x,96),str=v=>v.map(fmt),out=A=>A.map(str),mat=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),tr=A=>mat(A[0].length,A.length,(i,j)=>A[j][i]),dot=(a,b)=>a.reduce((s,x,i)=>zero(x)||zero(b[i])?s:add(s,mul(x,b[i])),Z),mv=(A,v)=>A.map(row=>dot(row,v)),mm=(A,B)=>{const Bt=tr(B);return A.map(row=>Bt.map(col=>dot(row,col)))},plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),scale=(a,s)=>a.map(x=>mul(x,s)),push=(J,C)=>mm(mm(J,C),tr(J));
 function psd(C){const A=C.map(row=>row.slice());let rank=0;for(let i=0;i<A.length;i++){const p=A[i][i];if(cmp(p,Z)<0)return null;if(zero(p)){if(A[i].slice(i+1).some(x=>!zero(x)))return null;continue}rank++;for(let j=i+1;j<A.length;j++){if(zero(A[j][i]))continue;for(let k=j;k<A.length;k++){if(zero(A[i][k]))continue;const v=sub(A[j][k],div(mul(A[j][i],A[i][k]),p));A[j][k]=v;A[k][j]=v}}}return rank}
 function propagate(scope,frame,state,covariance){
  if(!exact(scope,["id","frame","unit","dimension","scale"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32))return bad("scope");
  const n=scope.dimension,a=parse(scope.scale);if(!a||cmp(a,Z)<=0)return bad("scale");
  if(!exact(frame,["center","orientation","rotationModes"])||!exact(state,["position","momentum"])||!arr(frame.rotationModes)||frame.rotationModes.length>8)return bad("record");
  const vec=(v,k=n)=>{if(!arr(v)||v.length!==k)return null;const x=v.map(parse);return x.every(Boolean)?x:null},matrix=(A,k)=>{if(!arr(A)||A.length!==k)return null;const x=A.map(row=>vec(row,k));return x.every(Boolean)?x:null};
  const X=vec(state.position),p=vec(state.momentum),C=vec(frame.center),Q=matrix(frame.orientation,n);if(!X||!p||!C||!Q)return bad("domain");
  const QT=tr(Q);for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(cmp(dot(QT[i],QT[j]),i===j?O:Z)!==0)return bad("orientation-not-orthogonal");
  const modes=[],ids=new Set();for(const mode of frame.rotationModes){if(!exact(mode,["id","generator"])||!label(mode.id)||ids.has(mode.id))return bad("rotation-mode-id");ids.add(mode.id);const B=matrix(mode.generator,n);if(!B||B.every(row=>row.every(zero)))return bad("rotation-mode-generator");for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(!zero(add(B[i][j],B[j][i])))return bad("rotation-mode-not-skew");modes.push({id:mode.id,B})}
  const k=3*n+1+modes.length,V=matrix(covariance,k);if(!V)return bad("covariance-shape-or-rational");
  for(let i=0;i<k;i++)for(let j=0;j<i;j++)if(cmp(V[i][j],V[j][i])!==0)return bad("covariance-not-symmetric");
  const rank=psd(V);if(rank===null)return bad("covariance-not-psd");
  const z=scale(mv(QT,minus(X,C)),div(O,a)),pz=scale(mv(QT,p),a),d=add(O,dot(z,z)),b=dot(z,pz),U=[...scale(z,neg(div(T,d))),div(sub(O,dot(z,z)),d)],Pi=[...plus(scale(pz,neg(div(d,T))),scale(z,b)),neg(b)];
  const rotZ=modes.map(({B})=>scale(mv(B,z),neg(O))),rotP=modes.map(({B})=>scale(mv(B,pz),neg(O)));
  const J=mat(2*n,k,(i,j)=>{
   const pos=i<n,r=i%n;
   if(j<n)return pos?div(QT[r][j],a):Z;
   if(j<2*n)return pos?Z:mul(a,QT[r][j-n]);
   if(j<3*n)return pos?neg(div(QT[r][j-2*n],a)):Z;
   if(j===3*n)return div(pos?neg(z[r]):pz[r],a);
   return (pos?rotZ:rotP)[j-3*n-1][r];
  });
  const F=tr(Array.from({length:2*n},(_,j)=>{
   const h=Array.from({length:n},(_,i)=>i===j?O:Z),l=Array.from({length:n},(_,i)=>i+n===j?O:Z),dh=mul(T,dot(z,h)),db=add(dot(h,pz),dot(z,l));
   const dU=[...plus(scale(h,neg(div(T,d))),scale(z,div(mul(T,dh),mul(d,d)))),neg(div(mul(T,dh),mul(d,d)))];
   const dP=[...plus(plus(scale(pz,neg(div(dh,T))),scale(l,neg(div(d,T)))),plus(scale(h,b),scale(z,db))),neg(db)];
   return [...dU,...dP];
  }));
  const bodyCov=push(J,V),bodyRank=psd(bodyCov);if(bodyRank===null)throw Error("body covariance not PSD");
  const combined=mm(F,J),compactCov=push(F,bodyCov),constraints=[[...U,...Array(n+1).fill(Z)],[...Pi,...U]],constraintCov=push(constraints,compactCov);
  if(constraintCov.some(row=>row.some(x=>!zero(x))))throw Error("tangent constraint");
  return R("ok",{scope:{...scope,scale:fmt(a)},frame:{center:str(C),orientation:out(Q),rotationModes:modes.map(({id,B})=>({id,generator:out(B)}))},input:{position:str(X),momentum:str(p),covariance:out(V),rank,order:[...Array.from({length:n},(_,i)=>"position["+i+"]"),...Array.from({length:n},(_,i)=>"momentum["+i+"]"),...Array.from({length:n},(_,i)=>"center["+i+"]"),"scale",...modes.map(m=>"rotation:"+m.id)]},normalizedBody:{position:str(z),momentum:str(pz),covariance:out(bodyCov),rank:bodyRank},compact:{position:str(U),momentum:str(Pi),covariance:out(compactCov),rank:bodyRank},jacobians:{normalizedBody:out(J),compactFromBody:out(F),compactFromInput:out(combined)},linearizedConstraintCovariance:out(constraintCov),ordinaryInverseStatus:z.every(zero)?"undefined-at-pole":"ok",method:"first-order-joint-observer-phase-covariance",limitations:{finiteDistributionExact:false,orientationTangentOnly:true,scalePositivityOfDistributionCertified:false,fullJointRecoveryPossible:false}});
 }
 return Object.freeze({propagate});
}
export const {propagate}=createFrameUncertainty(K);
