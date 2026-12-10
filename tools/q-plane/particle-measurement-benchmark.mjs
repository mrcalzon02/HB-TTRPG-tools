// P01 synthetic relativistic particle-track measurement controls.
import * as K from './kernel.mjs';
function createParticleBenchmark(K){
 const {exact,integer,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,c=299792458,conversion=299.792458;
 const species=Object.freeze({alpha:{restEnergyMeV:3727.3794118,chargeE:2},proton:{restEnergyMeV:938.27208943,chargeE:1},electron:{restEnergyMeV:0.51099895069,chargeE:-1},positron:{restEnergyMeV:0.51099895069,chargeE:1},neutron:{restEnergyMeV:939.56542194,chargeE:0},gamma:{restEnergyMeV:0,chargeE:0}});
 const sinc=x=>Math.abs(x)<1e-4?1-x*x/6+x**4/120:Math.sin(x)/x,cosc=x=>x===0?0:2*Math.sin(x/2)**2/x;
 function evaluate(input){
  if(!exact(input,["species","energyMeV","magneticFieldTesla","pathLengthM","pitchCosine","minimumCosine","samples"])||!Object.hasOwn(species,input.species))return bad("particle-record");
  const {energyMeV:E,magneticFieldTesla:B,pathLengthM:L,pitchCosine:z,minimumCosine:threshold,samples}=input;
  if(!positive(E)||E>1e6||E<1e-9||!finite(B)||Math.abs(B)>100||!positive(L)||L>1e6||!finite(z)||Math.abs(z)>1||!positive(threshold)||threshold>1||!integer(samples,2,256))return bad("particle-domain");
  const {restEnergyMeV:m,chargeE:charge}=species[input.species],total=m+E,p=m===0?E:Math.sqrt(E*(E+2*m)),beta=m===0?1:p/total,transverse=Math.sqrt((1-z)*(1+z)),omega=-conversion*charge*B/p,angle=omega*L;
  if(!finite(angle)||Math.abs(angle)>1e6)return bad("phase-domain","unsupported");
  const straight=omega===0||transverse===0,heading=[transverse,0,z],normal=[0,1,0];
  const observations=Array.from({length:samples+1},(_,i)=>{const s=L*i/samples,t=omega*s,x=straight?[s*transverse,0,s*z]:[s*transverse*sinc(t),s*transverse*cosc(t),s*z],u=straight?heading.slice():[transverse*Math.cos(t),transverse*Math.sin(t),z],coherence=straight?1:z*z+transverse*transverse*Math.cos(t);return {pathLengthM:s,elapsedSeconds:s/(beta*c),positionM:x,direction:u,signedDeltaM:x[1],headingCosine:coherence,adherent:coherence>=threshold}});
  const maxAbsDelta=straight?0:transverse*2*Math.sin(Math.min(Math.abs(angle),Math.PI)/2)**2/Math.abs(omega);
  const crossingRatio=straight?null:(threshold-z*z)/(transverse*transverse),crossing=straight||crossingRatio<=-1?null:Math.acos(Math.max(-1,Math.min(1,crossingRatio)));
  const firstNonadherence=crossing!==null&&Math.abs(angle)>crossing?crossing/Math.abs(omega):null;
  // Signed incremental turn is observable only when the transverse heading rotates less than pi per sample.
  let turnEstimate=null;
  if(transverse>0&&Math.abs(angle)/samples<Math.PI){let phase=0;for(let i=1;i<observations.length;i++){const a=observations[i-1].direction,b=observations[i].direction;phase+=Math.atan2(a[0]*b[1]-a[1]*b[0],a[0]*b[0]+a[1]*b[1])}turnEstimate=phase/L}
  return R("ok",{method:"relativistic-uniform-magnetic-field-synthetic-track",input,particle:{...species[input.species],energyMeaning:m===0?"photon-energy":"kinetic-energy",totalEnergyMeV:total,momentumMeVPerC:p,beta,speedMPerS:beta*c,lorentzFactor:m===0?null:total/m},reference:{anchorM:[0,0,0],heading,normal,minimumCosine:threshold},field:{signedRotationPerM:omega,transverseRadiusM:straight?null:transverse/Math.abs(omega),magneticRigidityTm:charge===0?null:p/(conversion*Math.abs(charge)),straight},measurement:{transitSeconds:L/(beta*c),final:observations.at(-1),maxAbsoluteDeltaM:maxAbsDelta,minHeadingCosine:straight?1:z*z+transverse*transverse*Math.cos(Math.min(Math.abs(angle),Math.PI)),firstNonadherencePathInfimumM:firstNonadherence,signedRotationEstimatePerM:turnEstimate,phaseAliasingExcludedByKnownModel:turnEstimate!==null},observations,limitations:{syntheticVacuumModel:true,materialInteractionsIncluded:false,detectorResponseIncluded:false,spinMagneticMomentIncluded:false,radiationLossIncluded:false,decayIncluded:false,gravityIncluded:false,certifiedFloatingPointBounds:false,particleIdentityFromCurvatureAlone:false,originalQCoherenceReplaced:false}});
 }
 return Object.freeze({evaluate});
}
export const {evaluate}=createParticleBenchmark(K);
