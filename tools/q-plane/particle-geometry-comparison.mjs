// P02e comparative entry, evolution and effective-potential turning controls.
import * as K from './kernel.mjs';
import * as P from './particle-pair-interaction.mjs';
import * as E from './particle-pair-evolution.mjs';
import * as S from './particle-strange-entry.mjs';
function createGeometryComparison(K,P,E,S){
 const {exact,integer,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>Math.hypot(...a),sub=(a,b)=>a.map((x,i)=>x-b[i]),scale=(a,k)=>a.map(x=>x*k),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],clamp=x=>Math.max(-1,Math.min(1,x));
 function inspect(input){
  if(!exact(input,["evolution","orientation","poleTolerance","minimumRelativeSpeedMPerS","turningIterations","maxForceEvaluations"])||!integer(input.turningIterations,8,48)||!integer(input.maxForceEvaluations,1,8194)||!input.evolution||!integer(input.evolution.steps,1,4096))return bad("comparison-record");
  const t=input.evolution,planned=2*(t.steps+1);
  if(planned>input.maxForceEvaluations)return R("budget-exceeded",{code:"force-budget-preflight",requiredUpperBound:planned,actualForceEvaluations:0});
  const s=S.inspect({reference:t.reference,transit:t.transit,orientation:input.orientation,poleTolerance:input.poleTolerance,minimumRelativeSpeedMPerS:input.minimumRelativeSpeedMPerS});
  if(s.status!=="ok")return R(s.status,{code:"entry-backend-rejected",backend:s});
  const h=E.integrate(t);if(h.status!=="ok")return R(h.status,{code:"evolution-backend-rejected",backend:h});
  const d=h.direct,r=h.reduced,actual=d.forceEvaluations+r.forceEvaluations,initial=d.checkpoints[0];
  if(actual>planned)throw Error("force accounting invariant");
  let calls=0,turning={status:"not-evaluated",reason:"initial-state-not-accepted"};
  if(initial){
   const q=h.initial.relativeMomentumEVPerC,x=h.initial.relativePositionAngstrom,mu=h.reducedMassEVPerC2,L2=dot(cross(x,q),cross(x,q)),energy=dot(q,q)/(2*mu)+initial.potentialEV;
   const approach=dot(x,q)<0,repulsive=initial.potentialEV>0;
   turning={status:"not-evaluated",reason:!approach?"initial-relative-motion-not-inward":!repulsive?"repulsive-model-required":"root-not-bracketed"};
   if(approach&&repulsive){
    // Evaluate the same central potential independently of the evolving positions.
    function effective(radius){
     calls++;const a=P.evaluate({reference:{species:t.reference.species,positionAngstrom:[0,0,0],momentumEVPerC:[0,0,0]},transit:{species:t.transit.species,positionAngstrom:[radius,0,0],momentumEVPerC:[0,0,0]},interaction:t.interaction});
     if(a.status!=="ok"||a.interaction.status!=="ok")return null;
     return a.interaction.potentialEV+L2/(2*mu*radius*radius)-energy;
    }
    let lo=0.001,hi=norm(x);
    if(hi>lo){
     let a=effective(lo),b=effective(hi);
     if(a!==null&&b!==null&&a>=0&&b<=0){
      let used=0;
      for(;used<input.turningIterations;used++){const mid=lo+(hi-lo)/2;if(mid===lo||mid===hi)break;const f=effective(mid);if(f===null)break;if(f>=0){lo=mid;a=f}else{hi=mid;b=f}}
      turning={status:"numerically-bracketed",radiusIntervalAngstrom:[lo,hi],effectiveEnergyResidualEV:[a,b],relativeEnergyEV:energy,relativeAngularMomentumSquared:L2,iterations:used,certified:false};
     }
    }
   }
  }
  function observations(route){
   if(!route.checkpoints.length)return null;
   const pts=route.checkpoints,minimum=pts.reduce((a,b)=>a.relative.separationAngstrom<=b.relative.separationAngstrom?a:b);
   const radial=pts.map(p=>dot(p.relative.positionAngstrom,p.relative.momentumEVPerC));
   let bracket=null;
   for(let j=1;j<pts.length;j++)if(radial[j-1]<0&&radial[j]>=0){bracket={timeIntervalFs:[pts[j-1].timeFs,pts[j].timeFs],sampledRadialProducts:[radial[j-1],radial[j]]};break}
   const endpoint=route.final,heading=h.initial.heading;
   return {status:route.status,minimumAcceptedSeparationAngstrom:route.diagnostics.minAcceptedSeparationAngstrom,minimumCheckpointSeparationAngstrom:minimum.relative.separationAngstrom,minimumCheckpointTimeFs:minimum.timeFs,observedRadialTurn:bracket,relativeDeltaMaxAngstrom:route.diagnostics.maxAcceptedAbsoluteRelativeDeltaAngstrom,finalDirectionChangeRadians:endpoint&&heading&&norm(endpoint.relative.momentumEVPerC)>0?Math.acos(clamp(dot(heading,endpoint.relative.momentumEVPerC)/norm(endpoint.relative.momentumEVPerC))):null,referenceKineticChangeEV:endpoint?endpoint.reference.kineticEV-pts[0].reference.kineticEV:null,transitKineticChangeEV:endpoint?endpoint.transit.kineticEV-pts[0].transit.kineticEV:null,potentialChangeEV:endpoint?endpoint.potentialEV-pts[0].potentialEV:null};
  }
  const observed=observations(d),reduced=observations(r),impact=s.linearGeometry?.impactMagnitudeAngstrom??null;
  return R("ok",{method:"entry-versus-numerical-interaction-versus-effective-potential",entry:s,turning,observed,reduced,comparison:{observedMinusLinearImpactAngstrom:observed&&impact!==null?observed.minimumAcceptedSeparationAngstrom-impact:null,observedMinusPredictedTurningAngstrom:observed&&turning.status==="numerically-bracketed"&&observed.observedRadialTurn?observed.minimumAcceptedSeparationAngstrom-(turning.radiusIntervalAngstrom[0]+turning.radiusIntervalAngstrom[1])/2:null,directReducedMinimumDifferenceAngstrom:observed&&reduced?Math.abs(observed.minimumAcceptedSeparationAngstrom-reduced.minimumAcceptedSeparationAngstrom):null},budget:{plannedForceEvaluations:planned,actualForceEvaluations:actual,potentialEvaluations:calls,potentialEvaluationUpperBound:input.turningIterations+2},evolution:h,limitations:{sharedCentralPotential:true,independentPhysicalValidation:false,turningBracketCertified:false,continuousMinimumCertified:false,observedRadialTurnIsSampled:true,linearImpactIsForceFreeExtrapolation:true,asymptoticScatteringAngleIncluded:false}});
 }
 return Object.freeze({inspect});
}
export const {inspect}=createGeometryComparison(K,P,E,S);
