import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-geometry-comparison.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),body=(species,positionAngstrom,momentumEVPerC)=>({species,positionAngstrom,momentumEVPerC});
 const input=(a,b,offset,steps=512)=>({evolution:{reference:body(a,[0,0,0],[0,0,0]),transit:body(b,[1,offset,0],[-1e7,0,0]),interaction:"zbl-repulsion",durationFs:4,steps,sampleEvery:steps/32,normal:[0,1,0],minimumHeadingCosine:0.99},orientation:{id:"lab",frame:"inertial",xAxis:[1,0,0],zAxis:[0,0,1]},poleTolerance:1e-10,minimumRelativeSpeedMPerS:0,turningIterations:40,maxForceEvaluations:2*(steps+1)});
 let fixtures=0;const metrics=[];
 for(const [a,b] of [["Cu63","Cu63"],["Cu63","Cu65"],["Cu65","Cu63"]])for(const offset of [0,0.125,0.25,0.5])for(const steps of [512,1024]){
  fixtures++;const p=input(a,b,offset,steps),h=M.inspect(p),r=M.inspect({...p,evolution:{...p.evolution,reference:p.evolution.transit,transit:p.evolution.reference}});
  check("complete evolution",h.status==="ok"&&h.observed.status==="complete"&&h.reduced.status==="complete");
  check("linear impact baseline",near(h.entry.linearGeometry.impactMagnitudeAngstrom,offset));
  check("effective turning bracket",h.turning.status==="numerically-bracketed"&&h.turning.effectiveEnergyResidualEV[0]>=0&&h.turning.effectiveEnergyResidualEV[1]<=0&&h.turning.radiusIntervalAngstrom[1]-h.turning.radiusIntervalAngstrom[0]<1e-10);
  check("observed inward outward transition",h.observed.observedRadialTurn!==null);
  check("turning agreement",Math.abs(h.comparison.observedMinusPredictedTurningAngstrom)<1e-4);
  check("repulsive departure from linear",h.comparison.observedMinusLinearImpactAngstrom>0);
  check("direct reduced agreement",h.comparison.directReducedMinimumDifferenceAngstrom<1e-11);
  check("reciprocal invariance",near(h.observed.minimumAcceptedSeparationAngstrom,r.observed.minimumAcceptedSeparationAngstrom)&&near(h.turning.radiusIntervalAngstrom[0],r.turning.radiusIntervalAngstrom[0])&&near(h.observed.referenceKineticChangeEV,r.observed.transitKineticChangeEV));
  check("bounded evaluation counts",h.budget.actualForceEvaluations===p.maxForceEvaluations&&h.budget.potentialEvaluations<=h.budget.potentialEvaluationUpperBound);
  check("energy accounting",Math.abs(h.observed.referenceKineticChangeEV+h.observed.transitKineticChangeEV+h.observed.potentialChangeEV)<0.1);
  if(a==="Cu63"&&b==="Cu63"&&steps===1024)metrics.push({offset,observed:h.observed.minimumAcceptedSeparationAngstrom,turning:h.turning.radiusIntervalAngstrom,delta:h.observed.relativeDeltaMaxAngstrom,angleRadians:h.observed.finalDirectionChangeRadians,referenceKineticChangeEV:h.observed.referenceKineticChangeEV});
 }
 const p=input("Cu63","Cu63",0.25),short=M.inspect({...p,evolution:{...p.evolution,durationFs:0.1}});check("unobserved turn not claimed",short.observed.observedRadialTurn===null&&short.comparison.observedMinusPredictedTurningAngstrom===null&&short.turning.status==="numerically-bracketed");
 const rec=M.inspect({...p,evolution:{...p.evolution,transit:{...p.evolution.transit,momentumEVPerC:[1e7,0,0]}}});check("receding no future turning estimate",rec.turning.reason==="initial-relative-motion-not-inward");
 const attractive=M.inspect({...p,evolution:{...p.evolution,reference:body("proton",[0,0,0],[0,0,0]),transit:body("electron",[1,0.25,0],[-1000,0,0]),interaction:"point-coulomb",durationFs:0.01}});check("attractive turning model not assumed",attractive.status==="ok"&&attractive.turning.reason==="repulsive-model-required");
 const budget=M.inspect({...p,maxForceEvaluations:p.maxForceEvaluations-1});check("preflight",budget.status==="budget-exceeded"&&budget.actualForceEvaluations===0);
 check("unsupported photon retained",M.inspect({...p,evolution:{...p.evolution,transit:{...p.evolution.transit,species:"gamma"}}}).code==="evolution-backend-rejected");
 check("determinism",JSON.stringify(M.inspect(p))===JSON.stringify(M.inspect(p)));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics};
}
console.log(JSON.stringify(verify(K,M)));
