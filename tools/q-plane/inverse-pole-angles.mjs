// N07g certified reference-relative radial angular projections.
import * as K from './kernel.mjs';
import * as A from './inverse-algebraic-directions.mjs';
function createAngles(K,A){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,R,bad}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),zero=x=>cmp(x,Z)===0,min=(a,b)=>cmp(a,b)<=0?a:b,max=(a,b)=>cmp(a,b)>=0?a:b,point=x=>[x,x],sum=(a,b)=>[add(a[0],b[0]),add(a[1],b[1])],prod=(a,b)=>{const v=a.flatMap(x=>b.map(y=>mul(x,y)));return [v.reduce(min),v.reduce(max)]},sq=a=>{const l=mul(a[0],a[0]),h=mul(a[1],a[1]);return [cmp(a[0],Z)<=0&&cmp(a[1],Z)>=0?Z:min(l,h),max(l,h)]},horner=(p,b)=>p.reduceRight((s,x)=>sum(prod(s,b),point(x)),point(Z)),str=a=>a.map(fmt),dot=(a,b)=>a.reduce((s,x,i)=>add(s,mul(x,b[i])),Z);
 function compare(input,duration,reference,depth=24){
  const a=A.inspect(input,duration,depth);if(a.status!=="ok")return a;
  const n=a.sourceRecord.center.length;
  if(!exact(reference,["id","frame","kind","vector","side","chart"])||!label(reference.id)||reference.frame!==a.sourceRecord.frame||!["heading","plane-normal"].includes(reference.kind)||!["before","after"].includes(reference.side)||!["source","inverse"].includes(reference.chart)||!arr(reference.vector)||reference.vector.length!==n)return bad("reference");
  const H=reference.vector.map(x=>parseRational(x,96));if(H.some(x=>!x)||zero(dot(H,H)))return bad("reference-vector");
  const hn=dot(H,H);
  const events=a.events.map(e=>{
   if(!e.direction)return {...e,angleStatus:"root-unresolved",angle:null};
   const g=e.direction,side=g[reference.chart==="source"?(reference.side==="before"?"sourceRadialBeforeBounds":"sourceRadialAfterBounds"):(reference.side==="before"?"inverseRadialBeforeBounds":"inverseRadialAfterBounds")];
   if(side===null)return {...e,angleStatus:"side-unavailable",angle:null};
   const signFactor=(reference.side==="before"&&g.contactOrder%2?-1:1)*(reference.chart==="inverse"?-1:1),f=rat(BigInt(signFactor)),p=g.leadingCoefficientPolynomials.map(v=>v.map(x=>mul(q(x),f))),b=g.root.kind==="rational"?point(q(g.root.q)):g.root.qIntervalOpen.map(q);
   const dp=Array.from({length:Math.max(...p.map(x=>x.length))},(_,j)=>p.reduce((s,x,i)=>add(s,mul(x[j]??Z,H[i])),Z));
   // Preserve polynomial cancellation before interval evaluation.
   const d=horner(dp,b),componentDot=side.map((x,i)=>prod(x.map(q),point(H[i]))).reduce(sum,point(Z)),bound=[max(d[0],componentDot[0]),min(d[1],componentDot[1])];
   const norm=g.normSquaredBoundsClosed.map(q),sgn=cmp(bound[0],Z)>0?"positive":cmp(bound[1],Z)<0?"negative":bound.every(zero)?"zero":"undetermined";
   if(cmp(norm[0],Z)<=0)return {...e,angleStatus:"direction-norm-needs-refinement",angle:{dotPolynomial:str(dp),dotBoundsClosed:str(bound),dotSign:sgn,projectionSquaredBoundsClosed:null,normalizedProjectionSign:null,angleRule:null}};
   const num=sq(bound),cs=[max(Z,div(num[0],mul(norm[1],hn))),min(O,div(num[1],mul(norm[0],hn)))];
   if(cmp(cs[0],cs[1])>0)throw Error("empty normalized projection enclosure");
   // Signed sqrt endpoints are represented symbolically, not rounded.
   const lo=sgn==="positive"||cmp(bound[0],Z)>=0?{sign:1,squared:fmt(cs[0])}:{sign:-1,squared:fmt(cs[1])};
   const hi=sgn==="negative"||cmp(bound[1],Z)<=0?{sign:-1,squared:fmt(cs[0])}:{sign:1,squared:fmt(cs[1])};
   const canonical=x=>x.squared==="0"?{sign:0,squared:"0"}:x;
   const normalized=[canonical(lo),canonical(hi)],exactProjection=normalized[0].sign===normalized[1].sign&&normalized[0].squared===normalized[1].squared;
   return {...e,angleStatus:exactProjection?"exact-projection":"certified-enclosure",angle:{dotPolynomial:str(dp),dotBoundsClosed:str(bound),dotSign:sgn,projectionSquaredBoundsClosed:str(cs),normalizedProjectionSign:sgn,normalizedProjectionBoundsClosed:normalized,angleRule:reference.kind==="heading"?{function:"acos",endpointOrder:"reverse",range:"[0,pi]"}:{function:"asin",endpointOrder:"same",range:"[-pi/2,pi/2]"},relationship:reference.kind==="heading"?(sgn==="zero"?"orthogonal":sgn==="positive"?"acute-or-aligned":sgn==="negative"?"obtuse-or-opposed":"undetermined"):(sgn==="zero"?"in-plane":sgn==="positive"?"positive-side":sgn==="negative"?"negative-side":"undetermined")}};
  });
  return R("ok",{...a,reference:{...reference,vector:str(H),normSquared:fmt(hn)},events,angleSummary:{exactProjections:events.filter(e=>e.angleStatus==="exact-projection").length,certifiedEnclosures:events.filter(e=>e.angleStatus==="certified-enclosure").length,needsRefinement:events.filter(e=>e.angleStatus==="direction-norm-needs-refinement").length,unavailable:events.filter(e=>["root-unresolved","side-unavailable"].includes(e.angleStatus)).length}});
 }
 return Object.freeze({compare});
}
export const {compare}=createAngles(K,A);
