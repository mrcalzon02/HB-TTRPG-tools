// N06c fixed-duration cubic trajectory audit.
import * as K from './kernel.mjs';
import * as S from './inverse-spline.mjs';
import * as M from './dual-metrics.mjs';
import * as P from './inverse-phase.mjs';
import * as H from './inverse-hamiltonian.mjs';
function createAudit(K,S,M,P,H){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,sq=x=>mul(x,x),str=a=>a.map(fmt),vecSub=(a,b)=>a.map((x,i)=>sub(x,b[i])),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c));
 const parse=x=>parseRational(x,96),deriv=p=>p.slice(1).map((x,i)=>mul(x,rat(BigInt(i+1)))),evalP=(p,q)=>p.reduceRight((s,x)=>add(mul(s,q),x),Z);
 const polyAdd=(a,b)=>Array.from({length:Math.max(a.length,b.length)},(_,i)=>add(a[i]??Z,b[i]??Z));
 function polyMul(a,b){const c=Array.from({length:Math.max(0,a.length+b.length-1)},()=>Z);for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++)c[i+j]=add(c[i+j],mul(a[i],b[j]));return c}
 const trim=p=>{let n=p.length;while(n>1&&zero(p[n-1]))n--;return p.slice(0,n)};
 function prepare(scope,segment,model){
  if(!exact(scope,["id","frame","unit","dimension","scale"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32))return bad("scope");
  const a=parse(scope.scale),n=scope.dimension;if(!a||cmp(a,Z)<=0)return bad("scale");
  const vec=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(parse);return v.every(Boolean)?v:null};
  if(!exact(segment,["center","duration","coefficients"])||!arr(segment.coefficients)||segment.coefficients.length!==n)return bad("segment");
  const c=vec(segment.center),d=parse(segment.duration),p=segment.coefficients.map(v=>arr(v)&&v.length>=1&&v.length<=4?v.map(parse):null);
  if(!c||!d||cmp(d,Z)<=0||p.some(v=>!v||v.some(x=>!x)))return bad("segment-domain");
  if(!exact(model,["mass","stiffness","force"]))return bad("model");
  const mass=parse(model.mass),k=parse(model.stiffness),f=vec(model.force);if(!mass||cmp(mass,Z)<=0||!k||!f)return bad("model-domain");
  const rel=p.map((v,i)=>[sub(v[0],c[i]),...v.slice(1)]),v=rel.map(p=>scale(deriv(p),div(O,d))),w=v.map(p=>scale(deriv(p),div(O,d)));
  const residual=rel.map((p,i)=>trim(polyAdd(polyAdd(scale(w[i],mass),scale(p,k)),[neg(f[i])])));
  let energy=[Z],power=[Z];
  for(let i=0;i<n;i++){
   energy=polyAdd(energy,polyAdd(polyAdd(scale(polyMul(v[i],v[i]),div(mass,T)),scale(polyMul(rel[i],rel[i]),div(k,T))),scale(rel[i],neg(f[i]))));
   power=polyAdd(power,polyMul(v[i],residual[i]));
  }
  const record={id:scope.id,frame:scope.frame,center:str(c),scale:fmt(a),coefficients:p.map(str)},pole=S.classify(record);
  if(pole.status!=="ok")return bad("spline-classification");
  const normalizedScope={...scope,scale:fmt(a)},normalizedModel={mass:fmt(mass),stiffness:fmt(k),force:str(f)};
  return {scope:normalizedScope,model:normalizedModel,record,d,rel,v,w,residual,energy:trim(energy),power:trim(power),pole,mass,k,f};
 }
 function audit(scope,segment,model){
  const a=prepare(scope,segment,model);if(a.status)return a;
  return R("ok",{scope:a.scope,segment:{center:a.record.center,duration:fmt(a.d),coefficients:a.record.coefficients},model:a.model,poleClassification:a.pole.classification,poleRoots:a.pole.roots,forceResidualCoefficients:a.residual.map(str),forceAgreementEverywhere:a.residual.every(p=>p.every(zero)),energyCoefficients:str(a.energy),residualPowerCoefficients:str(a.power),energyConstant:a.energy.slice(1).every(zero),energyChange:fmt(sub(evalP(a.energy,O),evalP(a.energy,Z)))});
 }
 function sample(scope,segment,model,q){
  const a=prepare(scope,segment,model);if(a.status)return a;
  const t=parse(q);if(!t||cmp(t,Z)<0||cmp(t,O)>0)return bad("progression","undefined");
  const x=a.rel.map(p=>evalP(p,t)),v=a.v.map(p=>evalP(p,t)),w=a.w.map(p=>evalP(p,t)),p=scale(v,a.mass),res=a.residual.map(p=>evalP(p,t)),source={position:str(x),velocity:str(v),acceleration:str(w),momentum:str(p),forceResidual:str(res),energy:fmt(evalP(a.energy,t)),residualPower:fmt(evalP(a.power,t))};
  const common={scope:a.scope,segment:{center:a.record.center,duration:fmt(a.d),coefficients:a.record.coefficients},model:a.model,q:fmt(t),elapsedTime:fmt(mul(t,a.d)),source,poleClassification:a.pole.classification};
  if(zero(dot(x,x)))return R("ok",{...common,inverseStatus:"undefined-at-pole",inverse:null});
  // Existing public input limits can reject a large exact intermediate. Preserve source rather than truncate.
  const jet=M.curveJet(a.scope,str(x),str(v),str(w)),phase=P.phase(a.scope,{position:str(x),velocity:str(v),momentum:str(p)}),variation=P.phaseVariation(a.scope,str(x),str(p),str(v),str(scale(w,a.mass)));
  if([jet,phase,variation].some(r=>r.status!=="ok"))return R("ok",{...common,inverseStatus:"adapter-domain",inverse:null});
  const ham=H.evaluate(a.scope,a.model,{position:phase.inverse.position,momentum:phase.inverse.momentum});
  if(ham.status!=="ok")return R("ok",{...common,inverseStatus:"adapter-domain",inverse:null});
  const parseOut=v=>v.map(x=>parseRational(x)),diff=(u,v)=>str(vecSub(parseOut(u),parseOut(v)));
  return R("ok",{...common,inverseStatus:"ok",inverse:{position:phase.inverse.position,velocity:phase.inverse.velocity,momentum:phase.inverse.momentum,acceleration:jet.inverse.acceleration,momentumRate:variation.dp,modelAcceleration:ham.inverse.acceleration,modelMomentumRate:ham.inverse.momentumRate,accelerationResidual:diff(jet.inverse.acceleration,ham.inverse.acceleration),momentumRateResidual:diff(variation.dp,ham.inverse.momentumRate),modelEnergy:ham.energy.total}});
 }
 return Object.freeze({audit,sample});
}
export const {audit,sample}=createAudit(K,S,M,P,H);
