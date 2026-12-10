// N08c exact finite nonlinear phase ensembles and approximation diagnostics.
import * as K from './kernel.mjs';
import * as P from './inverse-compact-phase.mjs';
import * as C from './inverse-phase-uncertainty.mjs';
function createEnsemble(K,P,C){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational,arr,exact,label,R,bad}=K,Z=rat(0n),O=rat(1n),zero=x=>cmp(x,Z)===0,q=x=>parseRational(x),parse=x=>parseRational(x,96),str=v=>v.map(fmt),sq=x=>mul(x,x),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),matrix=(n,m,f)=>Array.from({length:n},(_,i)=>Array.from({length:m},(_,j)=>f(i,j))),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),norm2=a=>dot(a,a),out=A=>A.map(str),sum=a=>a.reduce(add,Z);
 const keys=["positionMeanSquared","momentumMeanSquared","positionCovarianceFrobeniusSquared","momentumCovarianceFrobeniusSquared","crossCovarianceFrobeniusSquared"];
 function moments(values,w){
  const n=values[0].length,mean=Array.from({length:n},(_,i)=>sum(values.map((v,j)=>mul(w[j],v[i])))),delta=values.map(v=>minus(v,mean));
  return {mean,covariance:matrix(n,n,(i,j)=>sum(delta.map((v,k)=>mul(w[k],mul(v[i],v[j])))))};
 }
 function inspect(scope,input){
  if(!scope||!Number.isSafeInteger(scope.dimension)||scope.dimension<1||scope.dimension>32)return bad("scope");
  if(!exact(input,["samples","tolerance"])||!arr(input.samples)||input.samples.length<1||input.samples.length>64||!exact(input.tolerance,keys))return bad("record");
  const n=scope.dimension,b=n+1,tol={};for(const key of keys){const x=parse(input.tolerance[key]);if(!x||cmp(x,Z)<0)return bad("tolerance");tol[key]=x}
  const ids=new Set(),weights=[],source=[],compact=[],samples=[];
  for(const s of input.samples){
   if(!exact(s,["id","weight","position","momentum"])||!label(s.id)||ids.has(s.id))return bad("sample-id-or-record");
   ids.add(s.id);const w=parse(s.weight);if(!w||cmp(w,Z)<=0)return bad("weight");
   const r=P.phase(scope,{position:s.position,momentum:s.momentum,velocity:Array(n).fill("0"),mass:"1"});if(r.status!=="ok")return r;
   weights.push(w);source.push([...r.source.position,...r.source.momentum].map(q));compact.push([...r.compact.position,...r.compact.momentum].map(q));samples.push({id:s.id,weight:fmt(w),source:{position:r.source.position,momentum:r.source.momentum},compact:{position:r.compact.position,momentum:r.compact.momentum},ordinaryInverseStatus:r.ordinaryInverseStatus});
  }
  const total=sum(weights),w=weights.map(x=>div(x,total)),src=moments(source,w),dst=moments(compact,w),sourceMean=str(src.mean),sourceCov=out(src.covariance);
  const lin=C.propagate(scope,{position:sourceMean.slice(0,n),momentum:sourceMean.slice(n)},sourceCov);
  const poleWeight=sum(w.filter((_,i)=>samples[i].ordinaryInverseStatus==="undefined-at-pole"));
  const atomConstraints=compact.every(v=>cmp(norm2(v.slice(0,b)),O)===0&&zero(dot(v.slice(0,b),v.slice(b))));
  const trPos=sum(dst.covariance.slice(0,b).map((r,i)=>r[i])),crossTrace=sum(dst.covariance.slice(0,b).map((r,i)=>r[i+b]));
  const meanSphereBalance=add(norm2(dst.mean.slice(0,b)),trPos),meanTangentBalance=add(dot(dst.mean.slice(0,b),dst.mean.slice(b)),crossTrace);
  if(!atomConstraints||cmp(meanSphereBalance,O)!==0||!zero(meanTangentBalance))throw Error("ensemble constraint invariant");
  let comparison=null;
  if(lin.status==="ok"){
   const nominal=[...lin.compact.position,...lin.compact.momentum].map(q),bias=minus(dst.mean,nominal),lc=lin.compact.covariance.map(row=>row.map(q)),diff=matrix(2*b,2*b,(i,j)=>sub(dst.covariance[i][j],lc[i][j]));
   const block=(i,j)=>sum(diff.slice(i,i+b).flatMap(row=>row.slice(j,j+b).map(sq)));
   const errors={positionMeanSquared:norm2(bias.slice(0,b)),momentumMeanSquared:norm2(bias.slice(b)),positionCovarianceFrobeniusSquared:block(0,0),momentumCovarianceFrobeniusSquared:block(b,b),crossCovarianceFrobeniusSquared:block(0,b)};
   const checks=Object.fromEntries(keys.map(k=>[k,cmp(errors[k],tol[k])<=0]));
   comparison={nominalCompact:{position:lin.compact.position,momentum:lin.compact.momentum},linearizedCovariance:lin.compact.covariance,meanBias:str(bias),covarianceDifference:out(diff),errors:Object.fromEntries(keys.map(k=>[k,fmt(errors[k])])),withinTolerance:checks,allWithinTolerance:Object.values(checks).every(Boolean)};
  }
  return R("ok",{scope:{...scope,scale:fmt(parse(scope.scale))},method:"exact-finite-weighted-ensemble",weightTotal:fmt(total),samples:samples.map((s,i)=>({...s,normalizedWeight:fmt(w[i])})),source:{meanPosition:sourceMean.slice(0,n),meanMomentum:sourceMean.slice(n),covariance:sourceCov},compact:{meanPosition:str(dst.mean.slice(0,b)),meanMomentum:str(dst.mean.slice(b)),covariance:out(dst.covariance),meanPositionNormSquared:fmt(norm2(dst.mean.slice(0,b))),meanPositionMomentumDot:fmt(dot(dst.mean.slice(0,b),dst.mean.slice(b))),poleProbability:fmt(poleWeight)},constraintBalances:{sphere:fmt(meanSphereBalance),tangency:fmt(meanTangentBalance)},linearizedComparisonStatus:lin.status==="ok"?(comparison.allWithinTolerance?"within-declared-tolerance":"outside-declared-tolerance"):"linearized-adapter-domain",linearizedRejection:lin.status==="ok"?null:lin,comparison,tolerance:Object.fromEntries(keys.map(k=>[k,fmt(tol[k])])),limitations:{finiteEnsembleOnly:true,populationInferred:false,automaticMethodSwitch:false,frameUncertaintyIncluded:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createEnsemble(K,P,C);
