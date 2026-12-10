// N09d correlated local gravitational uncertainty, exact rational covariance.
import * as K from './kernel.mjs';
import * as D from './direction-uncertainty.mjs';
function createGravityUncertainty(K,D){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),Three=rat(3n),zero=x=>cmp(x,Z)===0,q=x=>parseRational(x),parse=x=>parseRational(x,96),str=v=>v.map(fmt),out=A=>A.map(str),mat=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),tr=A=>mat(A[0].length,A.length,(i,j)=>A[j][i]),dot=(a,b)=>a.reduce((s,x,i)=>zero(x)||zero(b[i])?s:add(s,mul(x,b[i])),Z),mm=(A,B)=>{const Bt=tr(B);return A.map(row=>Bt.map(col=>dot(row,col)))},scale=(v,c)=>v.map(x=>mul(x,c)),minus=(a,b)=>a.map((x,i)=>sub(x,b[i]));
 function psd(C){const A=C.map(row=>row.slice());let rank=0;for(let i=0;i<A.length;i++){const p=A[i][i];if(cmp(p,Z)<0)return null;if(zero(p)){if(A[i].slice(i+1).some(x=>!zero(x)))return null;continue}rank++;for(let j=i+1;j<A.length;j++){if(zero(A[j][i]))continue;for(let k=j;k<A.length;k++){if(zero(A[i][k]))continue;const v=sub(A[j][k],div(mul(A[j][i],A[i][k]),p));A[j][k]=v;A[k][j]=v}}}return rank}
 function inspect(scope,input){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["position","gravityCenter","mu","mass","covariance","direction"]))return bad("record");
  const n=scope.dimension,k=2*n+1,vec=(v,l=n)=>{if(!arr(v)||v.length!==l)return null;const p=v.map(parse);return p.every(Boolean)?p:null},X=vec(input.position),G=vec(input.gravityCenter),mu=parse(input.mu),m=parse(input.mass);
  if(!X||!G||!mu||!m||cmp(mu,Z)<=0||cmp(m,Z)<=0)return bad("domain");
  if(input.direction!==null&&(!exact(input.direction,["reference","radiusSquared","bits"])||!integer(input.direction.bits,8,96)))return bad("direction-record");
  const r=minus(X,G),s=dot(r,r);if(zero(s))return bad("physical-gravity-collision","undefined");
  const C=arr(input.covariance)&&input.covariance.length===k?input.covariance.map(v=>vec(v,k)):null;if(!C||C.some(v=>!v))return bad("covariance-shape-or-rational");
  for(let i=0;i<k;i++)for(let j=0;j<i;j++)if(cmp(C[i][j],C[j][i])!==0)return bad("covariance-not-symmetric");
  const rank=psd(C);if(rank===null)return bad("covariance-not-psd");
  // alpha=1/sqrt(s) is evaluated at nominal state, not differentiated as a constant.
  // Jacobian of actual acceleration and specific potential is alpha times J.
  const g=scale(r,neg(div(mu,s))),B=mat(n,n,(i,j)=>mul(mu,sub(div(mul(Three,mul(r[i],r[j])),mul(s,s)),i===j?div(O,s):Z)));
  const J=mat(n+1,k,(i,j)=>{
   if(i===n){if(j===2*n)return neg(O);return j<n?div(mul(mu,r[j]),s):neg(div(mul(mu,r[j-n]),s));}
   if(j===2*n)return neg(div(r[i],s));
   return j<n?B[i][j]:neg(B[i][j-n]);
  });
  const JC=mm(J,C),scaledCov=mm(JC,tr(J)),physicalCov=scaledCov.map(v=>scale(v,div(O,s))),outputRank=psd(physicalCov);
  if(outputRank===null)throw Error("output covariance invariant");
  const aCov=physicalCov.slice(0,n).map(v=>v.slice(0,n)),aScaled=scaledCov.slice(0,n).map(v=>v.slice(0,n)),aRank=psd(aCov);
  let direction=null;
  if(input.direction!==null){
   const d=input.direction;
   // Validate the caller's reference and radius independently of any derived adapter-length rejection.
   if(!exact(d.reference,["id","frame","vector"])||!label(d.reference.id)||d.reference.frame!==scope.frame||!vec(d.reference.vector)||vec(d.reference.vector).every(zero))return bad("direction-reference");
   const radius=parse(d.radiusSquared);if(!radius||cmp(radius,Z)<0)return bad("direction-radius");
   const mean=str(g),covariance=out(aScaled);
   if([...mean,...covariance.flat()].some(x=>x.length>96))direction={status:"adapter-domain",result:null};
   else {const result=D.inspect(scope,{mean,covariance,radiusSquared:fmt(radius)},d.reference,d.bits);if(result.status!=="ok")return result;direction={status:"ok",result,semantics:"linearized-acceleration-region-scaled-by-positive-nominal-radius",nonlinearForceBound:false,populationConfidenceEstablished:false};}
  }
  const trace=B.reduce((a,row,i)=>add(a,row[i]),Z);
  return R("ok",{scope,method:"first-order-gravity-shared-radical-covariance",source:{position:str(X),gravityCenter:str(G),mu:fmt(mu),mass:fmt(m),covariance:out(C),rank,order:[...Array.from({length:n},(_,i)=>"position["+i+"]"),...Array.from({length:n},(_,i)=>"gravityCenter["+i+"]"),"mu"]},nominal:{relativePosition:str(r),radiusSquared:fmt(s),inverseRadiusRadicand:fmt(div(O,s)),accelerationCoefficient:str(g),forceCoefficient:str(scale(g,m)),specificPotentialCoefficient:fmt(neg(mu))},jacobian:{sharedFactor:"positive-square-root-of-inverseRadiusRadicand",relativeAccelerationCoefficient:out(B),jointOutputCoefficient:out(J),relativeAccelerationTraceCoefficient:fmt(trace)},linearized:{outputOrder:[...Array.from({length:n},(_,i)=>"acceleration["+i+"]"),"specificPotential"],jointCovariance:out(physicalCov),rank:outputRank,accelerationCovariance:out(aCov),accelerationRank:aRank,forceCovariance:out(aCov.map(v=>scale(v,mul(m,m)))),specificPotentialVariance:fmt(physicalCov[n][n]),accelerationPotentialCovariance:str(physicalCov.slice(0,n).map(row=>row[n])),outputInputCrossCovarianceCoefficient:out(JC)},direction,limitations:{finiteDistributionExact:false,nonlinearForceBound:false,gravitationalStrengthPositivityCertified:false,collisionClearanceCertified:false,frameUncertaintyIncluded:false,physicalValidation:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createGravityUncertainty(K,D);
