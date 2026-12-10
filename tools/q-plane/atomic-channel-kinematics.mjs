// P03c invariant electronic threshold kinematics.
import * as K from './kernel.mjs';
import * as P from './particle-pair-interaction.mjs';
import * as A from './atomic-internal-energy.mjs';
function createElectronicKinematics(K,P,A){
 const {exact,R,bad,parseRational}=K,me=510998.95069,finite=x=>typeof x==="number"&&Number.isFinite(x),vec=x=>Array.isArray(x)&&x.length===3&&x.every(v=>finite(v)&&Math.abs(v)<=1e12),norm=x=>Math.hypot(...x),sub=(a,b)=>a.map((x,i)=>x-b[i]),unit=x=>x.map(v=>v/norm(x));
 const number=s=>{if(typeof s!=="string")throw Error("catalog number missing");if(s.includes("/")){const q=parseRational(s);return Number(q[0])/Number(q[1])}return Number(s)};
 function inspect(input){
  if(!exact(input,["reference","transit","thresholdToleranceEV"])||!finite(input.thresholdToleranceEV)||input.thresholdToleranceEV<=0||input.thresholdToleranceEV>1)return bad("electronic-kinematics-record");
  const body=x=>exact(x,["atomicState","momentumEVPerC"])&&vec(x.momentumEVPerC)&&A.catalog(x.atomicState).status==="ok";
  if(!body(input.reference)||!body(input.transit))return bad("atomic-body-domain");
  function mass(s){
   const p=P.evaluate({reference:{species:s.species,positionAngstrom:[0,0,0],momentumEVPerC:[0,0,0]},transit:{species:s.species,positionAngstrom:[1,0,0],momentumEVPerC:[0,0,0]},interaction:"kinematics"});
   if(p.status!=="ok")throw Error("neutral mass missing");
   let ionization=0;for(let i=0;i<s.charge;i++){const h=A.catalog({...s,charge:i,level:"ground"});if(h.status!=="ok"||h.state.nextGroundIonizationEnergyEV===null)throw Error("ionization mass data missing");ionization+=number(h.state.nextGroundIonizationEnergyEV)}
   const a=A.catalog(s).state;return {restEnergyEV:p.reference.restEnergyEV-s.charge*me+ionization+number(a.excitationEnergyEV),neutralRestEnergyEV:p.reference.restEnergyEV,cumulativeIonizationEV:ionization,excitationEV:number(a.excitationEnergyEV),removedElectronRestEnergyEV:s.charge*me};
  }
  const x=input.reference,y=input.transit,ma=mass(x.atomicState),mb=mass(y.atomicState),m=ma.restEnergyEV,n=mb.restEnergyEV,p=norm(x.momentumEVPerC),q=norm(y.momentumEVPerC),M=m+n;
  // gamma_rel-1, using rapidity difference and half squared unit-vector difference.
  const rapidityDifference=Math.asinh(p/m)-Math.asinh(q/n),radial=2*Math.sinh(rapidityDifference/2)**2,angular=p&&q?((p/m)*(q/n))*norm(sub(unit(x.momentumEVPerC),unit(y.momentumEVPerC)))**2/2:0;
  const excessSquared=2*m*n*(radial+angular),W=Math.hypot(M,Math.sqrt(excessSquared)),available=excessSquared/(W+M);
  if(!finite(available)||available<0)return bad("invariant-energy-domain","undefined");
  // Ask the ledger for every catalog channel, ignoring its budget classification.
  const ledger=A.inspect({reference:x.atomicState,transit:y.atomicState,availableInternalEnergyEV:"0"});
  if(ledger.status!=="ok")return R(ledger.status,{code:"atomic-ledger-rejected",backend:ledger});
  const channels=ledger.channels.map(ch=>{
   const cost=number(ch.nominalEnergyCostEV),margin=available-cost,tol=input.thresholdToleranceEV,classification=margin>tol?"above-nominal-threshold":margin< -tol?"below-nominal-threshold":"within-declared-threshold-tolerance";
   // Exact rest-sum change follows ledger energy costs; ionized electrons retain their rest mass.
   let twoBody=null;
   if(ch.emittedElectronCount===0&&classification==="above-nominal-threshold"){
    const a=mass({species:ch.reference.target.species,charge:ch.reference.target.chargeE,level:ch.reference.target.level}),b=mass({species:ch.transit.target.species,charge:ch.transit.target.chargeE,level:ch.transit.target.level}),mf=a.restEnergyEV,nf=b.restEnergyEV,F=M+cost;
    const p2=margin*(W+F)*(margin+2*mf)*(margin+2*nf)/(4*W*W),pf=Math.sqrt(Math.max(0,p2)),ka=p2/(Math.hypot(mf,pf)+mf),kb=p2/(Math.hypot(nf,pf)+nf);
    twoBody={centerOfMomentumMomentumMagnitudeEVPerC:pf,referenceKineticEV:ka,transitKineticEV:kb,remainingKineticEV:margin,kineticBalanceResidualEV:ka+kb-margin};
   }
   return {reference:ch.reference,transit:ch.transit,nominalInternalCostEV:ch.nominalEnergyCostEV,emittedElectronCount:ch.emittedElectronCount,finalBodyCount:2+ch.emittedElectronCount,nominalCenterOfMomentumMarginEV:margin,classification,twoBody,finalMomentumAllocationStatus:ch.emittedElectronCount?"multiple-body-allocation-not-modeled":twoBody?"magnitude-only":"not-computed-near-or-below-threshold",probability:null};
  });
  const kinetic=(p,m)=>p*p/(Math.hypot(p,m)+m);
  return R("ok",{method:"invariant-pair-internal-channel-thresholds",reference:{state:x.atomicState,...ma},transit:{state:y.atomicState,...mb},energy:{invariantEnergyEV:W,initialRestEnergySumEV:M,availableCenterOfMomentumKineticEV:available,labKineticEnergySumEV:kinetic(p,m)+kinetic(q,n),rapidityDifference,angularContribution:angular,thresholdToleranceEV:input.thresholdToleranceEV},channels,limitations:{nominalMassesAndSpectroscopy:true,thresholdToleranceNotCertifiedUncertainty:true,isolatedPairNoExternalField:true,selectionRulesApplied:false,transitionProbabilityCalculated:false,emittedElectronMomentumAllocationIncluded:false,finalDirectionInferred:false,isotopeShiftsIncluded:false,physicalValidation:false,certifiedFloatingPointBounds:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createElectronicKinematics(K,P,A);
