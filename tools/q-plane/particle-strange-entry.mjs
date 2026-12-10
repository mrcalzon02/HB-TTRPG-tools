// P02d reciprocal three-dimensional entry geometry.
import * as K from './kernel.mjs';
import * as P from './particle-pair-interaction.mjs';
function createEntry(K,P){
 const {exact,label,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),vec=v=>Array.isArray(v)&&v.length===3&&v.every(finite),norm=v=>Math.hypot(...v),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),scale=(a,k)=>a.map(x=>x*k),minus=(a,b)=>a.map((x,i)=>x-b[i]),plus=(a,b)=>a.map((x,i)=>x+b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=v=>v.map(x=>x/norm(v)),clamp=x=>Math.max(-1,Math.min(1,x)),tau=2*Math.PI;
 function frame(f){
  if(!exact(f,["id","frame","xAxis","zAxis"])||!label(f.id)||!label(f.frame)||!vec(f.xAxis)||!vec(f.zAxis)||Math.abs(norm(f.xAxis)-1)>1e-12||Math.abs(norm(f.zAxis)-1)>1e-12||Math.abs(dot(f.xAxis,f.zAxis))>1e-12)return null;
  const z=unit(f.zAxis),y=unit(cross(z,f.xAxis)),x=unit(cross(y,z));
  return {id:f.id,frame:f.frame,xAxis:x,yAxis:y,zAxis:z};
 }
 const components=(f,h)=>[dot(f.xAxis,h),dot(f.yAxis,h),dot(f.zAxis,h)],global=(f,h)=>plus(plus(scale(f.xAxis,h[0]),scale(f.yAxis,h[1])),scale(f.zAxis,h[2]));
 function encode(f,h,tol){
  const v=unit(components(f,h)),rho=Math.hypot(v[0],v[1]),theta=Math.atan2(rho,v[2]),status=rho===0?"pole":rho<=tol?"ill-conditioned":"defined";
  let phi=null;if(status==="defined"){phi=Math.atan2(v[1],v[0]);if(phi<0)phi+=tau;if(phi>=tau)phi=0;if(Object.is(phi,-0))phi=0}
  return {localDirection:v,polarRadians:theta,azimuthRadians:phi,azimuthStatus:status,transverseMagnitude:rho};
 }
 function inspect(input){
  if(!exact(input,["reference","transit","orientation","minimumRelativeSpeedMPerS","poleTolerance"])||!finite(input.minimumRelativeSpeedMPerS)||input.minimumRelativeSpeedMPerS<0||!finite(input.poleTolerance)||input.poleTolerance<0||input.poleTolerance>0.01)return bad("entry-record");
  const f=frame(input.orientation);if(!f)return bad("orientation-domain");
  const p=P.evaluate({reference:input.reference,transit:input.transit,interaction:"kinematics"});if(p.status!=="ok")return R(p.status,{code:"pair-backend-rejected",backend:p});
  const {positionAngstrom:r,velocityMPerS:v,labRelativeSpeedMPerS:s,separationAngstrom:d}=p.relative;
  const h=s>input.minimumRelativeSpeedMPerS&&s>0?unit(v):null,radial=d>0?unit(r):null,forward=h?encode(f,h,input.poleTolerance):null,reverse=h?encode(f,scale(h,-1),input.poleTolerance):null;
  const along=h?dot(r,h):null,b=h?minus(r,scale(h,along)):null,t=h?-along*1e5/s:null;
  if(t!==null&&!finite(t))return bad("closest-approach-overflow","undefined");
  const approach=h&&radial?clamp(-dot(h,radial)):null;
  return R("ok",{method:"reciprocal-three-dimensional-entry-geometry",orientation:f,species:{reference:p.reference.species,transit:p.transit.species},relative:{positionAngstrom:r,velocityMPerS:v,labRelativeSpeedMPerS:s,separationAngstrom:d,directionStatus:h?"defined":s===0?"zero-relative-motion":"below-speed-threshold",radialStatus:radial?"defined":"coincident-centers"},entry:{transitRelativeToReference:forward,referenceRelativeToTransit:reverse,labDirection:h,reverseLabDirection:h?scale(h,-1):null,radialDirection:radial?encode(f,radial,input.poleTolerance):null,approachCosine:approach,approachAngleRadians:approach===null?null:Math.acos(approach),motionClass:approach===null?"undefined":approach>1e-12?"approaching":approach< -1e-12?"receding":"transverse"},linearGeometry:h?{signedAlongTrackAngstrom:along,impactVectorAngstrom:b,impactMagnitudeAngstrom:norm(b),reverseImpactVectorAngstrom:scale(b,-1),closestApproachTimeFs:t,futureClosestApproach:t>=0}:null,limitations:{sameLabTime:true,labAxesNotParticleRestFrame:true,photonRestFrameDefined:false,atomicOrientationPhysicallyMeasured:false,linearClosestApproachOnly:true,interactionsIncluded:false,certifiedFloatingPointBounds:false,originalQStrangeEntryFullyDefined:false}});
 }
 function decode(input){
  if(!exact(input,["orientation","direction"])||!exact(input.direction,["polarRadians","azimuthRadians"]))return bad("decode-record");
  const f=frame(input.orientation);if(!f)return bad("orientation-domain");
  const {polarRadians:t,azimuthRadians:p}=input.direction;
  if(!finite(t)||t<0||t>Math.PI)return bad("polar-domain");
  if(t===0||t===Math.PI){if(p!==null&&(!finite(p)||p<0||p>=tau))return bad("azimuth-domain");const local=[0,0,t===0?1:-1];return R("ok",{orientation:f,localDirection:local,labDirection:global(f,local),azimuthIgnored:true})}
  if(!finite(p)||p<0||p>=tau)return bad("azimuth-required-away-from-pole");
  const local=[Math.sin(t)*Math.cos(p),Math.sin(t)*Math.sin(p),Math.cos(t)];
  return R("ok",{orientation:f,localDirection:local,labDirection:unit(global(f,local)),azimuthIgnored:false});
 }
 return Object.freeze({inspect,decode});
}
export const {inspect,decode}=createEntry(K,P);
