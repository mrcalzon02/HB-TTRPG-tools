import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-entry-transition.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),neg=a=>a.map(x=>-x),norm=a=>Math.hypot(...a),body=(species,positionAngstrom,momentumEVPerC)=>({species,positionAngstrom,momentumEVPerC});
 const req=(a,b,y,z,steps=512)=>({evolution:{reference:body(a,[0,0,0],[0,0,0]),transit:body(b,[1,y,z],[-1e7,0,0]),interaction:"zbl-repulsion",durationFs:4,steps,sampleEvery:steps/32,normal:[0,1,0],minimumHeadingCosine:0.99},minimumRelativeMomentumEVPerC:0,directionTolerance:1e-10,maxForceEvaluations:2*(steps+1)});
 let fixtures=0;const metrics=[];
 for(const [a,b] of [["Cu63","Cu63"],["Cu63","Cu65"],["Cu65","Cu63"]])for(const [y,z] of [[0,0],[0.25,0],[0,0.25],[0.25,0.25]])for(const steps of [256,512]){
  fixtures++;const p=req(a,b,y,z,steps),h=M.inspect(p),d=h.direct,r=h.reduced,rev=M.inspect({...p,evolution:{...p.evolution,reference:p.evolution.transit,transit:p.evolution.reference}}),f=d.final,rf=rev.direct.final;
  check("complete routes",h.status==="ok"&&d.status==="complete"&&r.status==="complete"&&rev.direct.status==="complete");
  check("budget",h.budget.actualForceEvaluations===p.maxForceEvaluations);
  check("decomposition reconstruction",d.checkpoints.every(x=>x.relativeDisplacement.reconstructionResidual<1e-12&&x.interactionResidual.reconstructionResidual<1e-12&&near(x.interactionResidual.magnitude**2,x.interactionResidual.longitudinal**2+x.interactionResidual.transverseMagnitude**2)));
  check("reciprocal basis components",near(f.interactionResidual.longitudinal,rf.interactionResidual.longitudinal)&&near(f.interactionResidual.normal,-rf.interactionResidual.normal)&&near(f.interactionResidual.binormal,rf.interactionResidual.binormal)&&dist(f.interactionResidual.vector,neg(rf.interactionResidual.vector))<1e-11);
  check("reciprocal direction and turn",near(f.turn.angleRadians,rf.turn.angleRadians)&&near(f.turn.cosine,rf.turn.cosine)&&dist(f.entry.forward.unitVector,rf.entry.reverse.unitVector)<1e-11);
  check("pair impulse reciprocity",d.checkpoints.every(x=>x.impulse.pairMomentumResidualEVPerC<1e-5)&&dist(f.impulse.referenceEVPerC,rf.impulse.transitEVPerC)<1e-5);
  check("relative model consistency",dist(f.interactionResidual.vector,r.final.interactionResidual.vector)<1e-10&&dist(f.impulse.relativeEVPerC,r.final.impulse.relativeEVPerC)<1e-3);
  check("energy accounting",near(f.energyChange.referenceEV+f.energyChange.transitEV+f.energyChange.potentialEV,f.energyChange.totalEV,1e-8));
  check("initial residual zero",norm(d.checkpoints[0].interactionResidual.vector)<1e-12&&d.checkpoints[0].turn.angleRadians<1e-12);
  if(y===0&&z===0){check("head-on reversal without transverse Delta",d.summary.maxCheckpointTransverseResidualAngstrom===0&&f.turn.directionalClass==="reversed-longitudinal"&&near(f.turn.angleRadians,Math.PI)&&f.turn.axis===null&&f.turn.axisStatus==="antipodal-axis-unresolved"&&f.interactionResidual.longitudinal<0&&norm(f.impulse.relativeEVPerC)>0)}
  else {check("oblique transverse response",d.summary.maxCheckpointTransverseResidualAngstrom>0&&f.turn.axisStatus==="defined");if(y===0)check("binormal detects missed scalar Delta",f.interactionResidual.normal===0&&Math.abs(f.interactionResidual.binormal)>0)}
  if(a==="Cu63"&&b==="Cu63"&&steps===512)metrics.push({offsetY:y,offsetZ:z,longitudinalResidual:f.interactionResidual.longitudinal,normalResidual:f.interactionResidual.normal,binormalResidual:f.interactionResidual.binormal,transverseResidual:f.interactionResidual.transverseMagnitude,turnRadians:f.turn.angleRadians,axisStatus:f.turn.axisStatus,relativeImpulseEVPerC:norm(f.impulse.relativeEVPerC)});
 }
 const p=req("Cu63","Cu63",0.25,0),h=M.inspect(p);
 const zero=M.inspect({...p,evolution:{...p.evolution,transit:{...p.evolution.transit,momentumEVPerC:[0,0,0]},durationFs:0.1}});check("zero initial motion retains vectors",zero.initial.axes===null&&zero.direct.final.turn===null&&Array.isArray(zero.direct.final.interactionResidual.vector));
 const unresolved=M.inspect({...p,minimumRelativeMomentumEVPerC:1e9});check("resolution threshold",unresolved.initial.headingStatus==="below-momentum-threshold"&&unresolved.direct.final.entry.forward.status==="below-momentum-threshold"&&unresolved.direct.final.turn===null);
 check("preflight",M.inspect({...p,maxForceEvaluations:p.maxForceEvaluations-1}).status==="budget-exceeded");
 check("backend rejection",M.inspect({...p,evolution:{...p.evolution,interaction:"point-coulomb"}}).code==="evolution-backend-rejected");
 check("determinism",JSON.stringify(h)===JSON.stringify(M.inspect(p)));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics};
}
console.log(JSON.stringify(verify(K,M)));
