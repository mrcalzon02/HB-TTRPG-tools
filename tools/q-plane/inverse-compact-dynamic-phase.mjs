// N07h dynamic compact canonical momentum and rates.
import * as K from './kernel.mjs';
import * as D from './inverse-compact-dynamic.mjs';
function createDynamicPhase(K,D){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,R}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),read=v=>v.map(q),str=v=>v.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),mv=(A,v)=>A.map(row=>dot(row,v)),tr=A=>A.map((_,i)=>A.map(row=>row[i]));
 function transform(scope,frame,source,model){
  const g=D.transform(scope,frame,source,model);if(g.status!=="ok")return g;
  const a=q(g.scope.scale),av=q(g.frame.scaleVelocity),lambda=div(av,a),m=q(g.model.mass),Q=g.frame.orientation.map(read),QT=tr(Q),B=g.frame.angularVelocity.map(read),[x,xd]=g.bodyJet.map(read),v=read(g.source.velocity),w=read(g.source.acceleration),force=read(g.model.force);
  const z=scale(x,div(O,a)),zd=minus(scale(xd,div(O,a)),scale(z,lambda)),p=scale(v,m),pd=scale(w,m),pz=scale(mv(QT,p),a);
  const pzRate=f=>plus(minus(scale(mv(QT,f),a),mv(B,pz)),scale(pz,lambda));
  const k=pzRate(pd),km=pzRate(force),d=add(O,dot(z,z)),dd=mul(T,dot(z,zd)),b=dot(z,pz),s=div(T,mul(a,d)),s2=mul(s,s);
  function lift(p){const b=dot(z,p);return [...plus(scale(p,neg(div(d,T))),scale(z,b)),neg(b)]}
  function rate(k){const db=add(dot(zd,pz),dot(z,k));return [...plus(plus(scale(pz,neg(div(dd,T))),scale(k,neg(div(d,T)))),plus(scale(zd,b),scale(z,db))),neg(db)]}
  const P=lift(pz),Pdot=rate(k),modelRate=rate(km),res=minus(Pdot,modelRate),U=read(g.compact.position),V=read(g.compact.velocity),Vphys=read(g.compact.transportedPhysicalVelocity),drift=read(g.compact.drift);
  // Recover the source canonical momentum by differentiating the inverse cotangent formula.
  const backZ=scale(U.slice(0,-1),neg(div(O,add(O,U.at(-1))))),backZd=scale(plus(V.slice(0,-1),scale(backZ,V.at(-1))),neg(div(O,add(O,U.at(-1)))));
  const backD=add(O,dot(backZ,backZ)),backDd=mul(T,dot(backZ,backZd)),sum=plus(P.slice(0,-1),scale(backZ,P.at(-1))),sumd=plus(plus(Pdot.slice(0,-1),scale(backZd,P.at(-1))),scale(backZ,Pdot.at(-1)));
  const backPz=scale(sum,neg(div(T,backD))),backK=plus(scale(sumd,neg(div(T,backD))),scale(sum,div(mul(T,backDd),mul(backD,backD))));
  const backP=scale(mv(Q,backPz),div(O,a)),backPd=scale(mv(Q,plus(minus(backK,scale(backPz,lambda)),mv(B,backPz))),div(O,a));
  const K0=div(dot(p,p),mul(T,m)),K1=div(mul(s2,dot(P,P)),mul(T,m)),hd=dot(P,drift);
  return R("ok",{...g,source:{...g.source,momentum:str(p),momentumRate:str(pd)},normalizedBody:{position:str(z),velocity:str(zd),momentum:str(pz),momentumRate:str(k)},compact:{...g.compact,momentum:str(P),momentumRate:str(Pdot),modelMomentumRate:str(modelRate),momentumRateResidual:str(res)},recoveredSource:{...g.recoveredSource,momentum:str(backP),momentumRate:str(backPd)},energy:{sourceKinetic:fmt(K0),compactPhysicalKinetic:fmt(K1),hamiltonianDrift:fmt(hd),hamiltonianKineticPlusDrift:fmt(add(K0,hd))},power:{sourceResidual:fmt(dot(v,minus(pd,force))),transportedResidual:fmt(dot(Vphys,res)),coordinateResidual:fmt(dot(V,res))}});
 }
 return Object.freeze({transform});
}
export const {transform}=createDynamicPhase(K,D);
