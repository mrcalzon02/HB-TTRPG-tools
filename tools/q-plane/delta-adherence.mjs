// N08e certified normal Delta and directional adherence horizon.
import * as K from './kernel.mjs';
function createDelta(K){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational,arr,exact,label,integer,R,bad}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x,96),zero=x=>cmp(x,Z)===0,min=(a,b)=>cmp(a,b)<=0?a:b,max=(a,b)=>cmp(a,b)>=0?a:b,abs=x=>max(x,neg(x)),str=v=>v.map(fmt),sum=v=>v.reduce(add,Z),dot=(a,b)=>sum(a.map((x,i)=>mul(x,b[i]))),sq=x=>mul(x,x),mid=(a,b)=>div(add(a,b),T);
 const hull=v=>[v.reduce(min),v.reduce(max)],expand=(b,e)=>[sub(b[0],e),add(b[1],e)],square=b=>[cmp(b[0],Z)<=0&&cmp(b[1],Z)>=0?Z:min(sq(b[0]),sq(b[1])),max(sq(b[0]),sq(b[1]))],boxNorm=b=>[sum(b.map(x=>square(x)[0])),sum(b.map(x=>square(x)[1]))];
 function split(p){const left=[p[0]],right=[p.at(-1)];while(p.length>1){p=p.slice(1).map((v,i)=>mid(p[i],v));left.push(p[0]);right.unshift(p.at(-1))}return [left,right]}
 function inspect(scope,input,depth=6){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32)||!integer(depth,0,8))return bad("scope-or-depth");
  if(!exact(input,["duration","coefficients","reference","positionError","velocityError","minimumCosineSquared"]))return bad("record");
  const n=scope.dimension,vec=v=>arr(v)&&v.length===n?v.map(q):null,valid=v=>v&&v.every(Boolean),T0=q(input.duration),c=q(input.minimumCosineSquared),ref=input.reference;
  if(!T0||cmp(T0,Z)<=0||!c||cmp(c,Z)<=0||cmp(c,O)>0||!exact(ref,["id","frame","anchor","heading","normal"])||!label(ref.id)||ref.frame!==scope.frame)return bad("reference-or-threshold");
  const A=vec(ref.anchor),H=vec(ref.heading),N=vec(ref.normal),ep=vec(input.positionError),ev=vec(input.velocityError);
  if(![A,H,N,ep,ev].every(valid)||ep.some(x=>cmp(x,Z)<0)||ev.some(x=>cmp(x,Z)<0)||zero(dot(H,H))||cmp(dot(N,N),O)!==0||!zero(dot(H,N)))return bad("geometry-or-error");
  if(!arr(input.coefficients)||input.coefficients.length!==n)return bad("coefficients");
  const p=input.coefficients.map(v=>arr(v)&&v.length>=1&&v.length<=4?v.map(q):null);
  if(p.some(v=>!valid(v)))return bad("coefficients");
  // Cubic Bernstein controls for position, quadratic for physical-time velocity.
  const P=p.map(v=>{const [a,b=Z,c=Z,d=Z]=v;return [a,add(a,div(b,rat(3n))),add(add(a,div(mul(T,b),rat(3n))),div(c,rat(3n))),sum([a,b,c,d])]});
  const V=P.map(v=>v.slice(1).map((x,i)=>div(mul(rat(3n),sub(x,v[i])),T0)));
  const D=Array.from({length:4},(_,j)=>sub(dot(N,P.map(v=>v[j])),dot(N,A))),G=Array.from({length:3},(_,j)=>dot(H,V.map(v=>v[j]))),pe=dot(N.map(abs),ep),ve=dot(H.map(abs),ev),hn=dot(H,H),threshold=mul(c,hn);
  let leaves=[{l:Z,h:O,d:D,g:G,v:V}];
  for(let k=0;k<depth;k++)leaves=leaves.flatMap(e=>{const [d0,d1]=split(e.d),[g0,g1]=split(e.g),v=e.v.map(split),m=mid(e.l,e.h);return [{l:e.l,h:m,d:d0,g:g0,v:v.map(x=>x[0])},{l:m,h:e.h,d:d1,g:g1,v:v.map(x=>x[1])}]});
  function classify(g,v){
   const d=expand(hull(g),ve),norm=boxNorm(v.map((x,i)=>expand(hull(x),ev[i]))),positiveLo=max(Z,d[0]),positiveHi=max(Z,d[1]);
   const status=cmp(d[0],Z)>0&&cmp(norm[0],Z)>0&&cmp(sq(positiveLo),mul(threshold,norm[1]))>=0?"guaranteed-adherent":cmp(d[1],Z)<=0||cmp(sq(positiveHi),mul(threshold,norm[0]))<0?"guaranteed-nonadherent":"unresolved";
   return {status,dotBoundsClosed:str(d),speedSquaredBoundsClosed:str(norm)};
  }
  const records=[];let lower=null,upper=null,absLower=Z,absUpper=Z,prefix=Z,prefixOpen=true,firstFailure=null;
  const point=(e,j)=>classify([e.g[j]],e.v.map(x=>[x[j]]));
  const first=point(leaves[0],0);
  if(first.status==="guaranteed-nonadherent")firstFailure=Z;
  for(const e of leaves){
   const d=expand(hull(e.d),pe),d0=expand([e.d[0],e.d[0]],pe),d1=expand([e.d[3],e.d[3]],pe),a=classify(e.g,e.v),left=point(e,0),right=point(e,2);
   const l=max(d0[0],d1[0]),u=d[1],al=max(square(d0)[0],square(d1)[0]),au=square(d)[1];
   lower=lower===null?l:max(lower,l);upper=upper===null?u:max(upper,u);absLower=max(absLower,al);absUpper=max(absUpper,au);
   if(prefixOpen&&a.status==="guaranteed-adherent")prefix=e.h;else prefixOpen=false;
   if(firstFailure===null){if(left.status==="guaranteed-nonadherent"||a.status==="guaranteed-nonadherent")firstFailure=e.l;else if(right.status==="guaranteed-nonadherent")firstFailure=e.h;}
   records.push({qIntervalClosed:str([e.l,e.h]),elapsedIntervalClosed:str([mul(T0,e.l),mul(T0,e.h)]),signedDeltaBoundsClosed:str(d),...a,leftStatus:left.status,rightStatus:right.status});
  }
  const all=prefixOpen,peak=records.filter(r=>cmp(parseRational(r.signedDeltaBoundsClosed[1]),lower)>=0).map(r=>r.qIntervalClosed);
  const horizon={status:all?"guaranteed-through-observation":firstFailure!==null?"bounded-first-nonadherence":"unresolved-no-certified-failure",initialStatus:first.status,guaranteedAdherentPrefixEnd:fmt(mul(T0,prefix)),initialAdherenceGuaranteed:first.status==="guaranteed-adherent",firstNonadherenceElapsedBoundsClosed:firstFailure===null?null:str([mul(T0,prefix),mul(T0,firstFailure)]),upperBoundObserved:firstFailure!==null};
  return R("ok",{scope,reference:{id:ref.id,frame:ref.frame,anchor:str(A),heading:str(H),normal:str(N)},duration:fmt(T0),minimumCosineSquared:fmt(c),depth,positionError:str(ep),velocityError:str(ev),signedMaximumDeltaBoundsClosed:str([lower,upper]),maximumAbsoluteDeltaSquaredBoundsClosed:str([absLower,absUpper]),candidateSignedPeakIntervals:peak,adherenceHorizon:horizon,intervals:records,assumptions:{model:"declared-cubic-with-pointwise-component-error-bounds",zeroVelocityAdherent:false,positionVelocityConsistencyCertified:false,physicalPrediction:false,originalQDeltaReplaced:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createDelta(K);
