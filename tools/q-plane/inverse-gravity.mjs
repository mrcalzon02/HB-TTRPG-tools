// N09 exact rational Newtonian central gravity diagnostics and compact transport.
import * as K from './kernel.mjs';
import * as D from './inverse-compact-dynamic-phase.mjs';
function createGravity(K,D){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,parse=x=>parseRational(x,96),q=x=>parseRational(x),str=v=>v.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),sq=x=>mul(x,x),wedge=(a,b)=>a.map((x,i)=>a.map((y,j)=>sub(mul(x,b[j]),mul(y,b[i]))));
 function isqrt(n){if(n<2n)return n;let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));while(true){const y=(x+n/x)>>1n;if(y>=x)return x;x=y}}
 function root(x){const n=isqrt(x[0]),d=isqrt(x[1]);return n*n===x[0]&&d*d===x[1]?rat(n,d):null}
 function inspect(scope,frame,source,gravity){
  if(!exact(scope,["id","frame","unit","dimension","scale"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(gravity,["id","frame","center","mu","mass"])||!label(gravity.id)||gravity.frame!==scope.frame||!exact(source,["position","velocity","acceleration"]))return bad("gravity-or-source");
  const n=scope.dimension,vec=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(parse);return v.every(Boolean)?v:null},G=vec(gravity.center),X=vec(source.position),v=vec(source.velocity),w=vec(source.acceleration),mu=parse(gravity.mu),m=parse(gravity.mass);
  if(!G||!X||!v||!w||!mu||!m||cmp(mu,Z)<=0||cmp(m,Z)<=0)return bad("gravity-domain");
  const r=minus(X,G),r2=dot(r,r);
  if(zero(r2))return bad("physical-gravity-collision","undefined");
  const radius=root(r2);if(!radius)return R("unsupported",{code:"irrational-gravity-radius",radiusSquared:fmt(r2)});
  const g=scale(r,neg(div(mu,mul(r2,radius)))),force=scale(g,m);
  const forceStrings=str(force);
  if(forceStrings.some(x=>x.length>96))return R("unsupported",{code:"gravity-force-adapter-domain",radiusSquared:fmt(r2),force:forceStrings});
  const h=D.transform(scope,frame,source,{mass:fmt(m),force:forceStrings});if(h.status!=="ok")return h;
  const p=scale(v,m),res=minus(scale(w,m),force),kinetic=div(mul(m,dot(v,v)),T),potential=neg(div(mul(m,mu),radius)),energy=add(kinetic,potential),L=wedge(r,p),Lrate=wedge(r,scale(w,m)),Lres=wedge(r,res);
  // Eccentricity vector and its instantaneous derivative; valid in Euclidean n dimensions.
  const vv=dot(v,v),rv=dot(r,v),radialRate=div(rv,radius),e=minus(scale(minus(scale(r,vv),scale(v,rv)),div(O,mu)),scale(r,div(O,radius)));
  function eRate(acc){return minus(scale(minus(plus(scale(r,mul(T,dot(v,acc))),scale(v,vv)),plus(scale(v,add(vv,dot(r,acc))),scale(acc,rv))),div(O,mu)),minus(scale(v,div(O,radius)),scale(r,div(rv,mul(r2,radius)))))}
  const er=eRate(w),em=eRate(g),power=dot(v,res),e2=dot(e,e);
  const orbitClass=cmp(energy,Z)<0?"negative-energy":zero(energy)?"zero-energy":"positive-energy";
  const L2=L.reduce((s,row,i)=>row.slice(i+1).reduce((t,x)=>add(t,sq(x)),s),Z),modelConsistent=res.every(zero);
  return R("ok",{scope:h.scope,gravity:{id:gravity.id,frame:gravity.frame,center:str(G),mu:fmt(mu),mass:fmt(m)},physical:{relativePosition:str(r),radiusSquared:fmt(r2),radius:fmt(radius),radialVelocity:fmt(radialRate),acceleration:str(g),force:forceStrings,forceResidual:str(res),modelConsistent,kinetic:fmt(kinetic),potential:fmt(potential),totalEnergy:fmt(energy),energyRate:fmt(power),angularMomentumTensor:L.map(str),angularMomentumRate:Lrate.map(str),angularMomentumResidualRate:Lres.map(str),angularMomentumSquared:fmt(L2),eccentricityVector:str(e),eccentricitySquared:fmt(e2),eccentricityRate:str(er),modelEccentricityRate:str(em),energyClass:orbitClass,radialMotion:L2[0]===0n},compact:h,diagnostics:{coordinatePole:h.ordinaryInverse.status==="undefined-at-pole",gravitationalCollision:false,gravityCenterMatchesReferential:frame.center.every((x,i)=>cmp(q(x),G[i])===0),transformedHamiltonian:fmt(add(add(kinetic,potential),q(h.energy.hamiltonianDrift))),physicalEnergyRate:fmt(power),physicalTrajectoryIntegrated:false,relativisticModel:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createGravity(K,D);
