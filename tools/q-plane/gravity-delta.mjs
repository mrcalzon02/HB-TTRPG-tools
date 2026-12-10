// N09e gravitational trajectory reconstruction and Delta diagnostics.
import * as K from './kernel.mjs';
import * as O from './gravity-trajectory.mjs';
import * as D from './delta-adherence.mjs';
function createGravityDelta(K,O,D){
 const {rat,add,sub,mul,div,cmp,fmt,parseRational,exact,integer,R,bad}=K,Z=rat(0n),T=rat(2n),Three=rat(3n),q=x=>parseRational(x),min=(a,b)=>cmp(a,b)<=0?a:b,max=(a,b)=>cmp(a,b)>=0?a:b;
 // Exact interpretation of the binary64 bit pattern, not its rounded decimal rendering.
 function binary(x){const v=new DataView(new ArrayBuffer(8));v.setFloat64(0,x,false);const b=v.getBigUint64(0,false),e=Number((b>>52n)&2047n),f=b&((1n<<52n)-1n),sign=(b>>63n)?-1n:1n;if(e===2047)throw Error("nonfinite checkpoint");const m=sign*(e?((1n<<52n)+f):f),shift=(e?e-1023:-1022)-52;return shift>=0?rat(m<<BigInt(shift)):rat(m,1n<<BigInt(-shift))}
 function reconstruct(scope,checkpoints,reference,threshold,depth){
  if(checkpoints.length<2)return {status:"insufficient-checkpoints",segments:[],bounds:null,horizon:null};
  let segments=[],lower=null,upper=null,al=null,ah=null,prefix=q("0"),open=true,failure=null;
  const tStart=binary(checkpoints[0].time);
  for(let i=0;i<checkpoints.length-1;i++){
   const left=checkpoints[i],right=checkpoints[i+1],t0=binary(left.time),t1=binary(right.time),dt=sub(t1,t0),elapsed=sub(t0,tStart);
   if(cmp(dt,Z)<=0)return {status:"checkpoint-time-not-increasing",segments,bounds:null,horizon:null};
   const coefficients=left.position.map((x,j)=>{
    const a=binary(x),b=binary(right.position[j]),h=mul(dt,binary(left.velocity[j])),k=mul(dt,binary(right.velocity[j])),d=sub(b,a);
    return [a,h,sub(sub(mul(Three,d),mul(T,h)),k),sub(add(h,k),mul(T,d))].map(fmt);
   });
   const duration=fmt(dt),zeros=Array(scope.dimension).fill("0");
   if([duration,...coefficients.flat()].some(x=>x.length>96))return {status:"derived-rational-adapter-domain",failedSegment:i,segments,bounds:null,horizon:null};
   const r=D.inspect(scope,{duration,coefficients,reference,positionError:zeros,velocityError:zeros,minimumCosineSquared:threshold},depth);
   if(r.status!=="ok")return {status:"reconstruction-backend-rejected",failedSegment:i,backend:r,segments,bounds:null,horizon:null};
   const [l,u]=r.signedMaximumDeltaBoundsClosed.map(q),[a,b]=r.maximumAbsoluteDeltaSquaredBoundsClosed.map(q),h=r.adherenceHorizon;
   lower=lower===null?l:max(lower,l);upper=upper===null?u:max(upper,u);al=al===null?a:max(al,a);ah=ah===null?b:max(ah,b);
   if(open){prefix=add(elapsed,q(h.guaranteedAdherentPrefixEnd));if(h.status!=="guaranteed-through-observation")open=false;}
   if(failure===null&&h.firstNonadherenceElapsedBoundsClosed!==null)failure=add(elapsed,q(h.firstNonadherenceElapsedBoundsClosed[1]));
   segments.push({index:i,steps:[left.step,right.step],elapsedIntervalClosed:[fmt(elapsed),fmt(sub(t1,tStart))],duration,coefficients,signedMaximumDeltaBoundsClosed:r.signedMaximumDeltaBoundsClosed,maximumAbsoluteDeltaSquaredBoundsClosed:r.maximumAbsoluteDeltaSquaredBoundsClosed,candidateSignedPeakIntervals:r.candidateSignedPeakIntervals.map(([l,u])=>[fmt(add(elapsed,mul(dt,q(l)))),fmt(add(elapsed,mul(dt,q(u))))]),adherenceHorizon:h});
  }
  const end=sub(binary(checkpoints.at(-1).time),tStart),peak=segments.filter(s=>cmp(q(s.signedMaximumDeltaBoundsClosed[1]),lower)>=0).flatMap(s=>s.candidateSignedPeakIntervals);
  return {status:"certified-reconstruction",segments,bounds:{signedMaximumDeltaBoundsClosed:[fmt(lower),fmt(upper)],maximumAbsoluteDeltaSquaredBoundsClosed:[fmt(al),fmt(ah)],candidateSignedPeakElapsedIntervalsClosed:peak},horizon:{status:open?"guaranteed-through-reconstruction":failure!==null?"bounded-first-nonadherence":"unresolved-no-certified-failure",guaranteedAdherentPrefixEnd:fmt(prefix),firstNonadherenceElapsedBoundsClosed:failure===null?null:[fmt(prefix),fmt(failure)],reconstructedDuration:fmt(end),initialStatus:segments[0].adherenceHorizon.initialStatus}};
 }
 function inspect(scope,input){
  if(!exact(input,["trajectory","reference","minimumCosineSquared","depth"])||!integer(input.depth,0,6))return bad("gravity-delta-record");
  if(!scope||!integer(scope.dimension,2,32))return bad("scope");
  // Reuse geometry and threshold validation even when no trajectory checkpoint survives.
  const zeros=Array(scope.dimension).fill("0"),probe=D.inspect(scope,{duration:"1",coefficients:zeros.map(x=>[x]),reference:input.reference,positionError:zeros,velocityError:zeros,minimumCosineSquared:input.minimumCosineSquared},0);
  if(probe.status!=="ok")return probe;
  const orbit=O.compare(scope,input.trajectory);if(orbit.status!=="ok")return orbit;
  const source=reconstruct(scope,orbit.source.checkpoints,probe.reference,probe.minimumCosineSquared,input.depth),compact=reconstruct(scope,orbit.compact.checkpoints,probe.reference,probe.minimumCosineSquared,input.depth);
  return R("ok",{scope,reference:probe.reference,minimumCosineSquared:probe.minimumCosineSquared,depth:input.depth,method:"binary64-orbit-exact-hermite-reconstruction",orbit,source,compact,limitations:{reconstructionBoundsCertified:true,physicalTrajectoryBoundsCertified:false,interpolationErrorBoundAvailable:false,integratorErrorBoundAvailable:false,continuousCollisionClearanceCertified:false,originalQDeltaReplaced:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createGravityDelta(K,O,D);
