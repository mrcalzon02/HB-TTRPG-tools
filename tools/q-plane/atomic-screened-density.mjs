// P03f approximate spherical multi-electron density controls.
import * as K from './kernel.mjs';
import * as A from './atomic-internal-energy.mjs';
function createScreenedDensity(K,A){
 const {exact,integer,R,bad}=K,a0=0.529177210544,finite=x=>typeof x==="number"&&Number.isFinite(x),vec=x=>Array.isArray(x)&&x.length===3&&x.every(v=>finite(v)&&Math.abs(v)<=1e6),norm=x=>Math.hypot(...x),sub=(a,b)=>a.map((v,i)=>v-b[i]),sum=a=>a.reduce((s,x)=>s+x,0),factorial=n=>{let x=1;for(let i=2;i<=n;i++)x*=i;return x};
 function gamma(k,t){
  if(t===0)return {inside:0,outside:1};
  if(t>745)return {inside:1,outside:0};
  let term=1,poly=1;for(let j=1;j<k;j++){term*=t/j;poly+=term}
  const outside=Math.min(1,Math.exp(-t)*poly);
  if(t>=1)return {inside:Math.max(0,1-outside),outside};
  term*=t/k;let s=term;for(let j=1;j<=32;j++){term*=t/(k+j);s+=term;if(term<=s*Number.EPSILON)break}
  return {inside:Math.exp(-t)*s,outside};
 }
 function model(state){
  const a=A.catalog(state);
  if(a.status!=="ok")return null;
  const s=a.state;if(s.level!=="ground"||!["H1","Cu63","Cu65"].includes(s.species))return null;
  const populations=s.species==="H1"?[[1,"sp",s.electrons,"1s"]]:[[1,"sp",2,"1s"],[2,"sp",8,"2s/2p"],[3,"sp",8,"3s/3p"],[3,"d",s.chargeE===0?10:11-s.chargeE,"3d"],[4,"sp",s.chargeE===0?1:0,"4s"]];
  const groups=populations.map(([n,type,count,id],i)=>{
   if(!count)return null;
   let shielding=(count-1)*(n===1?0.30:0.35);
   for(let j=0;j<i;j++){const [m,,number]=populations[j];shielding+=number*(type==="d"?1:m===n-1?0.85:1)}
   const effectiveCharge=s.protons-shielding,lambda=2*effectiveCharge/(n*a0);
   if(!(effectiveCharge>0))throw Error("nonpositive screening");
   return {id,n,occupancy:count,shielding,effectiveCharge,radialRatePerAngstrom:lambda,meanRadiusAngstrom:(2*n+1)/lambda,rmsRadiusAngstrom:Math.sqrt((2*n+1)*(2*n+2))/lambda};
  }).filter(Boolean);
  if(sum(groups.map(g=>g.occupancy))!==s.electrons)throw Error("occupancy invariant");
  return {state:s,groups,method:"integer-n-slater-screened-spherical-density",parameterSource:"https://chem.libretexts.org/Courses/University_of_Alberta_Augustana_Campus/AUCHE_230_-_Structure_and_Bonding_%28Elizabeth_McGinitie%29/01%3A_Atomic_Structure/1.14%3A_Slater%27s_Rules",configurationSource:"https://www.nist.gov/pml/atomic-reference-data-electronic-structure-calculations/atomic-reference-data-electronic-7-28",meanElectronRadiusAngstrom:s.electrons?sum(groups.map(g=>g.occupancy*g.meanRadiusAngstrom))/s.electrons:null};
 }
 function sample(m,r){
  const groups=m.groups.map(g=>{
   const t=g.radialRatePerAngstrom*r,k=2*g.n+1,prob=gamma(k,t),coefficient=g.occupancy*g.radialRatePerAngstrom**3/(4*Math.PI*factorial(2*g.n)),density=t>745?0:coefficient*t**(2*g.n-2)*Math.exp(-t);
   return {...g,electronDensityPerCubicAngstrom:density,enclosedElectrons:g.occupancy*prob.inside,outsideElectrons:g.occupancy*prob.outside};
  });
  const enclosed=sum(groups.map(g=>g.enclosedElectrons)),outside=sum(groups.map(g=>g.outsideElectrons));
  return {radiusAngstrom:r,groups,electronDensityPerCubicAngstrom:sum(groups.map(g=>g.electronDensityPerCubicAngstrom)),enclosedElectrons:enclosed,outsideElectrons:outside,netEnclosedChargeE:m.state.chargeE+outside,electronCountResidual:enclosed+outside-m.state.electrons};
 }
 const limits={sphericalAverage:true,integerPrincipalNInsteadOfSlaterEffectiveN:true,approximateIndependentGroupDensities:true,orthogonalWavefunctionsConstructed:false,radialNodesRepresented:false,electronCorrelationIncluded:false,measuredCopperDensityValidated:false,interactionProbabilityCalculated:false,atomicOverlapCalculated:false,forceLawDerived:false,physicalValidation:false,certifiedFloatingPointBounds:false};
 function inspect(input){
  if(!exact(input,["atomicState","nucleusAngstrom","pointAngstrom"])||!vec(input.nucleusAngstrom)||!vec(input.pointAngstrom))return bad("density-record");
  const m=model(input.atomicState);if(!m)return bad("screened-density-state-unsupported","unsupported");
  const r=sub(input.pointAngstrom,input.nucleusAngstrom);
  return R("ok",{model:m,relativePositionAngstrom:r,...sample(m,norm(r)),limitations:limits});
 }
 function pair(input){
  if(!exact(input,["reference","transit"])||![input.reference,input.transit].every(a=>exact(a,["atomicState","positionAngstrom"])&&vec(a.positionAngstrom)))return bad("pair-density-record");
  const a=model(input.reference.atomicState),b=model(input.transit.atomicState);if(!a||!b)return bad("screened-density-state-unsupported","unsupported");
  const r=sub(input.transit.positionAngstrom,input.reference.positionAngstrom),d=norm(r);
  return R("ok",{method:"reciprocal-point-sampling-of-screened-density",relativePositionAngstrom:r,separationAngstrom:d,referenceDensityAtTransitCenter:{species:a.state.species,chargeE:a.state.chargeE,...sample(a,d)},transitDensityAtReferenceCenter:{species:b.state.species,chargeE:b.state.chargeE,...sample(b,d)},limitations:limits});
 }
 return Object.freeze({inspect,pair});
}
export const {inspect,pair}=createScreenedDensity(K,A);
