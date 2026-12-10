import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/atomic-channel-kinematics.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const near=(a,b,t=1e-8)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),body=(species,p,charge=0,level="ground")=>({atomicState:{species,charge,level},momentumEVPerC:p}),run=(a,b,tol=1e-7)=>M.inspect({reference:a,transit:b,thresholdToleranceEV:tol}),find=(h,a,b)=>h.channels.find(c=>c.reference.id===a&&c.transit.id===b);
 const m=run(body("Cu63",[0,0,0]),body("Cu63",[0,0,0])).reference.restEnergyEV;
 let fixtures=0,metrics=[];
 for(const species of ["H1","C12","O16","Si28","Cu63","Cu65"])for(const E of [0.1,5,16,100])for(const geometry of ["stationary","head-on","orthogonal"]){
  fixtures++;const mass=run(body(species,[0,0,0]),body(species,[0,0,0])).reference.restEnergyEV,p=Math.sqrt(E*(E+2*mass)),a=body(species,geometry==="stationary"?[0,0,0]:[-p,0,0]),b=body(species,geometry==="orthogonal"?[0,p,0]:[p,0,0]),h=run(a,b),r=run(b,a);
  check("finite energy",h.status==="ok"&&h.energy.availableCenterOfMomentumKineticEV>=0&&h.energy.availableCenterOfMomentumKineticEV<=h.energy.labKineticEnergySumEV+1e-7);
  check("reciprocal invariant",near(h.energy.availableCenterOfMomentumKineticEV,r.energy.availableCenterOfMomentumKineticEV)&&h.channels.every(c=>{const d=find(r,c.transit.id,c.reference.id);return d.classification===c.classification&&near(d.nominalCenterOfMomentumMarginEV,c.nominalCenterOfMomentumMarginEV)}));
  check("two body balance",h.channels.every(c=>!c.twoBody||near(c.twoBody.referenceKineticEV+c.twoBody.transitKineticEV,c.twoBody.remainingKineticEV,1e-9)));
  check("ionization allocation withheld",h.channels.every(c=>!c.emittedElectronCount||c.twoBody===null&&c.finalBodyCount===2+c.emittedElectronCount));
  check("no probability",h.channels.every(c=>c.probability===null));
  if(geometry==="head-on")check("opposite equal momentum COM energy",near(h.energy.availableCenterOfMomentumKineticEV,2*E));
  if(species==="Cu63"&&geometry==="stationary")metrics.push({labKineticEV:h.energy.labKineticEnergySumEV,availableCOM:h.energy.availableCenterOfMomentumKineticEV,above:h.channels.filter(c=>c.classification==="above-nominal-threshold").length,bothIonization:find(h,"ionize","ionize").classification});
 }
 const comoving=run(body("Cu63",[1e8,0,0]),body("Cu63",[1e8,0,0]));check("common velocity no available energy",comoving.energy.labKineticEnergySumEV>1000&&comoving.energy.availableCenterOfMomentumKineticEV===0&&find(comoving,"ionize","unchanged").classification==="below-nominal-threshold");
 const excited=run(body("Cu63",[0,0,0],0,"D5/2"),body("Cu63",[0,0,0]));check("excited rest mass",near(excited.reference.restEnergyEV-m,excited.reference.excitationEV,1e-5));
 const ion=run(body("Cu63",[0,0,0],1),body("Cu63",[0,0,0]));check("ion mass electron bookkeeping",near(ion.reference.restEnergyEV-m+510998.95069,7.72638,1e-5));
 const threshold=7.72638,Klab=2*threshold+threshold*threshold/(2*m),p=Math.sqrt(Klab*(Klab+2*m)),at=run(body("Cu63",[0,0,0]),body("Cu63",[p,0,0]),1e-6);check("nominal threshold tolerance",find(at,"ionize","unchanged").classification==="within-declared-threshold-tolerance");
 const moving=run(body("Cu63",[1e8,0,0]),body("Cu65",[0,1e8,0]));check("unequal mass noncollinear",moving.status==="ok"&&moving.energy.availableCenterOfMomentumKineticEV>0);
 check("invalid state rejected",run(body("Cu63",[0,0,0],4),body("Cu63",[0,0,0])).status==="invalid");
 check("invalid tolerance rejected",run(body("Cu63",[0,0,0]),body("Cu63",[0,0,0]),0).status==="invalid");
 check("determinism",JSON.stringify(comoving)===JSON.stringify(run(body("Cu63",[1e8,0,0]),body("Cu63",[1e8,0,0]))));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,comoving:comoving.energy,threshold:at.energy.availableCenterOfMomentumKineticEV};
}
console.log(JSON.stringify(verify(K,M)));
