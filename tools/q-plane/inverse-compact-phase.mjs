// N07f compact cotangent transport and canonical phase variations.
import * as K from './kernel.mjs';
function createCompactPhase(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),F=rat(4n),zero=x=>cmp(x,Z)===0,parse=x=>parseRational(x,96),str=v=>v.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i]));
 function config(s){if(!exact(s,["id","frame","unit","dimension","scale"])||!label(s.id)||!label(s.frame)||!label(s.unit)||!integer(s.dimension,1,32))return null;const a=parse(s.scale);return a&&cmp(a,Z)>0?{a,A:mul(a,a),n:s.dimension,scope:{...s,scale:fmt(a)}}:null}
 function vec(x,n){if(!arr(x)||x.length!==n)return null;const v=x.map(parse);return v.every(Boolean)?v:null}
 function geometry(c,x){
  const r=dot(x,x),d=add(c.A,r),d2=mul(d,d),s=div(mul(T,c.a),d),s2=mul(s,s),U=[...scale(x,neg(s)),div(sub(c.A,r),d)];
  const D=h=>{const b=dot(x,h);return [...plus(scale(h,neg(s)),scale(x,div(mul(mul(F,c.a),b),d2))),neg(div(mul(mul(F,c.A),b),d2))]};
  const DT=P=>{const w=P.slice(0,-1),t=P.at(-1);return plus(scale(w,neg(s)),scale(x,div(sub(mul(mul(F,c.a),dot(x,w)),mul(mul(F,c.A),t)),d2)))};
  const lift=p=>{const b=dot(x,p);return [...plus(scale(p,neg(div(d,mul(T,c.a)))),scale(x,div(b,c.a))),neg(b)]};
  function variation(p,h,k){const b=dot(x,p),db=add(dot(h,p),dot(x,k));return {dU:D(h),dP:[...scale(plus(minus(plus(scale(h,b),scale(x,db)),scale(p,dot(x,h))),scale(k,neg(div(d,T)))),div(O,c.a)),neg(db)]}}
  return {r,d,s,s2,U,D,DT,lift,variation};
 }
 function phase(scope,state){
  const c=config(scope);if(!c)return bad("scope");if(!exact(state,["position","velocity","momentum","mass"]))return bad("record");
  const x=vec(state.position,c.n),v=vec(state.velocity,c.n),p=vec(state.momentum,c.n),m=parse(state.mass);if(!x||!v||!p||!m||cmp(m,Z)<=0)return bad("domain");
  const g=geometry(c,x),V=g.D(v),P=g.lift(p);
  return R("ok",{scope:c.scope,mass:fmt(m),source:{position:str(x),velocity:str(v),momentum:str(p)},compact:{position:str(g.U),velocity:str(V),momentum:str(P)},recovered:{position:str(scale(g.U.slice(0,-1),neg(div(c.a,add(O,g.U.at(-1)))))),velocity:str(scale(g.DT(V),div(O,g.s2))),momentum:str(g.DT(P))},ordinaryInverseStatus:zero(g.r)?"undefined-at-pole":"ok",tangentScale:fmt(g.s),sourcePairing:fmt(dot(p,v)),compactPairing:fmt(dot(P,V)),sourceKinetic:fmt(div(dot(p,p),mul(T,m))),compactPhysicalKinetic:fmt(div(mul(g.s2,dot(P,P)),mul(T,m))),mechanicalMomentumConsistent:p.every((x,i)=>cmp(x,mul(m,v[i]))===0)});
 }
 function recover(scope,state){
  const c=config(scope);if(!c)return bad("scope");if(!exact(state,["position","velocity","momentum"]))return bad("record");
  const U=vec(state.position,c.n+1),V=vec(state.velocity,c.n+1),P=vec(state.momentum,c.n+1);
  if(!U||!V||!P)return bad("vector");
  if(cmp(dot(U,U),O)!==0)return bad("not-unit-sphere");
  if(!zero(dot(U,V))||!zero(dot(U,P)))return bad("not-tangent");
  const d=add(O,U.at(-1));if(zero(d))return bad("source-infinity","undefined");
  const x=scale(U.slice(0,-1),neg(div(c.a,d))),g=geometry(c,x);
  return R("ok",{scope:c.scope,source:{position:str(x),velocity:str(scale(g.DT(V),div(O,g.s2))),momentum:str(g.DT(P))},ordinaryInverseStatus:zero(g.r)?"undefined-at-pole":"ok"});
 }
 function variation(scope,state,delta){
  const c=config(scope);if(!c)return bad("scope");if(!exact(state,["position","momentum"])||!exact(delta,["position","momentum"]))return bad("record");
  const x=vec(state.position,c.n),p=vec(state.momentum,c.n),h=vec(delta.position,c.n),k=vec(delta.momentum,c.n);if(!x||!p||!h||!k)return bad("vector");
  const g=geometry(c,x),P=g.lift(p),v=g.variation(p,h,k);
  return R("ok",{scope:c.scope,compact:{position:str(g.U),momentum:str(P)},variation:{position:str(v.dU),momentum:str(v.dP)}});
 }
 return Object.freeze({phase,recover,variation});
}
export const {phase,recover,variation}=createCompactPhase(K);
