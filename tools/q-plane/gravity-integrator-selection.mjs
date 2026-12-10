// N09n explicit certified/numerical gravitational integrator selection.
import * as K from './kernel.mjs';
import * as S from './gravity-structure-integration.mjs';
import * as V from './gravity-validated-evolution.mjs';
function createIntegratorSelection(K,S,V){
 const {rat,sub,cmp,fmt,parseRational,exact,integer,R,bad}=K,Z=rat(0n),finite=x=>typeof x==="number"&&Number.isFinite(x),pos=x=>finite(x)&&x>0,q=x=>parseRational(x,96),dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),maxQ=a=>a.reduce((x,y)=>cmp(x,y)>=0?x:y,Z);
 function evaluate(scope,request){
  if(!exact(request,["kind","policy","evidence","limits"]))return bad("selection-record");
  const {kind,policy,evidence,limits}=request;
  if(kind==="certified"){
   if(!["require-complete","allow-certified-prefix"].includes(policy)||!exact(evidence,["input","options"])||!exact(limits,["maxFieldEvaluations","maxPositionWidth","maxVelocityWidth"]))return bad("certified-contract");
   const {input,options}=evidence,wp=q(limits.maxPositionWidth),wv=q(limits.maxVelocityWidth);
   if(!wp||!wv||cmp(wp,Z)<0||cmp(wv,Z)<0||!integer(limits.maxFieldEvaluations,1,4608)||!options||!integer(options.maxSteps,1,64)||!integer(options.maxHalvings,0,8)||!integer(options.maxIterations,1,8))return bad("certified-budget-or-width");
   const planned=options.maxSteps*(options.maxHalvings+1)*options.maxIterations;
   if(planned>limits.maxFieldEvaluations)return R("budget-exceeded",{code:"field-budget-preflight",kind,plannedUpperBound:planned,actualFieldEvaluations:0,selected:null});
   const result=V.integrate(scope,input,options);if(result.status!=="ok")return R(result.status,{code:"validated-backend-rejected",kind,backend:result,selected:null});
   const width=b=>maxQ(b.map(x=>sub(parseRational(x[1]),parseRational(x[0])))),p=width(result.endpoint.relativePositionBoundsClosed),v=width(result.endpoint.velocityBoundsClosed),reasons=[];
   if(result.statusDetail==="not-certified")reasons.push("no-certified-positive-duration");
   if(policy==="require-complete"&&result.statusDetail!=="certified-complete")reasons.push("complete-certificate-required");
   if(cmp(p,wp)>0)reasons.push("tolerance:position-width");if(cmp(v,wv)>0)reasons.push("tolerance:velocity-width");
   const eligible=reasons.length===0;
   return R("ok",{scope,kind,policy,method:"explicit-evidence-integrator-selection",statusDetail:eligible?"selected":"no-eligible-route",budget:{unit:"field-enclosure-evaluations",plannedUpperBound:planned,actual:result.work.fieldEvaluations,limit:limits.maxFieldEvaluations},records:[{route:"validated-picard",eligible,reasons,certification:result.statusDetail,certifiedElapsed:result.certifiedElapsed,endpointPositionWidth:fmt(p),endpointVelocityWidth:fmt(v)}],selected:eligible?{route:"validated-picard",semantics:"conditional-certified-enclosure",result}:null,evidence:result,limitations:{numericalFallbackAllowed:false,globalOptimalityEstablished:false,physicalValidation:false,positionVelocityCorrelationPreserved:false}});
  }
  if(kind!=="numerical")return bad("unsupported-evidence-kind","unsupported");
  const keys=["positionDifference","velocityDifference","maxEnergyDrift","maxAngularMomentumDrift","sphereDefect","cotangentDefect","minimumChartDenominator"];
  if(!exact(policy,["representation","structure","priority"])||!["any","source","compact"].includes(policy.representation)||!["any","exact-real-symplectic"].includes(policy.structure)||!["balanced","accuracy","conservation","work"].includes(policy.priority)||!exact(evidence,["input"])||!exact(limits,["maxForceEvaluations",...keys]))return bad("numerical-contract");
  const t=evidence.input;
  if(!t||!integer(t.steps,1,2048)||!integer(t.sampleEvery,1,t.steps)||t.steps%t.sampleEvery!==0||t.steps/t.sampleEvery>64||![1,4].includes(t.verletStepRatio)||!integer(limits.maxForceEvaluations,1,73732)||!keys.every(k=>pos(limits[k]))||limits.minimumChartDenominator>=2)return bad("numerical-budget-or-tolerance");
  const planned=3*t.steps*(4+2*t.verletStepRatio)+4;
  if(planned>limits.maxForceEvaluations)return R("budget-exceeded",{code:"force-budget-preflight",kind,plannedUpperBound:planned,actualForceEvaluations:0,selected:null});
  const coarse=S.compare(scope,t);if(coarse.status!=="ok")return R(coarse.status,{code:"coarse-backend-rejected",kind,backend:coarse,selected:null});
  const fine=S.compare(scope,{...t,steps:t.steps*2,sampleEvery:t.sampleEvery*2});
  const routes=["rk4","verlet","compactVerlet"],count=h=>routes.reduce((s,k)=>s+h[k].forceEvaluations,0);
  if(fine.status!=="ok")return R(fine.status,{code:"fine-backend-rejected",kind,backend:fine,coarseForceEvaluations:count(coarse),selected:null});
  const actual=count(coarse)+count(fine);if(actual>planned)throw Error("force evaluation accounting");
  const records=routes.map(route=>{
   const a=coarse[route],b=fine[route],compact=route==="compactVerlet",symplectic=route!=="rk4",reasons=[],base={route,coarseStatus:a.status,fineStatus:b.status,coarseCode:a.code??null,fineCode:b.code??null,exactRealSymplectic:symplectic,representation:compact?"compact":"source",forceEvaluations:a.forceEvaluations+b.forceEvaluations};
   if(policy.representation!=="any"&&policy.representation!==base.representation)reasons.push("representation-excluded");
   if(policy.structure==="exact-real-symplectic"&&!symplectic)reasons.push("structure-excluded");
   if(a.status!=="complete"||b.status!=="complete")return {...base,eligible:false,reasons:[...reasons,"incomplete-route"],metrics:null,scores:null};
   if(a.checkpoints.length!==b.checkpoints.length||a.checkpoints.some((x,i)=>x.time!==b.checkpoints[i].time||x.step*2!==b.checkpoints[i].step))return {...base,eligible:false,reasons:[...reasons,"checkpoint-alignment"],metrics:null,scores:null};
   const ad=a.diagnostics,bd=b.diagnostics,metrics={positionDifference:Math.max(...a.checkpoints.map((x,i)=>dist(x.position,b.checkpoints[i].position))),velocityDifference:Math.max(...a.checkpoints.map((x,i)=>dist(x.velocity,b.checkpoints[i].velocity))),maxEnergyDrift:Math.max(ad.maxAbsoluteSpecificEnergyDrift,bd.maxAbsoluteSpecificEnergyDrift),maxAngularMomentumDrift:Math.max(ad.maxSpecificAngularMomentumDrift,bd.maxSpecificAngularMomentumDrift),sphereDefect:compact?Math.max(ad.maxSphereDefect,bd.maxSphereDefect):null,cotangentDefect:compact?Math.max(ad.maxCotangentDefect,bd.maxCotangentDefect):null,minimumChartDenominator:compact?Math.min(ad.minChartDenominator,bd.minChartDenominator):null};
   if(Object.values(metrics).some(x=>x!==null&&!finite(x)))return {...base,eligible:false,reasons:[...reasons,"nonfinite-metric"],metrics:null,scores:null};
   for(const k of keys)if(metrics[k]!==null&&(k==="minimumChartDenominator"?metrics[k]<limits[k]:metrics[k]>limits[k]))reasons.push("tolerance:"+k);
   const accuracy=Math.max(metrics.positionDifference/limits.positionDifference,metrics.velocityDifference/limits.velocityDifference),conservation=Math.max(metrics.maxEnergyDrift/limits.maxEnergyDrift,metrics.maxAngularMomentumDrift/limits.maxAngularMomentumDrift),scores={accuracy,conservation,balanced:Math.max(accuracy,conservation),work:base.forceEvaluations};
   if(Object.values(scores).some(x=>!finite(x)))return {...base,eligible:false,reasons:[...reasons,"nonfinite-score"],metrics,scores:null};
   return {...base,eligible:reasons.length===0,reasons,metrics,scores};
  });
  const ranking=records.filter(x=>x.eligible).sort((a,b)=>a.scores[policy.priority]-b.scores[policy.priority]||a.scores.balanced-b.scores.balanced||a.scores.work-b.scores.work||routes.indexOf(a.route)-routes.indexOf(b.route)),best=ranking[0]??null;
  return R("ok",{scope,kind,policy,method:"explicit-evidence-integrator-selection",statusDetail:best?"selected":"no-eligible-route",budget:{unit:"force-evaluations",plannedUpperBound:planned,actual,limit:limits.maxForceEvaluations},records,rankedEligible:ranking.map(x=>x.route),selected:best?{route:best.route,semantics:"uncertified-numerical-estimate",result:fine[best.route]}:null,evidence:{coarse,fine},limitations:{certifiedErrorBounds:false,binary64SymplecticityCertified:false,convergenceOrderEstablished:false,globalOptimalityEstablished:false,physicalValidation:false,measuredRuntimeComparison:false}});
 }
 return Object.freeze({evaluate});
}
export {createIntegratorSelection};
export const {evaluate}=createIntegratorSelection(K,S,V);
