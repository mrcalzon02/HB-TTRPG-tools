// N07e algebraic pole directional descriptors and certified interval bounds.
import * as K from './kernel.mjs';
import * as S from './inverse-spline.mjs';
import * as E from './inverse-pole-events.mjs';
function createAlgebraic(K,S,E){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),zero=x=>cmp(x,Z)===0,minimum=a=>a.reduce((x,y)=>cmp(x,y)<=0?x:y),maximum=a=>a.reduce((x,y)=>cmp(x,y)>=0?x:y),power=(x,n)=>Array.from({length:n},()=>x).reduce(mul,O),choose=[[1],[1,1],[1,2,1],[1,3,3,1]];
 const point=x=>[x,x],plus=(a,b)=>[add(a[0],b[0]),add(a[1],b[1])],times=(a,b)=>{const v=a.flatMap(x=>b.map(y=>mul(x,y)));return [minimum(v),maximum(v)]},scale=(a,k)=>times(a,point(k)),range=(p,x)=>p.reduceRight((s,c)=>plus(times(s,x),point(c)),point(Z)),squared=a=>{const l=mul(a[0],a[0]),h=mul(a[1],a[1]);return [cmp(a[0],Z)<=0&&cmp(a[1],Z)>=0?Z:minimum([l,h]),maximum([l,h])]},sign=a=>cmp(a[0],Z)>0?"positive":cmp(a[1],Z)<0?"negative":a.every(zero)?"zero":"undetermined",strings=v=>v.map(fmt),boxes=v=>v.map(strings);
 function inspect(input,duration,depth=24){
  const loc=E.locate(input,duration,depth);if(loc.status!=="ok")return loc;
  const c=S.classify(input);if(c.status!=="ok")return c;
  const d=q(loc.duration),a=q(c.source.scale),coeff=c.source.coefficients.map(v=>v.map(q));
  const events=loc.events.map(e=>{
   if(e.kind==="unresolved-cluster")return {...e,directionStatus:"multiple-roots-unresolved",direction:null};
   const m=e.multiplicity;if(!Number.isInteger(m)||m<1||m>3)return {...e,directionStatus:"multiplicity-unavailable",direction:null};
   const exact=e.kind==="exact",bracket=exact?point(q(e.q)):e.qIntervalOpen.map(q),lead=coeff.map(p=>p.length<=m?[Z]:p.slice(m).map((v,j)=>div(mul(v,rat(BigInt(choose[j+m][m]))),power(d,m))));
   const L=lead.map(p=>range(p,bracket)),signs=L.map(sign),norm=L.map(squared).reduce(plus,point(Z)),witness=signs.findIndex(s=>s==="positive"||s==="negative"),before=exact&&e.q==="0"?null:L.map(x=>scale(x,m%2?neg(O):O)),after=exact&&e.q==="1"?null:L,flip=v=>v===null?null:boxes(v.map(x=>scale(x,neg(O))));
   const compact=[...L.map(x=>scale(x,div(neg(T),a))),point(Z)];
   const exactVector=L.every(x=>cmp(x[0],x[1])===0);
   return {...e,directionStatus:exactVector&&witness>=0?"exact-vector":witness>=0?"certified-nonzero-enclosure":"enclosure-needs-refinement",direction:{root:exact?{kind:"rational",q:e.q}:{kind:"isolated-real-root",definingPolynomial:c.commonPolynomial,qIntervalOpen:e.qIntervalOpen},contactOrder:m,leadingCoefficientPolynomials:boxes(lead),componentBoundsClosed:boxes(L),componentSigns:signs,nonzeroWitnessComponent:witness<0?null:witness,normSquaredBoundsClosed:strings(norm),exactLeadingCoefficient:exactVector?strings(L.map(x=>x[0])):null,sourceRadialBeforeBounds:before===null?null:boxes(before),sourceRadialAfterBounds:after===null?null:boxes(after),inverseRadialBeforeBounds:flip(before),inverseRadialAfterBounds:flip(after),compactLeadingCoefficientBounds:boxes(compact)}};
  });
  return R("ok",{sourceRecord:loc.sourceRecord,duration:loc.duration,depth,poleClassification:loc.poleClassification,statusDetail:loc.statusDetail,distinctEvents:loc.distinctEvents,unresolvedDistinctEvents:loc.unresolvedDistinctEvents,commonPolynomial:c.commonPolynomial,events,summary:{exactVectors:events.filter(e=>e.directionStatus==="exact-vector").length,certifiedNonzeroEnclosures:events.filter(e=>e.directionStatus==="certified-nonzero-enclosure").length,enclosuresNeedingRefinement:events.filter(e=>e.directionStatus==="enclosure-needs-refinement").length,unresolvedClusters:events.filter(e=>e.directionStatus==="multiple-roots-unresolved").length}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createAlgebraic(K,S,E);
