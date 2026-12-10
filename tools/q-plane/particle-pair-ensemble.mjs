// P02c weighted finite reciprocal interaction ensemble.
import * as K from './kernel.mjs';
import * as E from './particle-pair-evolution.mjs';
function createPairEnsemble(K,E){
 const {exact,integer,label,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,vec=x=>Array.isArray(x)&&x.length===3&&x.every(v=>finite(v)&&Math.abs(v)<=1e12),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=x=>Math.hypot(...x),minus=(a,b)=>a.map((x,i)=>x-b[i]),matrix=(n,f)=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>f(i,j)));
 function moments(values,weights){
  const total=weights.reduce((a,b)=>a+b,0),origin=values[0],mean=origin.map((x,i)=>x+values.reduce((s,v,j)=>s+weights[j]*(v[i]-x),0)/total),delta=values.map(v=>minus(v,mean)),covariance=matrix(mean.length,(i,j)=>delta.reduce((s,v,k)=>s+weights[k]*v[i]*v[j],0)/total);
  if(![...mean,...covariance.flat()].every(finite))throw Error("ensemble-moment-overflow");
  return {mean,covariance};
 }
 const state=f=>[...f.reference.positionAngstrom,...f.reference.momentumEVPerC,...f.transit.positionAngstrom,...f.transit.momentumEVPerC],initialState=a=>[...a.reference.positionAngstrom,...a.reference.momentumEVPerC,...a.transit.positionAngstrom,...a.transit.momentumEVPerC],relativeInput=a=>minus(a.transit.positionAngstrom,a.reference.positionAngstrom);
 function summary(atoms,initial){
  const weights=atoms.map(a=>a.weight),joint=moments(atoms.map(a=>initial?initialState(a):state(a.endpoint)),weights),relativePosition=moments(atoms.map(a=>initial?relativeInput(a):a.endpoint.relative.positionAngstrom),weights);
  // Compare direct centered relative samples with covariance block identity.
  const covarianceFromJoint=matrix(3,(i,j)=>joint.covariance[6+i][6+j]+joint.covariance[i][j]-joint.covariance[6+i][j]-joint.covariance[i][6+j]),maxAbsoluteCovarianceIdentityResidual=Math.max(...relativePosition.covariance.flatMap((row,i)=>row.map((v,j)=>Math.abs(v-covarianceFromJoint[i][j]))));
  return {weight:weights.reduce((a,b)=>a+b,0),joint,relativePosition,relativePositionCovarianceFromJoint:covarianceFromJoint,maxAbsoluteCovarianceIdentityResidual};
 }
 function inspect(input){
  if(!exact(input,["samples","evolution","limits","policy"])||!Array.isArray(input.samples)||input.samples.length<1||input.samples.length>64||!["require-all","allow-conditional"].includes(input.policy))return bad("ensemble-record");
  const {samples,evolution:e,limits:l}=input;
  if(!exact(e,["interaction","durationFs","steps","sampleEvery","normal","minimumHeadingCosine"])||!["point-coulomb","zbl-repulsion"].includes(e.interaction)||!positive(e.durationFs)||!integer(e.steps,1,4096)||!integer(e.sampleEvery,1,e.steps)||e.steps%e.sampleEvery||e.steps/e.sampleEvery>64||!vec(e.normal)||Math.abs(norm(e.normal)-1)>1e-12||!positive(e.minimumHeadingCosine)||e.minimumHeadingCosine>1)return bad("evolution-domain");
  if(!exact(l,["maxPairForceEvaluations","maxRoutePositionDifferenceAngstrom","maxRouteMomentumDifferenceEVPerC"])||!integer(l.maxPairForceEvaluations,1,524416)||!positive(l.maxRoutePositionDifferenceAngstrom)||!positive(l.maxRouteMomentumDifferenceEVPerC))return bad("limits");
  const ids=new Set(),body=b=>exact(b,["species","positionAngstrom","momentumEVPerC"])&&label(b.species)&&vec(b.positionAngstrom)&&vec(b.momentumEVPerC);
  for(const a of samples){if(!exact(a,["id","weight","reference","transit"])||!label(a.id)||ids.has(a.id)||!integer(a.weight,1,1000000)||!body(a.reference)||!body(a.transit))return bad("sample-domain");ids.add(a.id);if(a.reference.species!==samples[0].reference.species||a.transit.species!==samples[0].transit.species)return bad("mixed-species-ensemble");}
  const totalWeight=samples.reduce((s,a)=>s+a.weight,0),planned=samples.length*2*(e.steps+1);
  if(planned>l.maxPairForceEvaluations)return R("budget-exceeded",{code:"pair-force-budget-preflight",requiredUpperBound:planned,actualPairForceEvaluations:0,selected:null});
  const records=[],accepted=[];let actual=0,initialPairCalls=0,acceptedWeight=0;
  for(const a of samples){
   initialPairCalls++;const h=E.integrate({...e,reference:a.reference,transit:a.transit});
   if(h.status!=="ok"){records.push({id:a.id,weight:a.weight,status:"rejected",reason:h.code??h.status,backend:h,forceEvaluations:0});continue}
   const d=h.direct,r=h.reduced,count=d.forceEvaluations+r.forceEvaluations;actual+=count;
   const record={id:a.id,weight:a.weight,forceEvaluations:count,directStatus:d.status,reducedStatus:r.status,directStop:d.stop,reducedStop:r.stop,diagnostics:d.diagnostics};
   if(!d.final||!r.final){records.push({...record,status:"incomplete",reason:"route-incomplete"});continue}
   const maxPosition=Math.max(...h.comparison.matched.flatMap(x=>[x.referencePositionDifferenceAngstrom,x.transitPositionDifferenceAngstrom,x.relativePositionDifferenceAngstrom])),maxMomentum=Math.max(...h.comparison.matched.flatMap(x=>[x.referenceMomentumDifferenceEVPerC,x.transitMomentumDifferenceEVPerC])),routeAgreement={maxPositionDifferenceAngstrom:maxPosition,maxMomentumDifferenceEVPerC:maxMomentum};
   if(![maxPosition,maxMomentum].every(finite)||maxPosition>l.maxRoutePositionDifferenceAngstrom||maxMomentum>l.maxRouteMomentumDifferenceEVPerC){records.push({...record,status:"rejected",reason:"route-agreement-gate",routeAgreement});continue}
   acceptedWeight+=a.weight;accepted.push({...a,endpoint:d.final});records.push({...record,status:"accepted",routeAgreement,endpoint:d.final});
  }
  if(actual>planned)throw Error("pair force accounting invariant");
  const failedWeight=totalWeight-acceptedWeight,eligible=accepted.length>0&&(input.policy==="allow-conditional"||failedWeight===0);
  const initial=summary(samples,true);
  const conditional=accepted.length?summary(accepted,false):null;
  const acceptedInitial=accepted.length?summary(accepted,true):null;
  let observables=null;
  if(accepted.length){
   const weights=accepted.map(a=>a.weight),data=accepted.map(a=>[a.endpoint.relative.signedDeltaTransitRelativeToReferenceAngstrom,a.endpoint.reference.kineticEV,a.endpoint.transit.kineticEV,a.endpoint.relative.separationAngstrom,...a.endpoint.relative.momentumEVPerC]),m=moments(data,weights);
   let headingWeight=0,adherentWeight=0,headingSum=0;
   for(const a of accepted){const r=a.endpoint.relative;if(r.headingCosine!==null){headingWeight+=a.weight;headingSum+=a.weight*r.headingCosine;if(r.adherent===true)adherentWeight+=a.weight}}
   observables={order:["relativeSignedDeltaAngstrom","referenceKineticEV","transitKineticEV","separationAngstrom","relativeMomentumXEVPerC","relativeMomentumYEVPerC","relativeMomentumZEVPerC"],...m,heading:{definedWeight:headingWeight,undefinedWeight:acceptedWeight-headingWeight,adherentWeight,meanCosine:headingWeight?headingSum/headingWeight:null,adherentFractionAmongDefined:headingWeight?adherentWeight/headingWeight:null}};
  }
  return R("ok",{method:"weighted-finite-reciprocal-pair-ensemble",policy:input.policy,species:{reference:samples[0].reference.species,transit:samples[0].transit.species},statusDetail:eligible?"selected":"no-eligible-ensemble",weight:{total:totalWeight,accepted:acceptedWeight,failed:failedWeight,acceptedFraction:acceptedWeight/totalWeight},budget:{plannedPairForceEvaluations:planned,actualPairForceEvaluations:actual,initialPairEvaluations:initialPairCalls,limit:l.maxPairForceEvaluations},jointOrder:["referenceX","referenceY","referenceZ","referencePx","referencePy","referencePz","transitX","transitY","transitZ","transitPx","transitPy","transitPz"],initial,acceptedInitial,conditionalEndpoint:conditional,conditionalObservables:observables,selected:eligible?{semantics:failedWeight?"conditional-on-accepted-supplied-atoms":"all-supplied-atoms",endpoint:conditional,observables}:null,records,limitations:{finiteSuppliedEnsembleOnly:true,certifiedPhysicalErrorBounds:false,continuousTrajectoryEnclosure:false,populationProbabilityInferred:false,routeAgreementIndependentPhysics:false,unobservedOutcomeMassImputed:false,physicalValidation:false}});
 }
 return Object.freeze({inspect});
}
export {createPairEnsemble};
export const {inspect}=createPairEnsemble(K,E);
