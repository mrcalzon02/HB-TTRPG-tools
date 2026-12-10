// P02f reciprocal incident-basis spatial and directional transition diagnostics.
import * as K from './kernel.mjs';
import * as E from './particle-pair-evolution.mjs';
function createTransition(K,E){
 const {exact,integer,R,bad}=K,c=2997.92458,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,norm=v=>Math.hypot(...v),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),scale=(v,k)=>v.map(x=>x*k),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=v=>scale(v,1/norm(v)),clamp=x=>Math.max(-1,Math.min(1,x));
 function inspect(input){
  if(!exact(input,["evolution","minimumRelativeMomentumEVPerC","directionTolerance","maxForceEvaluations"])||!input.evolution||!integer(input.evolution.steps,1,4096)||!finite(input.minimumRelativeMomentumEVPerC)||input.minimumRelativeMomentumEVPerC<0||!finite(input.directionTolerance)||input.directionTolerance<0||input.directionTolerance>0.01||!integer(input.maxForceEvaluations,1,8194))return bad("transition-record");
  const t=input.evolution,planned=2*(t.steps+1);
  if(planned>input.maxForceEvaluations)return R("budget-exceeded",{code:"force-budget-preflight",requiredUpperBound:planned,actualForceEvaluations:0});
  const result=E.integrate(t);if(result.status!=="ok")return R(result.status,{code:"evolution-backend-rejected",backend:result});
  const {relativePositionAngstrom:r0,relativeMomentumEVPerC:w0,normal:N}=result.initial,mu=result.reducedMassEVPerC2,speed0=norm(w0),resolved=speed0>input.minimumRelativeMomentumEVPerC&&speed0>0,H=resolved?unit(w0):null;
  // Preserve the incident heading, orthogonalize the declared normal within P02b's tolerance.
  const B=H?unit(sub(N,scale(H,dot(N,H)))):null,T=H?unit(cross(H,B)):null;
  const axes=H?{longitudinal:H,normal:B,binormal:T}:null,reverseAxes=H?{longitudinal:scale(H,-1),normal:B,binormal:scale(T,-1)}:null;
  const decomposition=(v,axes)=>{const longitudinal=dot(v,axes.longitudinal),normal=dot(v,axes.normal),binormal=dot(v,axes.binormal),transverse=sub(v,scale(axes.longitudinal,longitudinal));return {vector:v,longitudinal,normal,binormal,transverseVector:transverse,transverseMagnitude:norm(transverse),magnitude:norm(v),reconstructionResidual:norm(sub(v,add(add(scale(axes.longitudinal,longitudinal),scale(axes.normal,normal)),scale(axes.binormal,binormal))))}};
  function direction(w,axis){
   const magnitude=norm(w);if(magnitude===0||magnitude<=input.minimumRelativeMomentumEVPerC)return {status:magnitude===0?"zero-relative-momentum":"below-momentum-threshold",unitVector:null,localDirection:null,polarRadians:null,azimuthRadians:null,azimuthStatus:"undefined"};
   const h=unit(w);if(!axis)return {status:"initial-heading-unresolved",unitVector:h,localDirection:null,polarRadians:null,azimuthRadians:null,azimuthStatus:"undefined"};
   const v=[dot(h,axis.normal),dot(h,axis.binormal),dot(h,axis.longitudinal)],rho=Math.hypot(v[0],v[1]);let phi=null;
   const azimuthStatus=rho===0?"pole":rho<=input.directionTolerance?"ill-conditioned":"defined";
   if(azimuthStatus==="defined"){phi=Math.atan2(v[1],v[0]);if(phi<0)phi+=2*Math.PI;if(phi>=2*Math.PI)phi=0;}
   return {status:"defined",unitVector:h,localDirection:v,polarRadians:Math.atan2(rho,v[2]),azimuthRadians:phi,azimuthStatus};
  }
  function describe(route){
   if(!route.checkpoints.length)return {status:route.status,stop:route.stop,checkpoints:[],final:null,summary:null};
   const first=route.checkpoints[0],points=route.checkpoints.map(p=>{
    const r=p.relative.positionAngstrom,w=p.relative.momentumEVPerC,dr=sub(r,r0),ballistic=scale(w0,c*p.timeFs/mu),residual=sub(dr,ballistic),dw=sub(w,w0),impA=sub(p.reference.momentumEVPerC,first.reference.momentumEVPerC),impB=sub(p.transit.momentumEVPerC,first.transit.momentumEVPerC);
    const forward=direction(w,axes),reverse=direction(scale(w,-1),reverseAxes),heading=H&&forward.status==="defined"?forward.unitVector:null;
    let turn=null;if(heading){const a=cross(H,heading),s=norm(a),d=clamp(dot(H,heading)),axisStatus=s<=input.directionTolerance?(d<0?"antipodal-axis-unresolved":"parallel-axis-unresolved"):"defined";turn={cosine:d,angleRadians:Math.atan2(s,d),axis:axisStatus==="defined"?unit(a):null,axisStatus,directionalClass:d< -input.directionTolerance?"reversed-longitudinal":d>input.directionTolerance?"forward-longitudinal":"near-transverse"}}
    return {step:p.step,timeFs:p.timeFs,relativeDisplacement:axes?decomposition(dr,axes):{vector:dr},reverseDisplacement:axes?decomposition(scale(dr,-1),reverseAxes):{vector:scale(dr,-1)},ballisticDisplacementAngstrom:ballistic,interactionResidual:axes?decomposition(residual,axes):{vector:residual},reverseInteractionResidual:axes?decomposition(scale(residual,-1),reverseAxes):{vector:scale(residual,-1)},entry:{forward,reverse},turn,impulse:{referenceEVPerC:impA,transitEVPerC:impB,relativeEVPerC:dw,pairMomentumResidualEVPerC:norm(add(impA,impB))},energyChange:{referenceEV:p.reference.kineticEV-first.reference.kineticEV,transitEV:p.transit.kineticEV-first.transit.kineticEV,potentialEV:p.potentialEV-first.potentialEV,totalEV:p.energyEV-first.energyEV}};
   });
   const turns=points.filter(p=>p.turn),max=f=>Math.max(...points.map(f)),turnSummary=turns.length?{maxObservedAngleRadians:Math.max(...turns.map(p=>p.turn.angleRadians)),minObservedCosine:Math.min(...turns.map(p=>p.turn.cosine)),reversalObserved:turns.some(p=>p.turn.directionalClass==="reversed-longitudinal"),unresolvedDirectionCheckpoints:points.length-turns.length}:null;
   return {status:route.status,stop:route.stop,checkpoints:points,final:route.final?points.at(-1):null,summary:{maxCheckpointDisplacementAngstrom:max(p=>norm(p.relativeDisplacement.vector)),maxCheckpointInteractionResidualAngstrom:max(p=>norm(p.interactionResidual.vector)),maxCheckpointAbsoluteLongitudinalResidualAngstrom:axes?max(p=>Math.abs(p.interactionResidual.longitudinal)):null,maxCheckpointTransverseResidualAngstrom:axes?max(p=>p.interactionResidual.transverseMagnitude):null,maxCheckpointRelativeImpulseEVPerC:max(p=>norm(p.impulse.relativeEVPerC)),maxCheckpointMomentumResidualEVPerC:max(p=>p.impulse.pairMomentumResidualEVPerC),direction:turnSummary}};
  }
  const direct=describe(result.direct),reduced=describe(result.reduced),actual=result.direct.forceEvaluations+result.reduced.forceEvaluations;if(actual>planned)throw Error("force accounting invariant");
  return R("ok",{method:"reciprocal-incident-basis-displacement-and-momentum-transition",initial:{headingStatus:resolved?"defined":speed0===0?"zero-relative-momentum":"below-momentum-threshold",relativeMomentumEVPerC:w0,relativePositionAngstrom:r0,axes,reverseAxes},direct,reduced,budget:{plannedForceEvaluations:planned,actualForceEvaluations:actual},evolution:result,limitations:{classicalRelativeMomentumDirection:true,ballisticBaselineUsesInitialRelativeVelocity:true,checkpointExtremaOnly:true,asymptoticOutgoingStateCertified:false,continuousReversalCertified:false,originalQDeltaReplaced:false,originalQCoherenceReplaced:false,physicalValidation:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createTransition(K,E);
