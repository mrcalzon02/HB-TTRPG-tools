// P03b neutral projectile channel provenance and ideal two-body kinematics.
import * as K from './kernel.mjs';
import * as P from './particle-pair-interaction.mjs';
function createNeutralChannels(K,P){
 const {exact,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),norm=x=>Math.hypot(...x),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),c=299792458,me=510998.95069;
 const sources={photon:"https://physics.nist.gov/PhysRefData/Xcom/Text/intro.html",compton:"https://physics.nist.gov/PhysRefData/XrayMassCoef/chap3.html",neutron:"https://www.energy.gov/science/henp/articles/how-do-neutrons-interact-reactor-materials"};
 function inspect(input){
  if(!exact(input,["reference","transit","projectileRole","scatteringCosine"])||!["reference","transit"].includes(input.projectileRole)||!finite(input.scatteringCosine)||Math.abs(input.scatteringCosine)>1)return bad("neutral-channel-record");
  const pair=P.evaluate({reference:input.reference,transit:input.transit,interaction:"kinematics"});
  if(pair.status!=="ok")return R(pair.status,{code:"pair-backend-rejected",backend:pair});
  const a=pair[input.projectileRole],otherRole=input.projectileRole==="reference"?"transit":"reference",b=pair[otherRole],photon=a.species==="gamma",neutron=a.species==="neutron";
  if(!photon&&!neutron)return bad("neutral-projectile-required","unsupported");
  if(b.restEnergyEV===0)return bad("massive-target-required","unsupported");
  const atom=b.kind==="neutral-atom",electron=b.species==="electron",targetRest=b.restEnergyEV,restEnergy=(input.projectileRole==="reference"?pair.pair.transitRestFrame:pair.pair.referenceRestFrame).otherTotalEnergyEV;
  // Relative momentum from stable target-rest energy difference. For stationary target use the original projectile momentum.
  let kinetic=photon?restEnergy:restEnergy-a.restEnergyEV;
  if(!photon&&norm(b.momentumEVPerC)===0)kinetic=a.kineticEV;
  if(!finite(kinetic)||kinetic<0)return bad("rest-energy-numerical-domain","undefined");
  const unsupported=(id,reason,source)=>({id,status:"data-required",reason,source,crossSection:null,probability:null});
  const channels=[];let control=null;
  if(photon){
   if(electron){
    const x=kinetic/me,t=1-input.scatteringCosine,ratio=1/(1+x*t),recoil=kinetic*x*t/(1+x*t),outgoing=kinetic*ratio;
    // Free electron initially at rest in the target rest frame. Magnitude of momentum transfer.
    const transfer=Math.hypot(kinetic-outgoing,Math.sqrt(2*kinetic*outgoing*t));
    control={id:"free-electron-compton",status:"kinematic-control",angleFrame:"target-rest-frame-photon",incidentEnergyEV:kinetic,outgoingPhotonEnergyEV:outgoing,electronRecoilKineticEV:recoil,electronRecoilMomentumEVPerC:transfer,energyBalanceResidualEV:kinetic-outgoing-recoil,crossSection:null,probability:null,source:sources.compton};
    channels.push(control);
   }else if(atom){
    channels.push(unsupported("coherent-scattering","atomic-form-factor-and-recoil-data",sources.photon),unsupported("incoherent-scattering","bound-electron-scattering-data; free electron control is separate",sources.photon),unsupported("photoelectric-absorption","subshell-cross-sections-and-final-state-data",sources.photon),unsupported("pair-production","channel-specific-thresholds-and-cross-sections",sources.photon));
   }else channels.push(unsupported("photon-target-interaction","target-specific-interaction-data",sources.photon));
  }else{
   if(atom||b.species==="proton"||b.species==="neutron"||b.species==="alpha"){
    // Relativistic elastic two-body control, COM scattering angle, intact target (not a nucleus-specific cross section).
    const m=a.restEnergyEV,M=targetRest,W2=(m+M)**2+2*M*kinetic,p2=M*M*kinetic*(kinetic+2*m)/W2,transfer=p2*(1-input.scatteringCosine)/M,remaining=kinetic-transfer;
    control={id:"intact-target-elastic",status:"kinematic-control",angleFrame:"center-of-momentum-projectile",incidentKineticEV:kinetic,targetRecoilKineticEV:transfer,outgoingNeutronKineticEV:remaining,maxTargetRecoilKineticEV:2*p2/M,centerOfMomentumMomentumEVPerC:Math.sqrt(p2),energyBalanceResidualEV:kinetic-remaining-transfer,crossSection:null,probability:null,source:sources.neutron};
    channels.push(control,unsupported("nuclear-inelastic","isotope-and-energy-specific-nuclear-state-data",sources.neutron),unsupported("nuclear-capture","isotope-specific-evaluated-reaction-data",sources.neutron));
   }else channels.push(unsupported("neutron-target-interaction","target-specific-interaction-data",sources.neutron));
  }
  return R("ok",{method:"neutral-particle-channel-registry-and-two-body-kinematics",projectile:{role:input.projectileRole,species:a.species},target:{role:otherRole,species:b.species,kind:b.kind},targetRestFrame:{incidentEnergyEV:restEnergy,incidentKineticOrPhotonEnergyEV:kinetic},scatteringCosine:input.scatteringCosine,control,channels,limitations:{targetRestFrameEnergyFromPairInvariant:true,atomElasticControlUsesIntactAtomicMass:true,nuclearCrossSectionsImported:false,photonCrossSectionsImported:false,boundElectronComptonModeled:false,scatteringAnglesPrescribedNotSampled:true,actualInteractionProbabilityCalculated:false,bulkTransportIncluded:false,physicalValidation:false,certifiedFloatingPointBounds:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createNeutralChannels(K,P);
