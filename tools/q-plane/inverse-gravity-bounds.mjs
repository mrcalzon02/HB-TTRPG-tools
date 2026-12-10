// N09c certified shared-radical gravitational enclosures.
import * as K from './kernel.mjs';
import * as D from './inverse-compact-dynamic-phase.mjs';
function createGravityBounds(K,D){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,q=x=>parseRational(x),parse=x=>parseRational(x,96),str=v=>v.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),mv=(A,v)=>A.map(row=>dot(row,v)),tr=A=>A[0].map((_,i)=>A.map(row=>row[i])),sq=x=>mul(x,x);
 function isqrt(n){if(n<2n)return n;let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));while(true){const y=(x+n/x)>>1n;if(y>=x)return x;x=y}}
 function sqrtBounds(x,bits){const [n,d]=x,N=isqrt(n),D=isqrt(d);if(N*N===n&&D*D===d){const v=rat(N,D);return [v,v]}const shift=Math.max(0,Math.ceil((d.toString(2).length-n.toString(2).length)/2))+bits;const s=1n<<BigInt(shift),k=isqrt(n*s*s/d);return [rat(k,s),rat(k+1n,s)]}
 function inspect(scope,frame,source,gravity,bits=40){
  if(!exact(scope,["id","frame","unit","dimension","scale"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32)||!integer(bits,8,96))return bad("scope-or-precision");
  if(!exact(gravity,["id","frame","center","mu","mass"])||!label(gravity.id)||gravity.frame!==scope.frame||!exact(source,["position","velocity","acceleration"]))return bad("gravity-or-source");
  const n=scope.dimension,vec=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(parse);return v.every(Boolean)?v:null},G=vec(gravity.center),X=vec(source.position),v=vec(source.velocity),w=vec(source.acceleration),mu=parse(gravity.mu),m=parse(gravity.mass);
  if(!G||!X||!v||!w||!mu||!m||cmp(mu,Z)<=0||cmp(m,Z)<=0)return bad("gravity-domain");
  const r=minus(X,G),r2=dot(r,r);if(zero(r2))return bad("physical-gravity-collision","undefined");
  const base=D.transform(scope,frame,source,{mass:fmt(m),force:Array(n).fill("0")});if(base.status!=="ok")return base;
  const [l,h]=sqrtBounds(div(O,r2),bits),rational=cmp(l,h)===0;
  // Every dependent quantity below is exactly b+c*alpha, alpha=1/sqrt(r2).
  function affine(b,c){const x=add(b,mul(c,l)),y=add(b,mul(c,h));return {constant:fmt(b),inverseRadiusCoefficient:fmt(c),boundsClosed:str(cmp(x,y)<=0?[x,y]:[y,x])}}
  const av=(b,c)=>b.map((x,i)=>affine(x,c[i])),from=v=>v.map(q),z=from(base.normalizedBody.position),a=q(base.scope.scale),Q=base.frame.orientation.map(from),QT=tr(Q),d=add(O,dot(z,z)),b=r.map(x=>neg(div(mul(mu,x),r2))),f=scale(b,m),p=scale(v,m),observed=scale(w,m);
  const az=scale(mv(QT,b),div(O,a)),fz=scale(mv(QT,f),a);
  function differential(k){const t=dot(z,k);return [...plus(scale(k,neg(div(T,d))),scale(z,div(mul(rat(4n),t),sq(d)))),neg(div(mul(rat(4n),t),sq(d)))]}
  function lift(k){const t=dot(z,k);return [...plus(scale(k,neg(div(d,T))),scale(z,t)),neg(t)]}
  const W=differential(az),P=lift(fz),baseW=from(base.compact.modelAcceleration),baseP=from(base.compact.modelMomentumRate),actualW=from(base.compact.acceleration),actualP=from(base.compact.momentumRate),kin=div(dot(p,v),T),pot=neg(mul(m,mu)),energyPower=dot(v,observed),powerCoeff=neg(dot(v,f)),e0=scale(minus(scale(r,dot(v,v)),scale(v,dot(r,v))),div(O,mu)),Lrate=r.map((x,i)=>r.map((y,j)=>sub(mul(x,observed[j]),mul(y,observed[i]))));
  // Central-force torque cancels symbolically before any interval evaluation.
  const modelTorque=r.map((x,i)=>r.map((y,j)=>sub(mul(x,f[j]),mul(y,f[i]))));
  if(modelTorque.some(row=>row.some(x=>!zero(x))))throw Error("central torque invariant");
  const residual=av(observed,scale(f,neg(O))),knownZero=residual.every(x=>x.boundsClosed.every(t=>t==="0")),knownNonzero=residual.some(x=>cmp(q(x.boundsClosed[0]),Z)>0||cmp(q(x.boundsClosed[1]),Z)<0);
  // Irrational alpha times any nonzero rational force coefficient cannot equal rational observed force.
  const consistency=rational?(knownZero?"exact-agreement":"exact-mismatch"):"exact-mismatch";
  return R("ok",{scope:base.scope,gravity:{id:gravity.id,frame:gravity.frame,center:str(G),mu:fmt(mu),mass:fmt(m)},precisionBits:bits,method:"shared-inverse-radius-affine-enclosure",inverseRadius:{radicand:fmt(div(O,r2)),boundsClosed:str([l,h]),exactRational:rational},physical:{relativePosition:str(r),radiusSquared:fmt(r2),radiusBoundsClosed:str([div(O,h),div(O,l)]),acceleration:av(Array(n).fill(Z),b),force:av(Array(n).fill(Z),f),forceResidual:residual,modelConsistency:consistency,residualExcludesZeroByComponent:knownNonzero,kinetic:fmt(kin),potential:affine(Z,pot),totalEnergy:affine(kin,pot),energyRate:affine(energyPower,powerCoeff),angularMomentumRate:Lrate.map(str),modelAngularMomentumRate:modelTorque.map(str),eccentricityVector:av(e0,scale(r,neg(O)))},compact:{position:base.compact.position,velocity:base.compact.velocity,momentum:base.compact.momentum,observedAcceleration:base.compact.acceleration,observedMomentumRate:base.compact.momentumRate,modelAcceleration:av(baseW,W),modelMomentumRate:av(baseP,P),accelerationResidual:av(minus(actualW,baseW),scale(W,neg(O))),momentumRateResidual:av(minus(actualP,baseP),scale(P,neg(O))),hamiltonian:affine(add(kin,q(base.energy.hamiltonianDrift)),pot),physicalResidualPower:affine(energyPower,powerCoeff)},diagnostics:{coordinatePole:base.ordinaryInverse.status==="undefined-at-pole",gravitationalCollision:false,sharedRadicalRetained:true,finiteTrajectoryCertified:false,physicalValidation:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createGravityBounds(K,D);
