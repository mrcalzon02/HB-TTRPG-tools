// P02a interchangeable particle/atom reference states and explicit pair potentials.
import * as K from './kernel.mjs';
function createPairs(K){
 const {exact,R,bad}=K,c=299792458,u=931.49410372e6,ke=14.399645478,finite=x=>typeof x==="number"&&Number.isFinite(x),norm=x=>Math.hypot(...x),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),scale=(a,b)=>a.map(x=>x*b),minus=(a,b)=>a.map((x,i)=>x-b[i]),plus=(a,b)=>a.map((x,i)=>x+b[i]);
 const atom=(A,Z,massU,configuration)=>({kind:"neutral-atom",massNumber:A,nuclearCharge:Z,electrons:Z,chargeE:0,restEnergyEV:massU*u,configuration});
 const bare=(kind,m,Z,q)=>({kind,restEnergyEV:m*1e6,nuclearCharge:Z,chargeE:q,electrons:0});
 const catalog=Object.freeze({alpha:bare("bare-nucleus",3727.3794118,2,2),proton:bare("bare-nucleus",938.27208943,1,1),electron:bare("lepton",0.51099895069,0,-1),positron:bare("lepton",0.51099895069,0,1),neutron:bare("neutron",939.56542194,0,0),gamma:bare("photon",0,0,0),Cu63:atom(63,29,62.92959772,"[Ar] 3d10 4s1"),Cu65:atom(65,29,64.92778970,"[Ar] 3d10 4s1"),H1:atom(1,1,1.00782503223,"1s1"),C12:atom(12,6,12,"[He] 2s2 2p2"),O16:atom(16,8,15.99491461957,"[He] 2s2 2p4"),Si28:atom(28,14,27.97692653465,"[Ne] 3s2 3p2")});
 function body(x){
  if(!exact(x,["species","positionAngstrom","momentumEVPerC"])||!Object.hasOwn(catalog,x.species)||![x.positionAngstrom,x.momentumEVPerC].every(v=>Array.isArray(v)&&v.length===3&&v.every(t=>finite(t)&&Math.abs(t)<=1e12)))return null;
  const d=catalog[x.species],m=d.restEnergyEV,p=x.momentumEVPerC,P=norm(p),E=Math.hypot(m,P);if(E===0)return null;
  return {...x,...d,E,P,kineticEV:m===0?E:P*P/(E+m),velocityMPerS:scale(p,c/E)};
 }
 function evaluate(input){
  if(!exact(input,["reference","transit","interaction"])||!["kinematics","point-coulomb","zbl-repulsion"].includes(input.interaction))return bad("pair-record");
  const A=body(input.reference),B=body(input.transit);if(!A||!B)return bad("particle-state");
  const r=minus(B.positionAngstrom,A.positionAngstrom),v=minus(B.velocityMPerS,A.velocityMPerS),d=norm(r),m=A.restEnergyEV,n=B.restEnergyEV;
  // Stable positive decomposition of E_A E_B - p_A·p_B.
  const gap=x=>x.restEnergyEV*x.restEnergyEV/(x.E+x.P);
  const angleTerm=A.P&&B.P?A.P*B.P*norm(minus(scale(A.momentumEVPerC,1/A.P),scale(B.momentumEVPerC,1/B.P)))**2/2:0;
  const inner=gap(A)*B.E+A.P*gap(B)+angleTerm,W=Math.sqrt(m*m+n*n+2*inner),total=plus(A.momentumEVPerC,B.momentumEVPerC);
  const relativeSpeed=(m&&n)?c*Math.sqrt(Math.max(0,1-Math.min(1,(m*n/inner)**2))):null;
  const restFrame=(ref,other)=>ref.restEnergyEV===0?{status:"no-inertial-rest-frame",otherTotalEnergyEV:null}:{status:"ok",otherTotalEnergyEV:inner/ref.restEnergyEV};
  const lowSpeed=m>0&&n>0&&norm(A.velocityMPerS)<=0.01*c&&norm(B.velocityMPerS)<=0.01*c;
  let model={status:"not-requested"};
  if(input.interaction!=="kinematics"){
   if(d===0)model={status:"undefined",code:"coincident-centers"};
   else if(!lowSpeed)model={status:"unsupported",code:"classical-low-speed-model-required"};
   else if(d<0.001||d>1000)model={status:"unsupported",code:"declared-distance-domain"};
   else if(input.interaction==="point-coulomb"&&(!A.chargeE||!B.chargeE||A.kind==="neutral-atom"||B.kind==="neutral-atom"))model={status:"unsupported",code:"neutral-or-non-point-charge-requires-interaction-model"};
   else if(input.interaction==="zbl-repulsion"&&(!A.nuclearCharge||!B.nuclearCharge||A.kind!=="neutral-atom"&&B.kind!=="neutral-atom"))model={status:"unsupported",code:"screened-atomic-pair-required"};
   else{
    let U,F,a=null;
    if(input.interaction==="point-coulomb"){const k=ke*A.chargeE*B.chargeE;U=k/d;F=k/d**2;}
    else {a=0.46850/(A.nuclearCharge**0.23+B.nuclearCharge**0.23);const terms=[[0.18175,3.19980],[0.50986,0.94229],[0.28022,0.40290],[0.02817,0.20162]],x=d/a,phi=terms.reduce((s,[w,b])=>s+w*Math.exp(-b*x),0),deriv=terms.reduce((s,[w,b])=>s+w*b*Math.exp(-b*x),0),k=ke*A.nuclearCharge*B.nuclearCharge;U=k*phi/d;F=k*(phi/d**2+deriv/(a*d));}
    const f=scale(r,F/d),opposite=scale(f,-1);
    model={status:"ok",potentialEV:U,radialForceEVPerAngstrom:F,screeningLengthAngstrom:a,forceOnTransitEVPerAngstrom:f,forceOnReferenceEVPerAngstrom:opposite,accelerationTransitMPerS2:scale(f,c*c*1e10/n),accelerationReferenceMPerS2:scale(opposite,c*c*1e10/m),modelSemantics:input.interaction==="zbl-repulsion"?"empirical-repulsive-component-only":"ideal-classical-point-charge"};
   }
  }
  return R("ok",{method:"reciprocal-pair-kinematics-and-explicit-central-interaction",reference:A,transit:B,relative:{positionAngstrom:r,velocityMPerS:v,separationAngstrom:d,labRangeRateMPerS:d===0?null:dot(r,v)/d,labRelativeSpeedMPerS:norm(v),massiveInvariantRelativeSpeedMPerS:relativeSpeed,labDirection: norm(v)===0?null:scale(v,1/norm(v))},pair:{invariantEnergyEV:W,centerOfMomentumStatus:W>0?"timelike":"no-timelike-center-of-momentum",centerOfMomentumVelocityMPerS:W>0?scale(total,c/(A.E+B.E)):null,referenceRestFrame:restFrame(A,B),transitRestFrame:restFrame(B,A),classicalReducedMassEVPerC2:lowSpeed?m*n/(m+n):null,headOnElasticTransferFraction:lowSpeed?4*m*n/(m+n)**2:null},interaction:model,limitations:{simultaneousLabCoordinates:true,relativisticFramePositionTransformIncluded:false,lowSpeedCentralForceApproximation:true,atomicElectronicStructureSolved:false,quantumScatteringIncluded:false,materialLatticeIncluded:false,interactionProbabilityIncluded:false,physicalValidation:false,certifiedFloatingPointBounds:false}});
 }
 return Object.freeze({evaluate});
}
export const {evaluate}=createPairs(K);
