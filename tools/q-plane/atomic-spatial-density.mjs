// P03e analytic isolated hydrogen orbital spatial control.
import * as K from './kernel.mjs';
function createDensity(K){
 const {exact,integer,R,bad}=K,a0=0.529177210544,finite=x=>typeof x==="number"&&Number.isFinite(x),norm=v=>Math.hypot(...v),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),vec=v=>Array.isArray(v)&&v.length===3&&v.every(x=>finite(x)&&Math.abs(x)<=1e6),clamp=x=>Math.max(0,Math.min(1,x));
 const orbitals=["1s","2s","2p0"];
 // Integer-shape gamma tail and lower integral; avoid cancellation close to origin.
 function gamma(n,t){
  if(t===0)return [0,1];if(t>745)return [1,0];
  let term=1,poly=1;for(let i=1;i<n;i++){term*=t/i;poly+=term}
  const tail=Math.exp(-t)*poly;
  if(t>=1)return [clamp(1-tail),tail];
  term*=t/n;let sum=term;
  for(let j=1;j<=32;j++){term*=t/(n+j);sum+=term;if(term<=sum*Number.EPSILON)break}
  return [Math.exp(-t)*sum,tail];
 }
 function radial(orbital,x){
  if(orbital==="1s"){const [cdf,tail]=gamma(3,2*x);return {cdf,tail,radialDimensionless:4*x*x*Math.exp(-2*x)}}
  if(orbital==="2p0"){const [cdf,tail]=gamma(5,x);return {cdf,tail,radialDimensionless:x**4*Math.exp(-x)/24}}
  const [a,A]=gamma(3,x),[b,B]=gamma(4,x),[c,C]=gamma(5,x);
  return {cdf:clamp(a-3*b+3*c),tail:clamp(A-3*B+3*C),radialDimensionless:x*x*(2-x)**2*Math.exp(-x)/8};
 }
 function describe(orbital){return {orbital,bohrRadiusAngstrom:a0,meanRadiusAngstrom:a0*({"1s":1.5,"2s":6,"2p0":5}[orbital]),rmsRadiusAngstrom:a0*Math.sqrt({"1s":3,"2s":42,"2p0":30}[orbital]),radialNodesAngstrom:orbital==="2s"?[2*a0]:[],angularNode:orbital==="2p0"?"plane-perpendicular-to-declared-axis":null}}
 function inspect(input){
  if(!exact(input,["species","orbital","nucleusAngstrom","pointAngstrom","axis"])||!orbitals.includes(input.orbital)||!vec(input.nucleusAngstrom)||!vec(input.pointAngstrom)||!vec(input.axis)||Math.abs(norm(input.axis)-1)>1e-12)return bad("density-record");
  if(input.species!=="H1")return bad("isolated-hydrogen-control-only","unsupported");
  const r=input.pointAngstrom.map((x,i)=>x-input.nucleusAngstrom[i]),radius=norm(r),x=radius/a0,axis=input.axis.map(v=>v/norm(input.axis)),z=dot(r,axis)/a0,orb=input.orbital,s=radial(orb,x),density=orb==="1s"?Math.exp(-2*x)/(Math.PI*a0**3):orb==="2s"?(2-x)**2*Math.exp(-x)/(32*Math.PI*a0**3):z*z*Math.exp(-x)/(32*Math.PI*a0**3);
  return R("ok",{method:"analytic-fixed-nucleus-hydrogen-density",model:describe(orb),relativePositionAngstrom:r,radiusAngstrom:radius,axis,probabilityDensityPerCubicAngstrom:density,radialProbabilityDensityPerAngstrom:s.radialDimensionless/a0,insideSphereProbability:s.cdf,outsideSphereProbability:s.tail,normalizationResidual:s.cdf+s.tail-1,limitations:{oneElectron:true,infiniteNuclearMassApproximation:true,nonrelativistic:true,stationaryPureOrbital:true,electronTrajectoryPredicted:false,interactionProbabilityCalculated:false,multiElectronDensityIncluded:false,certifiedFloatingPointBounds:false,physicalValidation:false}});
 }
 function quantile(input){
  if(!exact(input,["species","orbital","probability","iterations"])||!orbitals.includes(input.orbital)||!finite(input.probability)||input.probability<=0||input.probability>=1||!integer(input.iterations,16,64))return bad("quantile-record");
  if(input.species!=="H1")return bad("isolated-hydrogen-control-only","unsupported");
  let lo=0,hi=128,p=input.probability,tailMode=p>0.5,target=tailMode?1-p:p,used=0;
  for(;used<input.iterations;used++){const mid=lo+(hi-lo)/2;if(mid===lo||mid===hi)break;const v=radial(input.orbital,mid);if(tailMode?v.tail>target:v.cdf<target)lo=mid;else hi=mid;}
  return R("ok",{method:"numerical-monotone-radial-quantile",model:describe(input.orbital),probability:p,radiusIntervalAngstrom:[lo*a0,hi*a0],radiusEstimateAngstrom:(lo+hi)*a0/2,endpointCDF:[radial(input.orbital,lo).cdf,radial(input.orbital,hi).cdf],endpointTail:[radial(input.orbital,lo).tail,radial(input.orbital,hi).tail],iterations:used,certified:false,hardAtomicBoundary:false});
 }
 return Object.freeze({inspect,quantile});
}
export const {inspect,quantile}=createDensity(K);
