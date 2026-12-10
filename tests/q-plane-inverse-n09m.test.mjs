import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-validated-evolution.mjs';
function verify(K,M){
 const {rat,add,sub,mul,div,neg,cmp,fmt,parseRational}=K,Z=rat(0n),O=rat(1n),T=rat(2n),q=x=>parseRational(x),sq=x=>mul(x,x),cube=x=>mul(sq(x),x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),contains=(b,x)=>cmp(q(b[0]),x)<=0&&cmp(x,q(b[1]))<=0,strict=(a,b)=>cmp(q(a[0]),q(b[0]))>0&&cmp(q(a[1]),q(b[1]))<0,counts={};
 function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const scope=n=>({id:"N09m",frame:"relative-inertial",unit:"normalized",dimension:n}),opts={bits:40,maxStep:"1/32",maxSteps:32,maxHalvings:6,maxIterations:6,positionPadding:"1/1024",velocityPadding:"1/1024",minimumRadiusSquared:"1/64"},point=x=>[fmt(x),fmt(x)];
 // Exact radial solution X=R*(1-t/T)^(2/3) e; mu=2R^3/(9T^2).
 function radial(n,R,T,axis,sign){
  const mu=div(mul(rat(2n),cube(R)),mul(rat(9n),sq(T))),v=neg(div(mul(rat(2n),R),mul(rat(3n),T))),dir=rat(BigInt(sign)),vec=x=>Array.from({length:n},(_,i)=>i===axis?mul(x,dir):Z),state=p=>({time:mul(T,sub(O,cube(p))),X:vec(mul(R,sq(p))),V:vec(div(v,p))}),initial=state(O),final=state(rat(9n,10n));
  return {input:{relativePositionBoundsClosed:initial.X.map(point),velocityBoundsClosed:initial.V.map(point),muBoundsClosed:point(mu),duration:fmt(final.time)},state,final};
 }
 let fixtures=0,samples=0,metrics=[];
 for(const n of [2,3,4,8,16,32])for(let j=0;j<3;j++){
  fixtures++;const R=rat(BigInt(j+2),2n),T=rat(BigInt(j+2),2n),f=radial(n,R,T,n-1,j%2?-1:1),h=M.integrate(scope(n),f.input,opts);
  check("complete validated interval",h.status==="ok"&&h.statusDetail==="certified-complete"&&h.certifiedElapsed===f.input.duration&&h.continuousClearance.requestedIntervalCertified);
  check("exact analytic endpoint",f.final.X.every((x,i)=>contains(h.endpoint.relativePositionBoundsClosed[i],x))&&f.final.V.every((v,i)=>contains(h.endpoint.velocityBoundsClosed[i],v)));
  check("strict Picard inclusion",h.segments.every(s=>s.picardImage.relativePositionBoundsClosed.every((x,i)=>strict(x,s.tube.relativePositionBoundsClosed[i]))&&s.picardImage.velocityBoundsClosed.every((x,i)=>strict(x,s.tube.velocityBoundsClosed[i]))));
  check("continuous clearance",h.segments.every(s=>cmp(q(s.tube.radiusSquaredBoundsClosed[0]),q(opts.minimumRadiusSquared))>0));
  check("continuous time coverage",h.segments[0].elapsedIntervalClosed[0]==="0"&&h.segments.at(-1).elapsedIntervalClosed[1]===f.input.duration&&h.segments.slice(1).every((s,i)=>s.elapsedIntervalClosed[0]===h.segments[i].elapsedIntervalClosed[1]&&eq(s.initial,h.segments[i].endpoint)));
  check("bounded work",h.work.fieldEvaluations<=h.work.fieldEvaluationUpperBound&&h.work.acceptedSteps<=opts.maxSteps&&h.work.attempts===h.work.acceptedSteps+h.work.failedAttempts);
  for(let k=0;k<=10;k++){
   samples++;const a=f.state(rat(BigInt(100-k),100n)),s=h.segments.find(s=>contains(s.elapsedIntervalClosed,a.time));
   check("exact analytic tube position",!!s&&a.X.every((x,i)=>contains(s.tube.relativePositionBoundsClosed[i],x)));check("exact analytic tube velocity",a.V.every((v,i)=>contains(s.tube.velocityBoundsClosed[i],v)));
  }
  if(n===2)metrics.push({R:fmt(R),T:fmt(T),segments:h.segments.length,attempts:h.work.attempts,fieldEvaluations:h.work.fieldEvaluations,clearance:h.continuousClearance.minimumRadiusSquaredLowerBound,endpointWidth:fmt(sub(q(h.endpoint.relativePositionBoundsClosed[n-1][1]),q(h.endpoint.relativePositionBoundsClosed[n-1][0])))});
 }
 const f=radial(2,O,O,0,1),i=f.input,s=scope(2),h=M.integrate(s,i,opts);
 check("deterministic",eq(h,M.integrate(s,i,opts)));
 const uncertain={...i,relativePositionBoundsClosed:[["99/100","101/100"],["0","0"]],velocityBoundsClosed:[["-101/150","-33/50"],["0","0"]],muBoundsClosed:["107811/500000","1030301/4500000"]};
 // Use an independently computed strength range for R in [0.99,1.01], T=1.
 uncertain.muBoundsClosed=[fmt(div(mul(T,cube(rat(99n,100n))),rat(9n))),fmt(div(mul(T,cube(rat(101n,100n))),rat(9n)))];
 const u=M.integrate(s,uncertain,opts);check("uncertain region complete",u.statusDetail==="certified-complete");
 for(const R of [rat(99n,100n),O,rat(101n,100n)]){const a=radial(2,R,O,0,1).final;check("uncertain analytic family endpoints",a.X.every((x,j)=>contains(u.endpoint.relativePositionBoundsClosed[j],x))&&a.V.every((x,j)=>contains(u.endpoint.velocityBoundsClosed[j],x)))}
 const blocked=M.integrate(s,{...i,relativePositionBoundsClosed:[["-1","1"],["0","0"]]},opts);check("unresolved initial collision not asserted",blocked.statusDetail==="not-certified"&&blocked.stop.code==="initial-clearance-not-certified"&&!blocked.limitations.collisionProvenByFailure&&blocked.segments.length===0);
 const prefix=M.integrate(s,i,{...opts,maxSteps:1});check("explicit prefix budget",prefix.statusDetail==="certified-prefix"&&prefix.stop.code==="accepted-step-budget-exhausted"&&prefix.certifiedElapsed==="1/32"&&!prefix.continuousClearance.requestedIntervalCertified);
 const retry=M.integrate(s,i,{...opts,maxStep:"1",maxIterations:1,maxSteps:1});check("failed attempts bounded",retry.work.failedAttempts>0&&retry.work.attempts<=7);
 const fail=M.integrate(s,{...i,duration:"1"},{...opts,maxStep:"1",maxHalvings:0,maxIterations:1});check("failure not physical collision",fail.statusDetail==="not-certified"&&fail.stop.code==="step-certification-exhausted"&&fail.certifiedElapsed==="0");
 const near=M.integrate(s,{...i,duration:"1"},{...opts,minimumRadiusSquared:"9/16"});check("guard stops before singularity",near.statusDetail!=="certified-complete"&&!near.continuousClearance.requestedIntervalCertified);
 check("invalid strength",M.integrate(s,{...i,muBoundsClosed:["0","1"]},opts).code==="domain-or-options");check("invalid padding",M.integrate(s,i,{...opts,positionPadding:"0"}).code==="domain-or-options");
 return {fixtures,samples,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,uncertainEndpoint:u.endpoint,retry:{status:retry.statusDetail,work:retry.work}};
}
console.log(JSON.stringify(verify(K,M)));
