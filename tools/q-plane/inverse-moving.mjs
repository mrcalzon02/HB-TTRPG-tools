// N06d moving center and reciprocal scale, exact local second-order jets.
import * as K from './kernel.mjs';
function createMoving(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),str=v=>v.map(fmt),sq=x=>mul(x,x);
 // Taylor coefficients [value, first derivative, half second derivative].
 const ja=(a,b)=>a.map((x,i)=>add(x,b[i])),jm=(a,b)=>[mul(a[0],b[0]),add(mul(a[0],b[1]),mul(a[1],b[0])),add(add(mul(a[0],b[2]),mul(a[1],b[1])),mul(a[2],b[0]))],jn=a=>a.map(neg);
 function jd(a,b){const c0=div(a[0],b[0]),c1=div(sub(a[1],mul(c0,b[1])),b[0]),c2=div(sub(sub(a[2],mul(c0,b[2])),mul(c1,b[1])),b[0]);return [c0,c1,c2]}
 const jdot=(a,b)=>a.reduce((s,x,i)=>ja(s,jm(x,b[i])),[Z,Z,Z]),pack=(x,v,w)=>x.map((a,i)=>[a,v[i],div(w[i],T)]),unpack=j=>[j.map(a=>a[0]),j.map(a=>a[1]),j.map(a=>mul(T,a[2]))];
 function transform(scope,frame,source,model){
  if(!exact(scope,["id","frame","unit","dimension","scale"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,1,32))return bad("scope");
  const parse=x=>parseRational(x,96),a=parse(scope.scale),n=scope.dimension;if(!a||cmp(a,Z)<=0)return bad("scale");
  const vec=x=>{if(!arr(x)||x.length!==n)return null;const v=x.map(parse);return v.every(Boolean)?v:null};
  if(!exact(frame,["center","velocity","acceleration","scaleVelocity","scaleAcceleration"])||!exact(source,["position","velocity","acceleration"])||!exact(model,["mass","force"]))return bad("record");
  const C=vec(frame.center),Cv=vec(frame.velocity),Cw=vec(frame.acceleration),av=parse(frame.scaleVelocity),aw=parse(frame.scaleAcceleration),X=vec(source.position),v=vec(source.velocity),w=vec(source.acceleration),m=parse(model.mass),F=vec(model.force);
  if(!C||!Cv||!Cw||!av||!aw||!X||!v||!w||!m||cmp(m,Z)<=0||!F)return bad("domain");
  const x=minus(X,C),u=minus(v,Cv),z=minus(w,Cw),r=dot(x,x);if(cmp(r,Z)===0)return bad("pole","undefined");
  const aj=[a,av,div(aw,T)],Aj=jm(aj,aj),A=Aj[0],lambda=div(Aj[1],A),Xj=pack(x,u,z),invert=j=>{const rr=jdot(j,j);return j.map(a=>jn(jd(jm(Aj,a),rr)))};
  const Yj=invert(Xj),[y,V,W]=unpack(Yj),[bx,bv,bw]=unpack(invert(Yj)),c=div(A,r),reflect=b=>minus(scale(x,div(mul(T,dot(x,b)),r)),b),D=b=>scale(reflect(b),c),invD=b=>scale(reflect(b),div(O,c));
  const p=scale(v,m),pd=scale(w,m),P=invD(p),dr=mul(T,dot(x,u)),dA=Aj[1];
  const dN=minus(plus(plus(scale(u,mul(T,dot(x,p))),scale(x,mul(T,dot(u,p)))),scale(x,mul(T,dot(x,pd)))),plus(scale(p,dr),scale(pd,r)));
  const Pd=minus(scale(dN,div(O,A)),scale(P,lambda));
  const drift=minus(scale(y,lambda),D(Cv)),physicalVelocity=D(v);
  const ry=dot(y,y),A2=sq(A),geo=scale(y,neg(div(mul(mul(T,ry),dot(P,P)),mul(m,A2))));
  const gradDrift=plus(scale(minus(plus(scale(P,dot(y,Cv)),scale(Cv,dot(y,P))),scale(y,dot(P,Cv))),neg(div(T,A))),scale(P,lambda));
  const modelPd=minus(plus(geo,invD(F)),gradDrift),res=minus(pd,F);
  const kinetic=div(dot(p,p),mul(T,m)),modelW=minus(W,D(scale(res,div(O,m))));
  return R("ok",{scope:{...scope,scale:fmt(a)},frame:{center:str(C),velocity:str(Cv),acceleration:str(Cw),scaleVelocity:fmt(av),scaleAcceleration:fmt(aw)},model:{mass:fmt(m),force:str(F)},source:{position:str(X),velocity:str(v),acceleration:str(w),momentum:str(p),forceResidual:str(res)},inverse:{position:str(y),velocity:str(V),acceleration:str(W),momentum:str(P),momentumRate:str(Pd),drift:str(drift),transportedPhysicalVelocity:str(physicalVelocity),modelMomentumRate:str(modelPd),modelAcceleration:str(modelW),momentumRateResidual:str(minus(Pd,modelPd)),accelerationResidual:str(minus(W,modelW))},recovered:{position:str(plus(bx,C)),velocity:str(plus(bv,Cv)),acceleration:str(plus(bw,Cw))},energy:{sourceKinetic:fmt(kinetic),inverseMetricKinetic:fmt(div(mul(sq(c),dot(P,P)),mul(T,m))),hamiltonianKineticPlusDrift:fmt(add(kinetic,dot(P,drift)))},power:{sourceResidual:fmt(dot(v,res)),transportedResidual:fmt(dot(physicalVelocity,minus(Pd,modelPd))),coordinateResidual:fmt(dot(V,minus(Pd,modelPd)))}});
 }
 return Object.freeze({transform});
}
export const {transform}=createMoving(K);
