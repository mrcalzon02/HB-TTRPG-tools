// N09g bounded numerical referential selection.
import * as K from './kernel.mjs';
import * as O from './gravity-trajectory.mjs';
function createSelection(K,O){
 const {exact,arr,label,integer,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
 const keys=["positionDifference","velocityDifference","specificEnergyDrift","angularMomentumDrift","sphereDefect","tangencyDefect","minimumChartDenominator"];
 function select(scope,input){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["trajectory","candidates","policy","tolerances","maxRhsEvaluations"]))return bad("selection-record");
  const {trajectory:t,candidates,policy,tolerances:tol,maxRhsEvaluations:budget}=input,n=scope.dimension;
  if(!exact(t,["position","velocity","gravityCenter","mu","duration","steps","sampleEvery","minimumRadius","minimumChartDenominator"])||!integer(t.steps,1,2048)||!integer(t.sampleEvery,1,t.steps)||t.steps%t.sampleEvery!==0||t.steps/t.sampleEvery>64)return bad("trajectory-record");
  if(!["allow-source","require-compact","require-projected"].includes(policy)||!exact(tol,keys)||!keys.every(k=>positive(tol[k]))||tol.minimumChartDenominator>=2)return bad("policy-or-tolerance");
  if(!arr(candidates)||candidates.length<1||candidates.length>8||!integer(budget,1,589824))return bad("candidate-count-or-budget");
  const ids=new Set();for(const c of candidates){if(!exact(c,["id","center","scale"])||!label(c.id)||ids.has(c.id)||!arr(c.center)||c.center.length!==n||!c.center.every(finite)||!positive(c.scale))return bad("candidate-domain");ids.add(c.id)}
  const legacyPlanned=36*t.steps*candidates.length,planned=12*t.steps*(1+2*candidates.length);
  if(planned>budget)return R("budget-exceeded",{code:"rhs-budget-preflight",requiredUpperBound:planned,maxRhsEvaluations:budget,actualRhsEvaluations:0,selected:null});
  const records=[],routes=new Map();let actual=0,sourceCoarse=null,sourceFine=null;
  function assess(id,kind,coarse,fine){
   const record={candidateId:id,route:kind,coarseStatus:coarse.status,fineStatus:fine.status,coarseCode:coarse.code??null,fineCode:fine.code??null,coarseRhsEvaluations:coarse.rhsEvaluations,fineRhsEvaluations:fine.rhsEvaluations};
   if(coarse.status!=="complete"||fine.status!=="complete")return {...record,eligible:false,reasons:["incomplete-route"],metrics:null,score:null};
   const a=coarse.checkpoints,b=fine.checkpoints;
   if(a.length!==b.length||a.some((x,i)=>x.step*2!==b[i].step||x.time!==b[i].time))return {...record,eligible:false,reasons:["checkpoint-alignment"],metrics:null,score:null};
   const d=fine.diagnostics,c=coarse.diagnostics,metrics={positionDifference:Math.max(...a.map((x,i)=>dist(x.position,b[i].position))),velocityDifference:Math.max(...a.map((x,i)=>dist(x.velocity,b[i].velocity))),specificEnergyDrift:Math.max(d.maxAcceptedSpecificEnergyDrift,c.maxAcceptedSpecificEnergyDrift),angularMomentumDrift:Math.max(d.maxAcceptedAngularMomentumDrift,c.maxAcceptedAngularMomentumDrift),sphereDefect:kind==="source"?null:Math.max(d.maxAcceptedSphereDefect,c.maxAcceptedSphereDefect),tangencyDefect:kind==="source"?null:Math.max(d.maxAcceptedTangencyDefect,c.maxAcceptedTangencyDefect),minimumChartDenominator:kind==="source"?null:Math.min(d.minAcceptedChartDenominator,c.minAcceptedChartDenominator)};
   if(Object.values(metrics).some(x=>x!==null&&!finite(x)))return {...record,eligible:false,reasons:["nonfinite-metric"],metrics:null,score:null};
   const reasons=[];
   if(policy==="require-compact"&&kind==="source"||policy==="require-projected"&&kind!=="projected")reasons.push("policy-excluded");
   for(const k of keys){if(metrics[k]===null)continue;if(k==="minimumChartDenominator"?metrics[k]<tol[k]:metrics[k]>tol[k])reasons.push("tolerance:"+k)}
   // Geometric criteria are gates, not weights in the physical numerical score.
   const ratios=keys.slice(0,4).map(k=>metrics[k]/tol[k]),score=Math.max(...ratios);
   if(!finite(score))reasons.push("nonfinite-score");
   routes.set(JSON.stringify([id,kind]),fine);
   return {...record,eligible:reasons.length===0,reasons,metrics,score:finite(score)?score:null};
  }
  for(let i=0;i<candidates.length;i++){
   const c=candidates[i],p={...t,coordinateCenter:c.center,scale:c.scale},f={...p,steps:2*t.steps,sampleEvery:2*t.sampleEvery};
   const backend=i===0?O.compareProjected:O.compactRoutes,keys=i===0?["source","compact","projected"]:["compact","projected"];
   const a=backend(scope,p);if(a.status!=="ok")return R(a.status,{code:"coarse-backend-rejected",candidateId:c.id,backend:a,actualRhsEvaluations:actual,selected:null});
   actual+=keys.reduce((s,k)=>s+a[k].rhsEvaluations,0);
   if(i===0)sourceCoarse=a.source;
   // Preserve the legacy source/compact comparison overflow guard even when source is reused.
   const overflow=(source,compact)=>source.checkpoints.slice(0,Math.min(source.checkpoints.length,compact.checkpoints.length)).some((x,j)=>!finite(dist(x.position,compact.checkpoints[j].position))||!finite(dist(x.velocity,compact.checkpoints[j].velocity)));
   if(i>0&&overflow(sourceCoarse,a.compact))return R("undefined",{code:"coarse-backend-rejected",candidateId:c.id,backend:bad("comparison-overflow","undefined"),actualRhsEvaluations:actual,selected:null});
   const b=backend(scope,f);if(b.status!=="ok")return R(b.status,{code:"fine-backend-rejected",candidateId:c.id,backend:b,actualRhsEvaluations:actual,selected:null});
   actual+=keys.reduce((s,k)=>s+b[k].rhsEvaluations,0);
   if(i===0){sourceFine=b.source;records.push(assess(null,"source",sourceCoarse,sourceFine));}
   else if(overflow(sourceFine,b.compact))return R("undefined",{code:"fine-backend-rejected",candidateId:c.id,backend:bad("comparison-overflow","undefined"),actualRhsEvaluations:actual,selected:null});
   records.push(assess(c.id,"compact",a.compact,b.compact),assess(c.id,"projected",a.projected,b.projected));
  }
  if(actual>planned)throw Error("rhs accounting invariant");
  const order={source:0,compact:1,projected:2},cmpId=(a,b)=>(a??"")<(b??"")?-1:(a??"")>(b??"")?1:0;
  const ranked=records.filter(r=>r.eligible).sort((a,b)=>a.score-b.score||order[a.route]-order[b.route]||cmpId(a.candidateId,b.candidateId)),best=ranked[0]??null;
  return R("ok",{scope,method:"bounded-coarse-fine-referential-selection",policy,tolerances:tol,coarseSteps:t.steps,fineSteps:2*t.steps,budget:{maxRhsEvaluations:budget,plannedUpperBound:planned,actualRhsEvaluations:actual,sourceRepeatedPerCandidate:false,sourceCoarseRhsEvaluations:sourceCoarse.rhsEvaluations,sourceFineRhsEvaluations:sourceFine.rhsEvaluations,legacyPlannedUpperBound:legacyPlanned,avoidedSourceRhsEvaluations:(candidates.length-1)*(sourceCoarse.rhsEvaluations+sourceFine.rhsEvaluations)},statusDetail:best?"selected":"no-eligible-route",records,rankedEligible:ranked.map(r=>({candidateId:r.candidateId,route:r.route,score:r.score})),selected:best?{candidateId:best.candidateId,route:best.route,score:best.score,referential:best.candidateId===null?null:candidates.find(c=>c.id===best.candidateId),fineResult:routes.get(JSON.stringify([best.candidateId,best.route]))}:null,limitations:{certifiedErrorBounds:false,convergenceOrderEstablished:false,globalOptimalReferential:false,inFlightChartSwitching:false,continuousCollisionClearanceCertified:false,physicalValidation:false,performanceAdvantageEstablished:false}});
 }
 return Object.freeze({select});
}
export {createSelection};
export const {select}=createSelection(K,O);
