import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/delta-adherence.mjs';
import * as Router from '../tools/q-plane/uncertainty-evaluation.mjs';
// Frozen N08e baseline for exact regression comparison.
// N08e certified normal Delta and directional adherence horizon.

function createLegacyDelta(K){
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


function verify(K,M,Old,Router){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),q=x=>parseRational(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,subset=(a,b)=>contains(b,q(a[0]))&&contains(b,q(a[1])),counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const scope=n=>({id:"N08g",frame:"absolute",unit:"declared",dimension:n}),axis=(n,i)=>Array.from({length:n},(_,j)=>i===j?"1":"0"),zeros=n=>Array(n).fill("0"),input=(n,p)=>({duration:"1",coefficients:p,reference:{id:"plane",frame:"absolute",anchor:zeros(n),heading:axis(n,0),normal:axis(n,1)},positionError:zeros(n),velocityError:zeros(n),minimumCosineSquared:"1/2"}),options={maxDepth:8,maxCells:256,signedMaximumWidth:"1/256",absoluteMaximumSquaredWidth:"1/256",adherenceTimeWidth:"1/256"};
 const p=input(2,[["0","1"],["0","0","1"]]),s=scope(2),r=M.inspectAdaptive(s,p,options),u=M.inspect(s,p,8);
 check("analytic adaptive targets met",r.adaptive.stopReason==="targets-met"&&Object.values(r.adaptive.targetsMet).every(Boolean));check("analytic crossing enclosure",contains(r.adherenceHorizon.firstNonadherenceElapsedBoundsClosed,rat(1n,2n)));
 check("analytic maximum exact",eq(r.signedMaximumDeltaBoundsClosed,["1","1"])&&eq(r.maximumAbsoluteDeltaSquaredBoundsClosed,["1","1"]));check("fewer leaves than uniform",r.intervals.length<u.intervals.length&&r.adaptive.controlCellsEvaluated<r.adaptive.uniformControlCellsAtMaxDepth);
 check("accounting",r.adaptive.controlCellsEvaluated===2*r.intervals.length-1&&r.adaptive.refinements.length===r.intervals.length-1);
 const cap=M.inspectAdaptive(s,p,{...options,maxCells:1});check("budget exhaustion explicit",cap.adaptive.stopReason==="cell-budget-exhausted"&&cap.intervals.length===1&&!cap.adaptive.targetsMet.adherenceHorizon);
 const flat=input(2,[["0","2"],["0","1"]]),f=M.inspectAdaptive(s,flat,options);check("straight early stop",f.adaptive.stopReason==="targets-met"&&f.intervals.length===1);
 const uncertain={...flat,velocityError:["3","3"]},ur=M.inspectAdaptive(s,uncertain,{...options,maxDepth:2});check("irreducible uncertainty not certified",ur.adaptive.stopReason==="no-refinable-candidate"&&ur.adherenceHorizon.status==="unresolved-no-certified-failure"&&!ur.adaptive.targetsMet.adherenceHorizon);
 const neg=input(2,[["0","1"],["-3","1"]]);check("negative maximum",eq(M.inspectAdaptive(s,neg,options).signedMaximumDeltaBoundsClosed,["-2","-2"]));
 const crossing=Router.evaluate(s,{goal:"delta-adherence",policy:"certified-bounds",evidence:{kind:"adaptive-bounded-cubic",input:p,options}});check("unified routing",crossing.selectedMethod==="adaptive-bernstein-intervals"&&eq(crossing.result,r));
 check("invalid budget",M.inspectAdaptive(s,p,{...options,maxCells:0}).code==="adaptive-options");check("invalid tolerance",M.inspectAdaptive(s,p,{...options,adherenceTimeWidth:"-1"}).code==="adaptive-tolerance");
 let seed=0x514e3867;function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}const val=()=>String((next()>>>8)%7-3),poly=(p,t)=>p.reduceRight((v,c)=>add(mul(v,t),q(c)),Z);
 let fixtures=0;
 for(const n of [2,3,4,8,16,32])for(let j=0;j<8;j++){
  fixtures++;const s=scope(n),p={...input(n,Array.from({length:n},()=>[val(),val(),val(),val()])),positionError:Array(n).fill(j%2?"1/10":"0"),velocityError:Array(n).fill(j%2?"1/20":"0"),duration:String(j%3+1)},o={...options,maxDepth:5,maxCells:12},a=M.inspectAdaptive(s,p,o),b=M.inspect(s,p,0),c=M.inspect(s,p,5),d=Old.inspect(s,p,5);
  check("uniform backward compatibility",eq(c,d));check("adaptive budget respected",a.intervals.length<=o.maxCells&&a.adaptive.maximumDepthReached<=o.maxDepth);check("complete ordered cover",a.intervals[0].qIntervalClosed[0]==="0"&&a.intervals.at(-1).qIntervalClosed[1]==="1"&&a.intervals.slice(1).every((x,i)=>x.qIntervalClosed[0]===a.intervals[i].qIntervalClosed[1]));
  check("signed monotonic nesting",subset(a.signedMaximumDeltaBoundsClosed,b.signedMaximumDeltaBoundsClosed)&&subset(c.signedMaximumDeltaBoundsClosed,a.signedMaximumDeltaBoundsClosed));
  check("absolute monotonic nesting",subset(a.maximumAbsoluteDeltaSquaredBoundsClosed,b.maximumAbsoluteDeltaSquaredBoundsClosed)&&subset(c.maximumAbsoluteDeltaSquaredBoundsClosed,a.maximumAbsoluteDeltaSquaredBoundsClosed));
  check("adherence prefix nesting",cmp(q(a.adherenceHorizon.guaranteedAdherentPrefixEnd),q(b.adherenceHorizon.guaranteedAdherentPrefixEnd))>=0&&cmp(q(c.adherenceHorizon.guaranteedAdherentPrefixEnd),q(a.adherenceHorizon.guaranteedAdherentPrefixEnd))>=0);
  check("determinism",eq(a,M.inspectAdaptive(s,p,o)));check("accounting generated",a.adaptive.controlCellsEvaluated===2*a.intervals.length-1);
  for(let k=0;k<=16;k++){
   const t=rat(BigInt(k),16n),cell=a.intervals.find(e=>contains(e.qIntervalClosed,t)),delta=poly(p.coefficients[1],t),v=p.coefficients.map(x=>div(poly(x.slice(1).map((c,i)=>fmt(mul(q(c),rat(BigInt(i+1))))),t),q(p.duration))),norm=v.reduce((s,x)=>add(s,mul(x,x)),Z),adherent=cmp(v[0],Z)>0&&cmp(mul(rat(2n),mul(v[0],v[0])),norm)>=0;
   check("sample enclosed",contains(cell.signedDeltaBoundsClosed,delta)&&contains(cell.speedSquaredBoundsClosed,norm)&&contains(cell.dotBoundsClosed,v[0]));check("sample classification sound",cell.status==="unresolved"||(cell.status==="guaranteed-adherent")===adherent);
  }
 }
 return {fixtures,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),analytic:{adaptiveLeaves:r.intervals.length,uniformLeaves:u.intervals.length,evaluated:r.adaptive.controlCellsEvaluated,uniformTreeCells:r.adaptive.uniformControlCellsAtMaxDepth,horizon:r.adherenceHorizon.firstNonadherenceElapsedBoundsClosed}};
}
console.log(JSON.stringify(verify(K,M,createLegacyDelta(K),Router)));
