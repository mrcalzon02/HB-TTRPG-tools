import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-pair-ensemble.mjs';
import * as E from '../tools/q-plane/particle-pair-evolution.mjs';
function verify(K,M,E,Factory){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),body=(species,positionAngstrom,momentumEVPerC)=>({species,positionAngstrom,momentumEVPerC}),base=(a,b)=>({reference:body(a,[0,0,0],[0,0,0]),transit:body(b,[1,0.25,0],[-1e7,0,0])});
 const evo={interaction:"zbl-repulsion",durationFs:2,steps:256,sampleEvery:16,normal:[0,1,0],minimumHeadingCosine:0.99},limits={maxPairForceEvaluations:100000,maxRoutePositionDifferenceAngstrom:1e-9,maxRouteMomentumDifferenceEVPerC:0.01};
 const request=(samples,over={})=>({samples,evolution:evo,limits,policy:"require-all",...over});
 function shifted(a,dx,dy=0){return {...a,reference:{...a.reference,positionAngstrom:a.reference.positionAngstrom.map((x,i)=>x+(i===0?dx:i===1?dy:0))},transit:{...a.transit,positionAngstrom:a.transit.positionAngstrom.map((x,i)=>x+(i===0?dx:i===1?dy:0))}}}
 let fixtures=0,metrics=[];
 for(const [A,B] of [["Cu63","Cu63"],["Cu63","Cu65"],["Cu65","Cu63"]]){
  const p=base(A,B),common=[-0.25,0,0.25].map((x,i)=>({id:"s"+i,weight:i+1,...shifted(p,x,x)})),differential=[-0.05,0,0.05].map((x,i)=>({id:"s"+i,weight:i+1,reference:{...p.reference,positionAngstrom:[0,-x,0],momentumEVPerC:[i*10000,0,0]},transit:{...p.transit,positionAngstrom:[1,0.25+x,0],momentumEVPerC:[-1e7-i*10000,0,0]}}));
  for(const [kind,atoms] of [["common",common],["differential",differential]]){
   fixtures++;const h=M.inspect(request(atoms));check("ensemble selected",h.status==="ok"&&h.statusDetail==="selected"&&h.weight.accepted===6&&h.weight.failed===0);
   check("budget accounting",h.budget.actualPairForceEvaluations===3*2*(evo.steps+1)&&h.budget.initialPairEvaluations===3);
   check("joint covariance identity",h.initial.maxAbsoluteCovarianceIdentityResidual<1e-12&&h.conditionalEndpoint.maxAbsoluteCovarianceIdentityResidual<1e-12);
   check("correlation retained",kind==="common"?h.initial.joint.covariance[0][0]>0&&h.initial.relativePosition.covariance[0][0]===0&&h.conditionalEndpoint.relativePosition.covariance[1][1]<1e-24:h.initial.relativePosition.covariance[1][1]>0&&h.initial.joint.covariance[1][7]<0&&h.conditionalEndpoint.relativePosition.covariance[1][1]>0);
   const rev=M.inspect(request(atoms.map(a=>({...a,reference:a.transit,transit:a.reference}))));
   check("role exchange probabilities",rev.weight.accepted===h.weight.accepted&&rev.conditionalObservables.heading.adherentWeight===h.conditionalObservables.heading.adherentWeight);
   check("role exchange moments",h.conditionalEndpoint.relativePosition.mean.every((v,i)=>near(v,-rev.conditionalEndpoint.relativePosition.mean[i]))&&h.conditionalEndpoint.relativePosition.covariance.every((r,i)=>r.every((v,j)=>near(v,rev.conditionalEndpoint.relativePosition.covariance[i][j]))));
   check("role exchange energy and delta",near(h.conditionalObservables.mean[0],-rev.conditionalObservables.mean[0])&&near(h.conditionalObservables.mean[1],rev.conditionalObservables.mean[2])&&near(h.conditionalObservables.mean[2],rev.conditionalObservables.mean[1]));
   check("independent endpoint agreement",h.records.every((r,i)=>eq(r.endpoint,E.integrate({...evo,reference:atoms[i].reference,transit:atoms[i].transit}).direct.final)));
   if(A==="Cu63"&&B==="Cu63")metrics.push({kind,initialReferenceYVariance:h.initial.joint.covariance[1][1],initialCrossYCovariance:h.initial.joint.covariance[1][7],initialRelativeYVariance:h.initial.relativePosition.covariance[1][1],finalRelativeYVariance:h.conditionalEndpoint.relativePosition.covariance[1][1],deltaMean:h.conditionalObservables.mean[0],deltaVariance:h.conditionalObservables.covariance[0][0],referenceKineticMean:h.conditionalObservables.mean[1],transitKineticMean:h.conditionalObservables.mean[2]});
  }
 }
 const p=base("Cu63","Cu63"),ok={id:"ok",weight:3,...p},badAtom={id:"bad",weight:2,...p,transit:{...p.transit,positionAngstrom:[0,0,0]}};
 const strict=M.inspect(request([ok,badAtom]));check("failed weight retained",strict.weight.total===5&&strict.weight.accepted===3&&strict.weight.failed===2&&strict.selected===null&&strict.records[1].status==="rejected"&&strict.conditionalEndpoint.weight===3);
 const cond=M.inspect(request([ok,badAtom],{policy:"allow-conditional"}));check("explicit conditional selection",cond.selected.semantics==="conditional-on-accepted-supplied-atoms"&&cond.weight.acceptedFraction===0.6&&cond.conditionalEndpoint.weight===3);
 check("all rejected no selection",M.inspect(request([badAtom],{policy:"allow-conditional"})).selected===null);
 const zero={...ok,id:"zero",transit:{...ok.transit,momentumEVPerC:[0,0,0]}},z=M.inspect(request([zero],{evolution:{...evo,durationFs:0.1}}));check("undefined heading mass retained",z.selected!==null&&z.conditionalObservables.heading.undefinedWeight===3&&z.conditionalObservables.heading.meanCosine===null);
 const gate=M.inspect(request([ok],{limits:{...limits,maxRoutePositionDifferenceAngstrom:1e-30}}));check("route disagreement rejected",gate.selected===null&&gate.records[0].reason==="route-agreement-gate"&&gate.weight.failed===3);
 check("mixed species rejected",M.inspect(request([ok,{...ok,id:"iso",transit:{...ok.transit,species:"Cu65"}}])).code==="mixed-species-ensemble");
 check("duplicate ids rejected",M.inspect(request([ok,ok])).code==="sample-domain");
 let calls=0;const I=Factory(K,{integrate:x=>{calls++;return E.integrate(x)}});const pre=I.inspect(request([ok],{limits:{...limits,maxPairForceEvaluations:513}}));check("preflight no dispatch",pre.status==="budget-exceeded"&&pre.actualPairForceEvaluations===0&&calls===0);
 check("deterministic",eq(strict,M.inspect(request([ok,badAtom]))));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,failedWeight:cond.weight};
}
console.log(JSON.stringify(verify(K,M,E,M.createPairEnsemble)));
