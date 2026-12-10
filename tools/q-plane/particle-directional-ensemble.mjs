// P02g finite directional transition uncertainty and explicit missing mass.
import * as K from './kernel.mjs';
import * as T from './particle-entry-transition.mjs';
function createDirectionalEnsemble(K,T){
 const {exact,integer,label,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),pos=x=>finite(x)&&x>0,norm=v=>Math.hypot(...v),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),sub=(a,b)=>a.map((x,i)=>x-b[i]),scale=(a,k)=>a.map(x=>x*k),vec=v=>Array.isArray(v)&&v.length===3&&v.every(x=>finite(x)&&Math.abs(x)<=1e12),sum=a=>a.reduce((s,x)=>s+x,0),clamp=x=>Math.max(0,Math.min(1,x));
 function moments(values,w){
  const total=sum(w),origin=values[0],mean=origin.map((x,i)=>x+sum(values.map((v,j)=>w[j]*(v[i]-x)))/total),d=values.map(v=>sub(v,mean)),covariance=mean.map((_,i)=>mean.map((_,j)=>sum(d.map((v,k)=>w[k]*v[i]*v[j]))/total));
  if(![...mean,...covariance.flat()].every(finite))throw Error("moment-overflow");
  return {weight:total,mean,covariance};
 }
 function directions(atoms,extract,tolerance){
  const a=atoms.map(x=>({weight:x.weight,v:extract(x)})).filter(x=>x.v!==null),weight=sum(a.map(x=>x.weight)),total=sum(atoms.map(x=>x.weight));
  if(!weight)return {definedWeight:0,undefinedWeight:total,meanVector:null,resultantLength:null,meanDirection:null,status:"no-resolved-directions",secondMoment:null,covariance:null};
  const m=moments(a.map(x=>x.v),a.map(x=>x.weight)),r=norm(m.mean),secondMoment=m.mean.map((x,i)=>m.mean.map((y,j)=>m.covariance[i][j]+x*y));
  return {definedWeight:weight,undefinedWeight:total-weight,meanVector:m.mean,resultantLength:clamp(r),meanDirection:r>tolerance?scale(m.mean,1/r):null,status:r>tolerance?"resolved-resultant":"unresolved-resultant",secondMoment,covariance:m.covariance};
 }
 function inspect(input){
  if(!exact(input,["samples","evolution","limits","policy"])||!Array.isArray(input.samples)||input.samples.length<1||input.samples.length>64||!["require-all","allow-conditional"].includes(input.policy))return bad("ensemble-record");
  const {samples,evolution:e,limits:l}=input;
  if(!exact(e,["interaction","durationFs","steps","sampleEvery","normal","minimumHeadingCosine"])||!["point-coulomb","zbl-repulsion"].includes(e.interaction)||!pos(e.durationFs)||!integer(e.steps,1,4096)||!integer(e.sampleEvery,1,e.steps)||e.steps%e.sampleEvery||e.steps/e.sampleEvery>64||!vec(e.normal)||Math.abs(norm(e.normal)-1)>1e-12||!pos(e.minimumHeadingCosine)||e.minimumHeadingCosine>1)return bad("evolution-domain");
  if(!exact(l,["maxForceEvaluations","maxRoutePositionDifferenceAngstrom","maxRouteMomentumDifferenceEVPerC","minimumRelativeMomentumEVPerC","directionTolerance","resultantTolerance"])||!integer(l.maxForceEvaluations,1,524416)||![l.maxRoutePositionDifferenceAngstrom,l.maxRouteMomentumDifferenceEVPerC].every(pos)||!finite(l.minimumRelativeMomentumEVPerC)||l.minimumRelativeMomentumEVPerC<0||![l.directionTolerance,l.resultantTolerance].every(x=>finite(x)&&x>=0&&x<=0.01))return bad("limits");
  const ids=new Set(),body=b=>exact(b,["species","positionAngstrom","momentumEVPerC"])&&label(b.species)&&vec(b.positionAngstrom)&&vec(b.momentumEVPerC);
  for(const a of samples){if(!exact(a,["id","weight","reference","transit"])||!label(a.id)||ids.has(a.id)||!integer(a.weight,1,1000000)||!body(a.reference)||!body(a.transit))return bad("sample-domain");ids.add(a.id);if(a.reference.species!==samples[0].reference.species||a.transit.species!==samples[0].transit.species)return bad("mixed-species-ensemble");}
  const total=sum(samples.map(x=>x.weight)),planned=samples.length*2*(e.steps+1);
  if(planned>l.maxForceEvaluations)return R("budget-exceeded",{code:"force-budget-preflight",requiredUpperBound:planned,actualForceEvaluations:0,selected:null});
  let actual=0;const records=[],accepted=[];
  for(const a of samples){
   const h=T.inspect({evolution:{...e,reference:a.reference,transit:a.transit},minimumRelativeMomentumEVPerC:l.minimumRelativeMomentumEVPerC,directionTolerance:l.directionTolerance,maxForceEvaluations:2*(e.steps+1)});
   if(h.status!=="ok"){records.push({id:a.id,weight:a.weight,status:"rejected",reason:h.code??h.status,backend:h,forceEvaluations:0});continue}
   actual+=h.budget.actualForceEvaluations;const d=h.direct,r=h.reduced,record={id:a.id,weight:a.weight,forceEvaluations:h.budget.actualForceEvaluations,directStatus:d.status,reducedStatus:r.status,directStop:d.stop,reducedStop:r.stop};
   if(!d.final||!r.final){records.push({...record,status:"incomplete",reason:"route-incomplete"});continue}
   const m=h.evolution.comparison.matched,dp=Math.max(...m.flatMap(x=>[x.referencePositionDifferenceAngstrom,x.transitPositionDifferenceAngstrom,x.relativePositionDifferenceAngstrom])),dw=Math.max(...m.flatMap(x=>[x.referenceMomentumDifferenceEVPerC,x.transitMomentumDifferenceEVPerC]));
   if(![dp,dw].every(finite)||dp>l.maxRoutePositionDifferenceAngstrom||dw>l.maxRouteMomentumDifferenceEVPerC){records.push({...record,status:"rejected",reason:"route-agreement-gate",routeAgreement:{positionAngstrom:dp,momentumEVPerC:dw}});continue}
   const f=d.final,atom={id:a.id,weight:a.weight,axes:h.initial.axes,initialHeading:h.initial.axes?.longitudinal??null,finalHeading:f.entry.forward.unitVector,localFinalHeading:f.entry.forward.localDirection,turn:f.turn,interactionResidual:f.interactionResidual,impulse:f.impulse,energyChange:f.energyChange};
   accepted.push(atom);records.push({...record,status:"accepted",routeAgreement:{positionAngstrom:dp,momentumEVPerC:dw},atom});
  }
  if(actual>planned)throw Error("force accounting");
  const acceptedWeight=sum(accepted.map(a=>a.weight)),failed=total-acceptedWeight,eligible=acceptedWeight>0&&(input.policy==="allow-conditional"||failed===0);
  let summary=null;
  if(acceptedWeight){
   const local=accepted.filter(a=>a.axes!==null),turns=accepted.filter(a=>a.turn!==null),turnWeight=sum(turns.map(a=>a.weight)),reversalWeight=sum(turns.filter(a=>a.turn.directionalClass==="reversed-longitudinal").map(a=>a.weight));
   const labOrder=["residualXAngstrom","residualYAngstrom","residualZAngstrom","relativeImpulseXEVPerC","relativeImpulseYEVPerC","relativeImpulseZEVPerC","referenceKineticChangeEV","transitKineticChangeEV","potentialChangeEV"];
   const localOrder=["longitudinalResidualAngstrom","normalResidualAngstrom","binormalResidualAngstrom","transverseResidualAngstrom"];
   summary={lab:{order:labOrder,...moments(accepted.map(a=>[...a.interactionResidual.vector,...a.impulse.relativeEVPerC,a.energyChange.referenceEV,a.energyChange.transitEV,a.energyChange.potentialEV]),accepted.map(a=>a.weight))},incidentBasis:local.length?{order:localOrder,...moments(local.map(a=>[a.interactionResidual.longitudinal,a.interactionResidual.normal,a.interactionResidual.binormal,a.interactionResidual.transverseMagnitude]),local.map(a=>a.weight)),undefinedWeight:acceptedWeight-sum(local.map(a=>a.weight))}:null,incidentBasisUndefinedWeight:acceptedWeight-sum(local.map(a=>a.weight)),incoming:directions(accepted,a=>a.initialHeading,l.resultantTolerance),outgoing:directions(accepted,a=>a.finalHeading,l.resultantTolerance),outgoingInIndividualIncidentBases:directions(accepted,a=>a.localFinalHeading,l.resultantTolerance),turn:{definedWeight:turnWeight,undefinedWeight:acceptedWeight-turnWeight,reversalWeight,reversalFractionAmongDefined:turnWeight?reversalWeight/turnWeight:null,meanAngleRadians:turnWeight?sum(turns.map(a=>a.weight*a.turn.angleRadians))/turnWeight:null,meanCosine:turnWeight?sum(turns.map(a=>a.weight*a.turn.cosine))/turnWeight:null,rotationAxis:directions(turns,a=>a.turn.axis,l.resultantTolerance)}};
  }
  return R("ok",{method:"weighted-finite-directional-transition-ensemble",policy:input.policy,statusDetail:eligible?"selected":"no-eligible-ensemble",weight:{total,accepted:acceptedWeight,failed,acceptedFraction:acceptedWeight/total},budget:{plannedForceEvaluations:planned,actualForceEvaluations:actual,initialPairEvaluations:samples.length,limit:l.maxForceEvaluations},conditionalSummary:summary,selected:eligible?{semantics:failed?"conditional-on-accepted-supplied-atoms":"all-supplied-atoms",summary}:null,records,limitations:{finiteSuppliedEnsembleOnly:true,labDirectionsInCommonDeclaredAxes:true,individualIncidentBasisStatisticsNotCommonLabVectors:true,meanDirectionNotMostLikelyDirection:true,physicalProbabilityInferred:false,continuousUncertaintyCertified:false,routeAgreementIndependentPhysics:false,originalQCoherenceReplaced:false,physicalValidation:false}});
 }
 // Pure helper for sensor and directional aggregation tests; input vector domain explicit.
 function summarizeDirections(input){
  if(!exact(input,["samples","resultantTolerance"])||!Array.isArray(input.samples)||input.samples.length<1||input.samples.length>64||!finite(input.resultantTolerance)||input.resultantTolerance<0||input.resultantTolerance>0.01)return bad("direction-record");
  for(const a of input.samples)if(!exact(a,["weight","direction"])||!integer(a.weight,1,1000000)||a.direction!==null&&(!vec(a.direction)||Math.abs(norm(a.direction)-1)>1e-12))return bad("direction-domain");
  return R("ok",{...directions(input.samples,a=>a.direction===null?null:scale(a.direction,1/norm(a.direction)),input.resultantTolerance),semantics:"finite-unit-vector-moments"});
 }
 return Object.freeze({inspect,summarizeDirections});
}
export {createDirectionalEnsemble};
export const {inspect,summarizeDirections}=createDirectionalEnsemble(K,T);
