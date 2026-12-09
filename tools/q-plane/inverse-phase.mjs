// N06 experimental inverse phase-space cotangent lift.
import * as K from './kernel.mjs';
function createPhase(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K;
 const Z=rat(0n),O=rat(1n),T=rat(2n),sq=x=>mul(x,x),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(a,s)=>a.map(x=>mul(x,s)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),strings=a=>a.map(fmt);
 function config(s){if(!exact(s,["id","frame","unit","dimension","scale"])||!label(s.id)||!label(s.frame)||!label(s.unit)||!integer(s.dimension,1,32))return null;const a=parseRational(s.scale,96);return a&&cmp(a,Z)>0?{A:sq(a),n:s.dimension,scope:{...s,scale:fmt(a)}}:null}
 function vec(a,c){if(!arr(a)||a.length!==c.n)return null;const v=a.map(x=>parseRational(x,96));return v.every(Boolean)?v:null}
 function lift(x,v,p,c){
  const r=dot(x,x),A=c.A,fac=div(A,r),reflect=b=>minus(scale(x,div(mul(T,dot(x,b)),r)),b);
  return {y:scale(x,neg(fac)),V:scale(reflect(v),fac),P:scale(reflect(p),div(O,fac)),fac};
 }
 function phase(scope,record){
  const c=config(scope);if(!c)return bad("scope");if(!exact(record,["position","velocity","momentum"]))return bad("record");
  const x=vec(record.position,c),v=vec(record.velocity,c),p=vec(record.momentum,c);if(!x||!v||!p)return bad("vector");
  if(cmp(dot(x,x),Z)===0)return bad("pole","undefined");
  const {y,V,P,fac}=lift(x,v,p,c),back=lift(y,V,P,c),f2=sq(fac),vol=Array.from({length:c.n},()=>fac).reduce(mul,O);
  return R("ok",{scope:c.scope,source:{position:strings(x),velocity:strings(v),momentum:strings(p)},inverse:{position:strings(y),velocity:strings(V),momentum:strings(P)},recovered:{position:strings(back.y),velocity:strings(back.V),momentum:strings(back.P)},tangentScale:fmt(fac),covectorScale:fmt(div(O,fac)),sourcePairing:fmt(dot(p,v)),inversePairing:fmt(dot(P,V)),sourceSpeedSquared:fmt(dot(v,v)),inverseCoordinateSpeedSquared:fmt(dot(V,V)),inversePullbackSpeedSquared:fmt(div(dot(V,V),f2)),sourceMomentumSquared:fmt(dot(p,p)),inverseCoordinateMomentumSquared:fmt(dot(P,P)),inverseDualMetricMomentumSquared:fmt(mul(dot(P,P),f2)),spatialJacobianAbs:fmt(vol),momentumJacobianAbs:fmt(div(O,vol)),phaseJacobian:fmt(mul(vol,div(O,vol)))});
 }
 function phaseVariation(scope,position,momentum,dx,dp){
  const c=config(scope);if(!c)return bad("scope");const x=vec(position,c),p=vec(momentum,c),h=vec(dx,c),k=vec(dp,c);
  if(!x||!p||!h||!k)return bad("vector");const r=dot(x,x);if(cmp(r,Z)===0)return bad("pole","undefined");
  const {y,V,P}=lift(x,h,p,c);
  const derivative=plus(plus(scale(h,mul(T,dot(x,p))),scale(x,mul(T,dot(h,p)))),minus(scale(x,mul(T,dot(x,k))),plus(scale(p,mul(T,dot(x,h))),scale(k,r))));
  return R("ok",{position:strings(y),momentum:strings(P),dx:strings(V),dp:strings(scale(derivative,div(O,c.A)))});
 }
 return Object.freeze({phase,phaseVariation});
}
export const {phase,phaseVariation}=createPhase(K);
