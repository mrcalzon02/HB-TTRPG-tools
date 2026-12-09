// N07b exact Sturm pole-event isolation and diagnostics.
import * as K from './kernel.mjs';
import * as S from './inverse-spline.mjs';
import * as C from './inverse-compact.mjs';
function createEvents(K,S,C){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),zero=x=>cmp(x,Z)===0,trim=p=>{let n=p.length;while(n&&zero(p[n-1]))n--;return p.slice(0,n)},der=p=>trim(p.slice(1).map((x,i)=>mul(x,rat(BigInt(i+1))))),ev=(p,x)=>p.reduceRight((a,b)=>add(mul(a,x),b),Z),monic=p=>p.length?p.map(x=>div(x,p.at(-1))):[];
 function divide(a,b){if(!b.length)throw Error("zero polynomial divisor");let r=trim(a),q=Array.from({length:Math.max(0,a.length-b.length+1)},()=>Z);while(r.length>=b.length){const k=r.length-b.length,c=div(r.at(-1),b.at(-1));q[k]=c;for(let i=0;i<b.length;i++)r[k+i]=sub(r[k+i],mul(c,b[i]));r=trim(r)}return [trim(q),r]}
 function gcd(a,b){while(b.length){[a,b]=[b,divide(a,b)[1]]}return monic(a)}
 const squarefree=p=>p.length<2?p:divide(p,gcd(p,der(p)))[0];
 function chain(p){const s=squarefree(p);if(s.length<2)return [];const c=[s,der(s)];while(true){const r=divide(c.at(-2),c.at(-1))[1];if(!r.length)return c;c.push(r.map(neg))}}
 function signAt(p,x,side){let n=0;while(p.length){const s=cmp(ev(p,x),Z);if(s)return side===-1&&n%2?-s:s;p=der(p);n++}return 0}
 function variation(c,x,side){const signs=c.map(p=>signAt(p,x,side)).filter(Boolean);return signs.slice(1).reduce((n,s,i)=>n+(s!==signs[i]?1:0),0)}
 const count=(c,l,h)=>variation(c,l,1)-variation(c,h,-1);
 function locate(input,duration,depth=24){
  if(!integer(depth,1,64))return bad("depth");const d=parseRational(duration,96);if(!d||cmp(d,Z)<=0)return bad("duration");
  const c=S.classify(input);if(c.status!=="ok")return c;
  const common={sourceRecord:c.source,duration:fmt(d),depth,poleClassification:c.classification,poleRoots:c.roots};
  if(c.roots.all)return R("ok",{...common,statusDetail:"identically-pole",distinctEvents:null,events:[],unresolvedDistinctEvents:null});
  const g=c.commonPolynomial.map(x=>parseRational(x)),sf=squarefree(g),st=chain(g),ladders=[];let p=g;
  while(p.length>1){ladders.push(chain(p));p=gcd(p,der(p))}
  const events=[];
  function parity(m){return m%2?"opposite-radial-sides":"same-radial-side"}
  function exactEvent(x){let m=0,p=g;while(p.length&&zero(ev(p,x))){m++;p=der(p)}const diag=C.inspect(input,fmt(x),fmt(d));events.push({kind:"exact",q:fmt(x),elapsedTime:fmt(mul(x,d)),multiplicity:m,radialParity:parity(m),diagnosticStatus:diag.status==="ok"?"ok":"adapter-domain",diagnostic:diag.status==="ok"?diag:null,distinctRoots:1})}
  function interval(l,h,n){
   const multiplicity=n===1?ladders.reduce((m,c)=>m+count(c,l,h),0):null;
   events.push({kind:n===1?"isolated":"unresolved-cluster",qIntervalOpen:[fmt(l),fmt(h)],elapsedTimeIntervalOpen:[fmt(mul(l,d)),fmt(mul(h,d))],width:fmt(sub(h,l)),distinctRoots:n,multiplicity,radialParity:multiplicity===null?null:parity(multiplicity),diagnosticStatus:"exact-progression-required",diagnostic:null});
  }
  function visit(l,h,n,k){if(!n)return;if(k===depth){interval(l,h,n);return}const mid=div(add(l,h),T),root=zero(ev(sf,mid)),nl=count(st,l,mid),nr=count(st,mid,h);if(nl+nr+(root?1:0)!==n)throw Error("Sturm subdivision invariant");visit(l,mid,nl,k+1);if(root)exactEvent(mid);visit(mid,h,nr,k+1)}
  if(c.roots.start)exactEvent(Z);
  if(sf.length===2){const x=div(neg(sf[0]),sf[1]);if(cmp(x,Z)>0&&cmp(x,O)<0)exactEvent(x)}
  else if(c.roots.interior)visit(Z,O,c.roots.interior,0);
  if(c.roots.end)exactEvent(O);
  const expected=Number(c.roots.start)+Number(c.roots.end)+c.roots.interior,actual=events.reduce((n,e)=>n+e.distinctRoots,0);if(actual!==expected)throw Error("pole count mismatch");
  const unresolved=events.filter(e=>e.kind==="unresolved-cluster").reduce((n,e)=>n+e.distinctRoots,0);
  return R("ok",{...common,statusDetail:unresolved?"partial-isolation":expected?"complete-isolation":"pole-free",distinctEvents:expected,events,unresolvedDistinctEvents:unresolved});
 }
 return Object.freeze({locate});
}
export const {locate}=createEvents(K,S,C);
