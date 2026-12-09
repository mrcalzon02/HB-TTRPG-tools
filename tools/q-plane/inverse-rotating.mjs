// N06f rotating reciprocal referential jets.
import * as K from './kernel.mjs';
import * as M from './inverse-moving.mjs';
function createRotating(K,M){
 const {rat,add,sub,mul,neg,cmp,fmt,parseRational,arr,exact,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),str=v=>v.map(fmt),mv=(A,v)=>A.map(row=>dot(row,v)),tr=A=>A.map((_,i)=>A.map(row=>row[i]));
 function transform(scope,frame,source,model){
  if(!scope||!integer(scope.dimension,1,32))return bad("scope");const n=scope.dimension;
  if(!exact(frame,["center","velocity","acceleration","scaleVelocity","scaleAcceleration","orientation","angularVelocity","angularAcceleration"]))return bad("frame");
  const matrix=a=>{if(!arr(a)||a.length!==n)return null;const v=a.map(row=>arr(row)&&row.length===n?row.map(x=>parseRational(x,96)):null);return v.every(row=>row&&row.every(Boolean))?v:null};
  const Q=matrix(frame.orientation),B=matrix(frame.angularVelocity),Bd=matrix(frame.angularAcceleration);
  if(!Q||!B||!Bd)return bad("matrix");
  const QT=tr(Q);for(let i=0;i<n;i++)for(let j=0;j<n;j++){
   if(cmp(dot(QT[i],QT[j]),i===j?O:Z)!==0)return bad("orientation-not-orthogonal");
   if(!zero(add(B[i][j],B[j][i]))||!zero(add(Bd[i][j],Bd[j][i])))return bad("angular-not-skew");
  }
  const fixed={center:frame.center,velocity:frame.velocity,acceleration:frame.acceleration,scaleVelocity:frame.scaleVelocity,scaleAcceleration:frame.scaleAcceleration};
  const h=M.transform(scope,fixed,source,model);if(h.status!=="ok")return h;
  const read=v=>v.map(x=>parseRational(x)),rot=v=>mv(QT,read(v)),i=h.inverse;
  const y=rot(i.position),V=minus(rot(i.velocity),mv(B,y)),P=rot(i.momentum),Pd=minus(rot(i.momentumRate),mv(B,P));
  const coriolis=scale(mv(B,V),neg(T)),euler=scale(mv(Bd,y),neg(O)),centrifugal=scale(mv(B,mv(B,y)),neg(O)),W=plus(plus(plus(rot(i.acceleration),coriolis),euler),centrifugal);
  const modelPd=minus(rot(i.modelMomentumRate),mv(B,P)),modelW=plus(plus(plus(rot(i.modelAcceleration),coriolis),euler),centrifugal),drift=minus(rot(i.drift),mv(B,y)),physicalVelocity=rot(i.transportedPhysicalVelocity),res=minus(Pd,modelPd);
  const Y0=mv(Q,y),V0=mv(Q,plus(V,mv(B,y))),W0=mv(Q,minus(minus(minus(W,coriolis),euler),centrifugal));
  return R("ok",{scope:h.scope,frame:{...h.frame,orientation:Q.map(str),angularVelocity:B.map(str),angularAcceleration:Bd.map(str)},source:h.source,model:h.model,recoveredSource:h.recovered,inverse:{position:str(y),velocity:str(V),acceleration:str(W),momentum:str(P),momentumRate:str(Pd),modelMomentumRate:str(modelPd),modelAcceleration:str(modelW),momentumRateResidual:str(res),accelerationResidual:str(minus(W,modelW)),drift:str(drift),transportedPhysicalVelocity:str(physicalVelocity),rotationalTerms:{coriolis:str(coriolis),euler:str(euler),centrifugal:str(centrifugal),momentumRate:str(scale(mv(B,P),neg(O)))}},recoveredNonrotatingInverse:{position:str(Y0),velocity:str(V0),acceleration:str(W0),momentum:str(mv(Q,P))},energy:{sourceKinetic:h.energy.sourceKinetic,inverseMetricKinetic:h.energy.inverseMetricKinetic,hamiltonianKineticPlusDrift:fmt(add(parseRational(h.energy.sourceKinetic),dot(P,drift)))},power:{sourceResidual:h.power.sourceResidual,transportedResidual:fmt(dot(physicalVelocity,res)),coordinateResidual:fmt(dot(V,res))}});
 }
 return Object.freeze({transform});
}
export const {transform}=createRotating(K,M);
