// N06b fixed-center autonomous Hamiltonian controls, exact rational arithmetic.
import * as K from './kernel.mjs';
function createHamiltonian(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),F=rat(4n),sq=x=>mul(x,x),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(a,s)=>a.map(x=>mul(x,s)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),str=a=>a.map(fmt);
 function evaluate(scope,model,state){
  if(!exact(scope,["id","frame","unit","dimension","scale"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32))return bad("scope");
  const a=parseRational(scope.scale,96);if(!a||cmp(a,Z)<=0)return bad("scale");
  const n=scope.dimension,vec=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(t=>parseRational(t,96));return v.every(Boolean)?v:null};
  if(!exact(model,["mass","stiffness","force"]))return bad("model");
  const m=parseRational(model.mass,96),k=parseRational(model.stiffness,96),f=vec(model.force);if(!m||cmp(m,Z)<=0||!k||!f)return bad("model");
  if(!exact(state,["position","momentum"]))return bad("state");
  const y=vec(state.position),P=vec(state.momentum);if(!y||!P)return bad("state");
  const r=dot(y,y);if(cmp(r,Z)===0)return bad("pole","undefined");
  const A=sq(a),A2=sq(A),r2=sq(r),s=div(A,r),reflect=b=>minus(scale(y,div(mul(T,dot(y,b)),r)),b);
  const x=scale(y,neg(s)),p=scale(reflect(P),div(O,s)),v=scale(p,div(O,m)),force=minus(f,scale(x,k));
  const u=sub(div(mul(k,dot(x,x)),T),dot(f,x)),kin=div(mul(r2,dot(P,P)),mul(mul(T,m),A2));
  const V=scale(P,div(r2,mul(m,A2)));
  const geometric=scale(y,neg(div(mul(mul(T,r),dot(P,P)),mul(m,A2)))),physical=scale(reflect(force),s),Pd=plus(geometric,physical);
  const dVgeo=scale(plus(scale(P,mul(mul(F,r),dot(y,V))),scale(geometric,r2)),div(O,mul(m,A2)));
  const dVphys=scale(physical,div(r2,mul(m,A2))),dV=plus(dVgeo,dVphys);
  const rate=sub(dot(V,Pd),dot(Pd,V)); // Hamiltonian cancellation; independently tested with source work.
  return R("ok",{scope:{...scope,scale:fmt(a)},model:{mass:fmt(m),stiffness:fmt(k),force:str(f)},source:{position:str(x),momentum:str(p),velocity:str(v),force:str(force),acceleration:str(scale(force,div(O,m)))},inverse:{position:str(y),momentum:str(P),velocity:str(V),momentumRate:str(Pd),momentumRateGeometric:str(geometric),momentumRatePhysical:str(physical),acceleration:str(dV),accelerationGeometric:str(dVgeo),accelerationPhysical:str(dVphys)},energy:{kinetic:fmt(kin),potential:fmt(u),total:fmt(add(kin,u)),autonomousHamiltonianRate:fmt(rate)}});
 }
 return Object.freeze({evaluate});
}
export const {evaluate}=createHamiltonian(K);
