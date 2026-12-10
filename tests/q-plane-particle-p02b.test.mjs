import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-pair-evolution.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),neg=a=>a.map(x=>-x),near=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),body=(species,positionAngstrom,momentumEVPerC)=>({species,positionAngstrom,momentumEVPerC});
 const input=(a,b,steps=512)=>({reference:body(a,[0,0,0],[0,0,0]),transit:body(b,[1,0.25,0],[-1e7,0,0]),interaction:"zbl-repulsion",durationFs:2,steps,sampleEvery:steps/16,normal:[0,1,0],minimumHeadingCosine:0.99});
 let fixtures=0,metrics=[];
 for(const [a,b] of [["Cu63","Cu63"],["Cu63","Cu65"],["Cu65","Cu63"]])for(const steps of [256,512,1024]){
  fixtures++;const p=input(a,b,steps),h=M.integrate(p),rev=M.integrate({...p,reference:p.transit,transit:p.reference}),d=h.direct,r=h.reduced;
  check("complete reciprocal routes",h.status==="ok"&&d.status==="complete"&&r.status==="complete"&&rev.direct.status==="complete");
  check("force budget",d.forceEvaluations===steps+1&&r.forceEvaluations===steps+1);
  check("independent relative equation agreement",h.comparison.matched.every(x=>x.relativePositionDifferenceAngstrom<1e-10&&x.referencePositionDifferenceAngstrom<1e-10&&x.transitMomentumDifferenceEVPerC<1e-3));
  check("exchange trajectory agreement",d.checkpoints.every((x,i)=>dist(x.reference.positionAngstrom,rev.direct.checkpoints[i].transit.positionAngstrom)<1e-12&&dist(x.transit.momentumEVPerC,rev.direct.checkpoints[i].reference.momentumEVPerC)<1e-5));
  check("reference exchange signed Delta",d.checkpoints.every((x,i)=>near(x.relative.signedDeltaTransitRelativeToReferenceAngstrom,-rev.direct.checkpoints[i].relative.signedDeltaTransitRelativeToReferenceAngstrom)&&near(x.relative.headingCosine,rev.direct.checkpoints[i].relative.headingCosine)));
  check("center of mass and momentum",d.diagnostics.maxAcceptedCenterOfMassDeviationAngstrom<1e-11&&d.diagnostics.maxAcceptedTotalMomentumDriftEVPerC<1e-5);
  check("relative angular momentum",d.diagnostics.maxAcceptedRelativeAngularMomentumDriftAngstromEVPerC<1e-5);
  check("both atoms move",dist(d.final.reference.positionAngstrom,p.reference.positionAngstrom)>1e-3&&dist(d.final.transit.positionAngstrom,p.transit.positionAngstrom)>1e-3);
  check("energy accuracy",d.diagnostics.maxAcceptedEnergyDriftEV<1&&r.diagnostics.maxAcceptedEnergyDriftEV<1);
  check("Q diagnostics reciprocal",d.checkpoints.every(x=>near(x.relative.signedDeltaTransitRelativeToReferenceAngstrom,x.transit.signedLabDisplacementAngstrom-x.reference.signedLabDisplacementAngstrom)&&x.relative.signedDeltaReferenceRelativeToTransitAngstrom===-x.relative.signedDeltaTransitRelativeToReferenceAngstrom));
  check("entry reciprocal",near(h.initial.entry.approachCosine,rev.initial.entry.approachCosine));
  if(a==="Cu63"&&b==="Cu63")metrics.push({steps,minSeparation:d.diagnostics.minAcceptedSeparationAngstrom,maxDelta:d.diagnostics.maxAcceptedAbsoluteRelativeDeltaAngstrom,energyDrift:d.diagnostics.maxAcceptedEnergyDriftEV,initialReferenceKinetic:d.checkpoints[0].reference.kineticEV,finalReferenceKinetic:d.final.reference.kineticEV,finalTransitKinetic:d.final.transit.kineticEV,finalReferencePosition:d.final.reference.positionAngstrom,finalTransitPosition:d.final.transit.positionAngstrom,relativeAgreement:Math.max(...h.comparison.matched.map(x=>x.relativePositionDifferenceAngstrom)),minHeadingCosine:d.diagnostics.minAcceptedHeadingCosine});
 }
 const p=input("Cu63","Cu63"),h=M.integrate(p),f=h.direct.final;
 const translated=M.integrate({...p,reference:{...p.reference,positionAngstrom:[2,3,4]},transit:{...p.transit,positionAngstrom:[3,3.25,4]}});check("common position translation",translated.direct.status==="complete"&&translated.direct.checkpoints.every((x,i)=>dist(x.relative.positionAngstrom,h.direct.checkpoints[i].relative.positionAngstrom)<1e-11));
 const reversed=M.integrate({...p,reference:body("Cu63",f.reference.positionAngstrom,neg(f.reference.momentumEVPerC)),transit:body("Cu63",f.transit.positionAngstrom,neg(f.transit.momentumEVPerC)),normal:[0,0,1]});check("reversible integration",reversed.direct.status==="complete"&&dist(reversed.direct.final.reference.positionAngstrom,p.reference.positionAngstrom)<1e-11&&dist(reversed.direct.final.transit.momentumEVPerC,neg(p.transit.momentumEVPerC))<1e-4);
 const proton={...input("proton","alpha"),reference:body("proton",[0,0,0],[0,0,0]),transit:body("alpha",[3,1,0],[-1e6,0,0]),interaction:"point-coulomb",durationFs:0.1};
 const charged=M.integrate(proton);check("charged pair control",charged.direct.status==="complete"&&charged.reduced.status==="complete");
 check("neutral model rejected",M.integrate({...p,interaction:"point-coulomb"}).code==="initial-interaction-rejected");
 check("unsupported neutron rejected",M.integrate({...p,transit:{...p.transit,species:"neutron"}}).code==="initial-interaction-rejected");
 check("normal validation",M.integrate({...p,normal:[1,0,0]}).code==="normal-not-perpendicular-to-initial-relative-heading");
 const zero=M.integrate({...p,transit:{...p.transit,momentumEVPerC:[0,0,0]},durationFs:0.1});check("zero incident heading explicit",zero.initial.heading===null&&zero.initial.entry===null&&zero.direct.diagnostics.minAcceptedHeadingCosine===null);
 check("determinism",JSON.stringify(h)===JSON.stringify(M.integrate(p)));
 check("energy convergence control",metrics[1].energyDrift<metrics[0].energyDrift&&metrics[2].energyDrift<metrics[1].energyDrift);
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics};
}
console.log(JSON.stringify(verify(K,M)));
