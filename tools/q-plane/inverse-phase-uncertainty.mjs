// N08 first-order joint phase covariance in compact coordinates.
import * as K from './kernel.mjs';
import * as P from './inverse-compact-phase.mjs';
function createUncertainty(K,P){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,R,bad}=K,Z=rat(0n),O=rat(1n),zero=x=>cmp(x,Z)===0,q=x=>parseRational(x),str=v=>v.map(fmt);
 const matrix=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),tr=A=>matrix(A[0].length,A.length,(i,j)=>A[j][i]),dot=(a,b)=>a.reduce((s,x,i)=>zero(x)||zero(b[i])?s:add(s,mul(x,b[i])),Z),mm=(A,B)=>{const Bt=tr(B);return A.map(row=>Bt.map(col=>dot(row,col)))},out=A=>A.map(str);
 function psd(A){const B=A.map(row=>row.slice());let rank=0;for(let i=0;i<B.length;i++){const pivot=B[i][i];if(cmp(pivot,Z)<0)return null;if(zero(pivot)){if(B[i].slice(i+1).some(x=>!zero(x)))return null;continue}rank++;for(let j=i+1;j<B.length;j++)for(let k=j;k<B.length;k++){const v=sub(B[j][k],div(mul(B[j][i],B[i][k]),pivot));B[j][k]=v;B[k][j]=v}}return rank}
 function propagate(scope,state,covariance){
  if(!exact(state,["position","momentum"]))return bad("state");
  if(!scope||!Number.isSafeInteger(scope.dimension)||scope.dimension<1||scope.dimension>32)return bad("scope");
  const n=scope.dimension,k=2*n,b=n+1,l=2*b,zeros=Array(n).fill("0"),phase=P.phase(scope,{...state,velocity:zeros,mass:"1"});if(phase.status!=="ok")return phase;
  if(!arr(covariance)||covariance.length!==k||covariance.some(row=>!arr(row)||row.length!==k))return bad("covariance-shape");
  const C=covariance.map(row=>row.map(x=>parseRational(x,96)));if(C.some(row=>row.some(x=>!x)))return bad("covariance-rational");
  for(let i=0;i<k;i++)for(let j=0;j<i;j++)if(cmp(C[i][j],C[j][i])!==0)return bad("covariance-not-symmetric");
  const rank=psd(C);if(rank===null)return bad("covariance-not-psd");
  const columns=[];
  for(let j=0;j<k;j++){
   const e=Array.from({length:k},(_,i)=>i===j?"1":"0"),v=P.variation(scope,state,{position:e.slice(0,n),momentum:e.slice(n)});if(v.status!=="ok")return v;
   columns.push([...v.variation.position,...v.variation.momentum].map(q));
  }
  const J=tr(columns),Ct=mm(mm(J,C),tr(J));
  // Symplectic left inverse: -Omega_n J^T Omega_(n+1).
  const L=matrix(k,l,(i,j)=>{const v=J[j<b?j+b:j-b][i<n?i+n:i-n];return (i<n)===(j<b)?v:neg(v)});
  const recovered=mm(mm(L,Ct),tr(L));
  const U=phase.compact.position.map(q),Pi=phase.compact.momentum.map(q),constraints=[[...U,...Array(b).fill(Z)],[...Pi,...U]];
  const constraintCov=mm(mm(constraints,Ct),tr(constraints)),identity=mm(L,J),isIdentity=identity.every((row,i)=>row.every((x,j)=>cmp(x,i===j?O:Z)===0));
  if(!isIdentity||constraintCov.some(row=>row.some(x=>!zero(x))))throw Error("compact phase tangent invariant");
  return R("ok",{scope:phase.scope,method:"first-order-local-covariance",source:{position:phase.source.position,momentum:phase.source.momentum,covariance:out(C),covarianceRank:rank},compact:{position:phase.compact.position,momentum:phase.compact.momentum,covariance:out(Ct),covarianceRank:rank,ambientDimension:l,intrinsicPhaseDimension:k},jacobian:out(J),tangentLeftInverse:out(L),recoveredLinearizedCovariance:out(recovered),linearizedConstraintCovariance:out(constraintCov),ordinaryInverseStatus:phase.ordinaryInverseStatus,limitations:{finiteDistributionExact:false,meanCorrectionIncluded:false,frameUncertaintyIncluded:false,quantumConstraintApplied:false}});
 }
 return Object.freeze({propagate});
}
export const {propagate}=createUncertainty(K,P);
