// N03 experimental exact pole analysis for declared rational cubic segments.
import * as K from "./kernel.mjs";
function createInverseSpline(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),range=n=>Array.from({length:n},(_,i)=>i),zero=x=>cmp(x,Z)===0;
 const trim=p=>{let n=p.length;while(n&&zero(p[n-1]))n--;return p.slice(0,n)},deriv=p=>trim(p.slice(1).map((v,i)=>mul(v,rat(BigInt(i+1))))),evalP=(p,t)=>p.reduceRight((s,x)=>add(mul(s,t),x),Z),monic=p=>p.length?p.map(x=>div(x,p[p.length-1])):[];
 function divide(a,b){if(!b.length)throw Error("polynomial zero divisor");let r=trim(a),q=range(Math.max(0,a.length-b.length+1)).map(()=>Z);while(r.length>=b.length){const k=r.length-b.length,c=div(r[r.length-1],b[b.length-1]);q[k]=c;for(let j=0;j<b.length;j++)r[k+j]=sub(r[k+j],mul(c,b[j]));r=trim(r)}return [trim(q),r]}
 function gcd(a,b){a=trim(a);b=trim(b);while(b.length){[a,b]=[b,divide(a,b)[1]]}return monic(a)}
 function roots(p){
  const g=monic(p);if(!g.length)return {all:true,start:true,end:true,interior:null};
  const start=zero(evalP(g,Z)),end=zero(evalP(g,O));let s=divide(g,gcd(g,deriv(g)))[0]; // square-free part
  if(start)s=divide(s,[Z,O])[0];if(end)s=divide(s,[neg(O),O])[0];
  if(s.length<=1)return {all:false,start,end,interior:0};
  const chain=[s,deriv(s)];while(true){const r=divide(chain[chain.length-2],chain[chain.length-1])[1];if(!r.length)break;chain.push(r.map(neg))}
  const variation=t=>{const signs=chain.map(p=>cmp(evalP(p,t),Z)).filter(x=>x!==0);return signs.slice(1).reduce((n,x,i)=>n+(x!==signs[i]?1:0),0)};
  return {all:false,start,end,interior:variation(Z)-variation(O)}
 }
 const dot=(a,b)=>a.reduce((s,v,i)=>add(s,mul(v,b[i])),Z),norm=a=>dot(a,a),scale=(v,c)=>v.map(x=>mul(x,c)),vecAdd=(a,b)=>a.map((x,i)=>add(x,b[i])),mid=(a,b)=>scale(vecAdd(a,b),rat(1n,2n)),strings=v=>v.map(fmt),minimum=a=>a.reduce((x,y)=>cmp(x,y)<=0?x:y),maximum=a=>a.reduce((x,y)=>cmp(x,y)>=0?x:y);
 function parse(input){
  if(!exact(input,["id","frame","center","scale","coefficients"])||!label(input.id)||!label(input.frame)||!arr(input.coefficients)||input.coefficients.length<1||input.coefficients.length>32||!arr(input.center)||input.center.length!==input.coefficients.length)return bad("record");
  const a=parseRational(input.scale,96),c=input.center.map(x=>parseRational(x,96)),p=input.coefficients.map(v=>arr(v)&&v.length>=1&&v.length<=4?v.map(x=>parseRational(x,96)):null);
  if(!a||cmp(a,Z)<=0||c.some(x=>!x)||p.some(v=>!v||v.some(x=>!x)))return bad("rational-domain");
  // Input polynomials represent original absolute coordinates. Center only changes the constant term.
  const rel=p.map((v,i)=>trim([sub(v[0],c[i]),...v.slice(1)]));
  return {a,c,p,rel,source:{id:input.id,frame:input.frame,center:strings(c),scale:fmt(a),coefficients:p.map(strings)}}
 }
 function classify(input){const a=parse(input);if(a.status)return a;const g=a.rel.reduce(gcd,[]),r=roots(g);return R("ok",{source:a.source,classification:r.all?"identically-pole":r.start||r.end||r.interior>0?"pole-intersecting":"pole-free",commonPolynomial:strings(g),roots:r})}
 function evaluate(input,t){const a=parse(input);if(a.status)return a;const q=parseRational(t,96);if(!q||cmp(q,Z)<0||cmp(q,O)>0)return bad("parameter-domain","undefined");
  const x=a.rel.map(p=>evalP(p,q)),r=norm(x),A=mul(a.a,a.a),d=add(A,r),u=[...scale(x,div(mul(T,a.a),d)),div(sub(r,A),d)],inverse=zero(r)?null:strings(scale(x,neg(div(A,r))));
  return R("ok",{q:fmt(q),relative:strings(x),radiusSquared:fmt(r),inverseStatus:zero(r)?"undefined":"ok",inverseRelative:inverse,compact:strings(u),compactInverse:strings(scale(u,neg(O)))})
 }
 // Degree-elevated cubic Bernstein controls for all coordinate polynomials of degree <= 3.
 function controls(p){const b=range(4).map(()=>Z);for(let j=0;j<p.length;j++)b[j]=p[j];return [b[0],add(b[0],div(b[1],rat(3n))),add(add(b[0],div(mul(T,b[1]),rat(3n))),div(b[2],rat(3n))),b.reduce(add,Z)]}
 function split(P){const a=mid(P[0],P[1]),b=mid(P[1],P[2]),c=mid(P[2],P[3]),d=mid(a,b),e=mid(b,c),f=mid(d,e);return [[P[0],a,d,f],[f,e,c,P[3]]]}
 function bounds(input,depth=4){const a=parse(input);if(a.status)return a;if(!Number.isSafeInteger(depth)||depth<0||depth>8)return bad("depth");
  const p=a.rel.map(controls);let pieces=[range(4).map(i=>p.map(v=>v[i]))];for(let i=0;i<depth;i++)pieces=pieces.flatMap(split);
  const lows=pieces.map(P=>{const close=P[0].map((_,i)=>{const v=P.map(x=>x[i]),l=minimum(v),h=maximum(v);return cmp(l,Z)>0?l:cmp(h,Z)<0?h:Z});return norm(close)});
  const lo=minimum(lows),hi=maximum(pieces.flatMap(P=>P.map(norm))),A=mul(a.a,a.a);
  return R("ok",{depth,segments:pieces.length,sourceRadiusSquared:[fmt(lo),fmt(hi)],inverseRadiusSquared:cmp(lo,Z)>0?[fmt(div(mul(A,A),hi)),fmt(div(mul(A,A),lo))]:null,boundStatus:cmp(lo,Z)>0?"positive-clearance":"clearance-not-certified"})
 }
 return Object.freeze({classify,evaluate,bounds})
}
export const {classify,evaluate,bounds}=createInverseSpline(K);
