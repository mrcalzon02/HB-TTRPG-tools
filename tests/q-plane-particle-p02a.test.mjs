import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/particle-pair-interaction.mjs';
function verify(K,M){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),near=(a,b,t=1e-10)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b)),opp=(a,b)=>a.every((x,i)=>near(x,-b[i])),types=["alpha","proton","electron","positron","neutron","gamma","Cu63","Cu65","H1","C12","O16","Si28"],body=(species,x,p)=>({species,positionAngstrom:x,momentumEVPerC:p}),run=(a,b,interaction="kinematics")=>M.evaluate({reference:a,transit:b,interaction});
 let fixtures=0,metrics=[];
 for(const a of types)for(const b of types){
  fixtures++;const A=body(a,[0,0,0],[100,0,0]),B=body(b,[1,2,0],[-100,50,0]),h=run(A,B),rev=run(B,A);
  check("all ordered pairs supported",h.status==="ok"&&rev.status==="ok");check("reciprocal relative vectors",opp(h.relative.positionAngstrom,rev.relative.positionAngstrom)&&opp(h.relative.velocityMPerS,rev.relative.velocityMPerS));check("separation and range rate invariant",near(h.relative.separationAngstrom,rev.relative.separationAngstrom)&&near(h.relative.labRangeRateMPerS,rev.relative.labRangeRateMPerS));check("invariant energy reciprocal",near(h.pair.invariantEnergyEV,rev.pair.invariantEnergyEV));
  check("rest frame roles exchanged",eq(h.pair.referenceRestFrame,rev.pair.transitRestFrame)||near(h.pair.referenceRestFrame.otherTotalEnergyEV,rev.pair.transitRestFrame.otherTotalEnergyEV));
  const t=run({...A,positionAngstrom:[3,-2,1]},{...B,positionAngstrom:[4,0,1]});check("common translation invariant",eq(h.relative,t.relative)&&eq(h.pair,t.pair));
  check("gamma rest frame guard",h.pair.referenceRestFrame.status===(a==="gamma"?"no-inertial-rest-frame":"ok"));
  if(a==="Cu63"&&b!=="gamma")metrics.push({transit:b,elasticTransferFraction:h.pair.headOnElasticTransferFraction});
 }
 const A=body("Cu63",[0,0,0],[0,0,0]),B=body("Cu63",[0.5,0,0],[1e5,0,0]),a=run(A,B,"zbl-repulsion"),b=run(B,A,"zbl-repulsion");
 check("copper pair force nonzero",a.interaction.status==="ok"&&a.interaction.potentialEV>0&&a.interaction.radialForceEVPerAngstrom>0);check("copper role exchange",near(a.interaction.potentialEV,b.interaction.potentialEV)&&opp(a.interaction.forceOnTransitEVPerAngstrom,b.interaction.forceOnTransitEVPerAngstrom));
 check("equal mass recoil",a.pair.headOnElasticTransferFraction===1&&opp(a.interaction.accelerationTransitMPerS2,a.interaction.accelerationReferenceMPerS2));
 const iso=run(A,{...B,species:"Cu65"},"zbl-repulsion");check("isotope potential same but recoil differs",a.interaction.potentialEV===iso.interaction.potentialEV&&iso.pair.headOnElasticTransferFraction<1&&Math.abs(iso.interaction.accelerationTransitMPerS2[0])<Math.abs(a.interaction.accelerationTransitMPerS2[0]));
 for(const s of ["Cu63","Cu65","H1","C12","O16","Si28","proton","alpha"]){const h=run(A,{...B,species:s},"zbl-repulsion"),r=run({...B,species:s},A,"zbl-repulsion");check("screened force reciprocal",h.interaction.status==="ok"&&near(h.interaction.potentialEV,r.interaction.potentialEV)&&opp(h.interaction.forceOnTransitEVPerAngstrom,r.interaction.forceOnTransitEVPerAngstrom));const epsilon=1e-6,l=run(A,{...B,species:s,positionAngstrom:[0.5-epsilon,0,0]},"zbl-repulsion"),u=run(A,{...B,species:s,positionAngstrom:[0.5+epsilon,0,0]},"zbl-repulsion");check("independent potential derivative",near(h.interaction.radialForceEVPerAngstrom,(l.interaction.potentialEV-u.interaction.potentialEV)/(2*epsilon),1e-7));}
 check("neutral point Coulomb blocked",run(A,B,"point-coulomb").interaction.code==="neutral-or-non-point-charge-requires-interaction-model");check("neutron model not invented",run(A,{...B,species:"neutron"},"zbl-repulsion").interaction.code==="screened-atomic-pair-required");
 check("photon force model blocked",run(A,{...B,species:"gamma"},"zbl-repulsion").interaction.code==="classical-low-speed-model-required");
 const el=body("electron",[1,0,0],[0,0,0]),p=body("proton",[0,0,0],[0,0,0]);check("opposite charges attract",run(p,el,"point-coulomb").interaction.radialForceEVPerAngstrom<0);
 check("same charges repel",run(p,{...p,positionAngstrom:[1,0,0]},"point-coulomb").interaction.radialForceEVPerAngstrom>0);
 check("coincident center guard",run(A,A,"zbl-repulsion").interaction.code==="coincident-centers");
 const g=body("gamma",[0,0,0],[100,0,0]);check("parallel photons no COM rest frame",run(g,g).pair.centerOfMomentumStatus==="no-timelike-center-of-momentum");check("opposite photons COM energy",near(run(g,{...g,momentumEVPerC:[-100,0,0]}).pair.invariantEnergyEV,200));
 check("invalid zero photon",run(A,{...g,momentumEVPerC:[0,0,0]}).status==="invalid");
 check("determinism",eq(a,run(A,B,"zbl-repulsion")));
 return {fixtures,assertions:Object.values(counts).reduce((a,b)=>a+b,0),counts,metrics,copper:{potentialEV:a.interaction.potentialEV,forceEVPerAngstrom:a.interaction.radialForceEVPerAngstrom,screeningLengthAngstrom:a.interaction.screeningLengthAngstrom,Cu63Cu65Transfer:iso.pair.headOnElasticTransferFraction}};
}
console.log(JSON.stringify(verify(K,M)));
