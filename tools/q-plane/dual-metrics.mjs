// N04 experimental dual-chart metric and arithmetic operations.
import * as K from "./kernel.mjs";
function createMetrics(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),F=rat(4n),E=rat(8n),zero=x=>cmp(x,Z)===0;
 const dot=(a,b)=>a.reduce((s,v,i)=>add(s,mul(v,b[i])),Z),norm=a=>dot(a,a),scale=(v,c)=>v.map(x=>mul(x,c)),plus=(a,b)=>a.map((x,i)=>add(x,b[i])),minus=(a,b)=>a.map((x,i)=>sub(x,b[i])),strings=x=>x===null?null:x.map(fmt),sq=x=>mul(x,x),cube=x=>mul(sq(x),x);
 function config(c){
  if(!exact(c,["id","frame","unit","dimension","scale"])||!label(c.id)||!label(c.frame)||!label(c.unit)||!integer(c.dimension,1,32))return null;
  const a=parseRational(c.scale,96);if(!a||cmp(a,Z)<=0)return null;
  return {a,A:sq(a),n:c.dimension,scope:{id:c.id,frame:c.frame,unit:c.unit,dimension:c.dimension,scale:fmt(a)}}
 }
 function vec(x,c){if(!arr(x)||x.length!==c.n)return null;const v=x.map(t=>parseRational(t,96));return v.every(Boolean)?v:null}
 const isZero=x=>zero(norm(x)),J=(x,c)=>scale(x,neg(div(c.A,norm(x))));
 const zeros=c=>Array.from({length:c.n},()=>Z);
 // null is explicitly the compactification pole at infinity, never a numeric vector.
 function point(x,c){if(x===null)return {valid:true,x:null};const v=vec(x,c);return {valid:!!v,x:v}}
 function swap(x,c){return x===null?zeros(c):isZero(x)?null:J(x,c)}
 function compact(x,c){if(x===null)return [...zeros(c),O];const r=norm(x),d=add(c.A,r);return [...scale(x,div(mul(T,c.a),d)),div(sub(r,c.A),d)]}
 const d2=(a,b)=>norm(minus(a,b));
 function exchange(scope,p){const c=config(scope);if(!c)return bad("scope");const x=point(p,c);if(!x.valid)return bad("point");return R("ok",{scope:c.scope,point:strings(swap(x.x,c)),compact:strings(compact(swap(x.x,c),c))})}
 function distances(scope,p,q,chart){
  const c=config(scope);if(!c)return bad("scope");const x=point(p,c),y=point(q,c);if(!x.valid||!y.valid)return bad("point");if(!["ordinary","inverse"].includes(chart))return bad("chart");
  const a=x.x,b=y.x,otherA=swap(a,c),otherB=swap(b,c),finite=(x,y)=>x===null||y===null?null:fmt(d2(x,y));
  return R("ok",{scope:c.scope,chart,chartEuclideanSquared:finite(a,b),pairedChartEuclideanSquared:finite(otherA,otherB),originalMetricSquared:chart==="ordinary"?finite(a,b):finite(otherA,otherB),compactChordSquared:fmt(d2(compact(a,c),compact(b,c))),compactGeodesicRule:"2 asin(sqrt(compactChordSquared)/2)",compactUnit:"dimensionless"})
 }
 // Pull back ordinary addition and scalar multiplication through the paired chart.
 // Inverse infinity (null) is the additive identity; inverse zero is excluded.
 function combine(scope,op,p,q){
  const c=config(scope);if(!c)return bad("scope");const x=point(p,c);if(!x.valid)return bad("point");if(x.x!==null&&isZero(x.x))return bad("original-infinity","undefined");
  const a=swap(x.x,c);let b,out;
  if(op==="add"||op==="sub"){
   const y=point(q,c);if(!y.valid)return bad("point");if(y.x!==null&&isZero(y.x))return bad("original-infinity","undefined");
   b=swap(y.x,c);out=op==="add"?plus(a,b):minus(a,b)
  }else if(op==="scale"){const t=parseRational(q,96);if(!t)return bad("scalar");out=scale(a,t)}
  else return bad("operator","unsupported");
  return R("ok",{scope:c.scope,chart:"inverse",point:strings(swap(out,c)),identity:null})
 }
 // Exact chain rule for a twice differentiable curve, local chart away from the pole.
 function jet(x,v,w,c){
  const r=norm(x),b=dot(x,v),db=add(norm(v),dot(x,w)),A=c.A;
  const Y=J(x,c),V=scale(minus(scale(v,div(O,r)),scale(x,div(mul(T,b),sq(r)))),neg(A));
  const W=scale(plus(minus(minus(scale(w,div(O,r)),scale(v,div(mul(F,b),sq(r)))),scale(x,div(mul(T,db),sq(r)))),scale(x,div(mul(E,sq(b)),cube(r)))),neg(A));
  return [Y,V,W]
 }
 function curvature(v,w){const s=norm(v);return zero(s)?null:div(sub(mul(s,norm(w)),sq(dot(v,w))),cube(s))}
 function curveJet(scope,p,velocity,acceleration){
  const c=config(scope);if(!c)return bad("scope");const x=vec(p,c),v=vec(velocity,c),w=vec(acceleration,c);if(!x||!v||!w)return bad("jet");if(isZero(x))return bad("pole","undefined");
  const [y,V,W]=jet(x,v,w,c),r=norm(x),k=div(c.A,r),round=div(mul(F,c.A),sq(add(c.A,r))),back=jet(y,V,W,c);
  const cs=curvature(v,w),ci=curvature(V,W);
  return R("ok",{scope:c.scope,source:{point:strings(x),velocity:strings(v),acceleration:strings(w)},inverse:{point:strings(y),velocity:strings(V),acceleration:strings(W)},roundSpeedSquared:fmt(mul(round,norm(v))),originalSpeedSquared:fmt(norm(v)),inverseEuclideanSpeedSquared:fmt(norm(V)),inversePullbackFactorSquared:fmt(sq(div(c.A,norm(y)))),conformalFactorSquared:fmt(sq(k)),originalCurvatureSquared:cs===null?null:fmt(cs),inverseEuclideanCurvatureSquared:ci===null?null:fmt(ci),recoveredOriginal:{point:strings(back[0]),velocity:strings(back[1]),acceleration:strings(back[2])}})
 }
 return Object.freeze({exchange,distances,combine,curveJet})
}
export const {exchange,distances,combine,curveJet}=createMetrics(K);
