// P02b reciprocal two-body evolution and relative measurement controls.
import * as K from './kernel.mjs';
import * as P from './particle-pair-interaction.mjs';
function createPairEvolution(K,P){
 const {exact,integer,R,bad}=K,c=2997.92458,finite=x=>typeof x==="number"&&Number.isFinite(x),pos=x=>finite(x)&&x>0,vec=x=>Array.isArray(x)&&x.length===3&&x.every(finite),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>Math.hypot(...a),plus=(a,b)=>a.map((x,i)=>x+b[i]),minus=(a,b)=>a.map((x,i)=>x-b[i]),scale=(a,k)=>a.map(x=>x*k),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dist=(a,b)=>norm(minus(a,b));
 function integrate(input){
  if(!exact(input,["reference","transit","interaction","durationFs","steps","sampleEvery","normal","minimumHeadingCosine"])||!["point-coulomb","zbl-repulsion"].includes(input.interaction)||!pos(input.durationFs)||!integer(input.steps,1,4096)||!integer(input.sampleEvery,1,input.steps)||input.steps%input.sampleEvery||input.steps/input.sampleEvery>64||!vec(input.normal)||Math.abs(norm(input.normal)-1)>1e-12||!pos(input.minimumHeadingCosine)||input.minimumHeadingCosine>1)return bad("evolution-record");
  const {reference:A,transit:B,interaction,durationFs,steps,sampleEvery,normal:N,minimumHeadingCosine:threshold}=input,dt=durationFs/steps;
  if(!pos(dt))return bad("step-underflow");
  const initial=P.evaluate({reference:A,transit:B,interaction});
  if(initial.status!=="ok")return R(initial.status,{code:"initial-pair-rejected",backend:initial});
  if(initial.interaction.status!=="ok")return R("unsupported",{code:"initial-interaction-rejected",backend:initial.interaction});
  const m=initial.reference.restEnergyEV,n=initial.transit.restEnergyEV,M=m+n,mu=m*n/M;
  if(!(m>0&&n>0))return bad("massive-pair-required","unsupported");
  const x=A.positionAngstrom.slice(),y=B.positionAngstrom.slice(),p=A.momentumEVPerC.slice(),q=B.momentumEVPerC.slice(),r0=minus(y,x),relativeMomentum0=scale(minus(scale(q,1/n),scale(p,1/m)),mu),total=plus(p,q),center0=plus(scale(x,m/M),scale(y,n/M)),centerVelocity=scale(total,c/M),H=norm(relativeMomentum0)>0?scale(relativeMomentum0,1/norm(relativeMomentum0)):null;
  if(H&&Math.abs(dot(H,N))>1e-12)return bad("normal-not-perpendicular-to-initial-relative-heading");
  const entry=H?{approachCosine:-dot(r0,H)/norm(r0),angleFromInwardRadialRadians:Math.acos(Math.max(-1,Math.min(1,-dot(r0,H)/norm(r0))))}:null;
  const fail=code=>{throw Error(code)},guard=(X,Y,p,q)=>{if(![X,Y,p,q].every(vec))fail("nonfinite-state");if(norm(p)/m>0.01||norm(q)/n>0.01)fail("classical-speed-guard")};
  const initialEnergy=dot(p,p)/(2*m)+dot(q,q)/(2*n)+initial.interaction.potentialEV,initialL=cross(r0,relativeMomentum0);
  function route(kind){
   const relative=kind==="reduced-relative";let X=x.slice(),Y=y.slice(),P1=p.slice(),P2=q.slice(),r=r0.slice(),w=relativeMomentum0.slice(),F=null,U=null,step=0,completed=0,evaluations=0,stop=null;
   let maxEnergy=0,maxMomentum=0,maxL=0,maxCenter=0,minSeparation=Infinity,maxDelta=0,maxOwnA=0,maxOwnB=0,minCos=H?1:null,firstSampledLoss=null,previousAdherent=H?true:null,lastAcceptedTime=0;
   const checkpoints=[];
   function reconstruct(t){
    const C=plus(center0,scale(centerVelocity,t));
    X=minus(C,scale(r,n/M));Y=plus(C,scale(r,m/M));P1=minus(scale(total,m/M),w);P2=plus(scale(total,n/M),w);
   }
   function force(){
    guard(X,Y,P1,P2);evaluations++;
    const h=P.evaluate({reference:{species:A.species,positionAngstrom:X,momentumEVPerC:P1},transit:{species:B.species,positionAngstrom:Y,momentumEVPerC:P2},interaction});
    if(h.status!=="ok")fail("pair-backend:"+h.code);
    if(h.interaction.status!=="ok")fail("interaction:"+h.interaction.code);
    F=h.interaction.forceOnTransitEVPerAngstrom;U=h.interaction.potentialEV;
   }
   function observe(t){
    guard(X,Y,P1,P2);
    const rr=relative?r:minus(Y,X),ww=relative?w:scale(minus(scale(P2,1/n),scale(P1,1/m)),mu),dx=minus(rr,r0),delta=dot(dx,N),aDelta=dot(minus(X,x),N),bDelta=dot(minus(Y,y),N),cos=H&&norm(ww)>0?Math.max(-1,Math.min(1,dot(H,ww)/norm(ww))):null,adherent=cos!==null?cos>=threshold:null;
    const energy=dot(P1,P1)/(2*m)+dot(P2,P2)/(2*n)+U,C=plus(scale(X,m/M),scale(Y,n/M)),separation=norm(rr),L=cross(rr,ww),kineticA=dot(P1,P1)/(2*m),kineticB=dot(P2,P2)/(2*n);
    if(![energy,separation,delta,aDelta,bDelta,...L].every(finite))fail("nonfinite-state");
    maxEnergy=Math.max(maxEnergy,Math.abs(energy-initialEnergy));maxMomentum=Math.max(maxMomentum,dist(plus(P1,P2),total));maxL=Math.max(maxL,dist(L,initialL));maxCenter=Math.max(maxCenter,dist(C,plus(center0,scale(centerVelocity,t))));minSeparation=Math.min(minSeparation,separation);maxDelta=Math.max(maxDelta,Math.abs(delta));maxOwnA=Math.max(maxOwnA,Math.abs(aDelta));maxOwnB=Math.max(maxOwnB,Math.abs(bDelta));if(cos!==null)minCos=Math.min(minCos,cos);
    if(H&&firstSampledLoss===null&&adherent===false)firstSampledLoss={previousAcceptedTimeFs:lastAcceptedTime,observedTimeFs:t,previousAdherent};
    previousAdherent=adherent;lastAcceptedTime=t;
    if(step%sampleEvery===0)checkpoints.push({step,timeFs:t,reference:{positionAngstrom:X,momentumEVPerC:P1,kineticEV:kineticA,signedLabDisplacementAngstrom:aDelta},transit:{positionAngstrom:Y,momentumEVPerC:P2,kineticEV:kineticB,signedLabDisplacementAngstrom:bDelta},relative:{positionAngstrom:rr,momentumEVPerC:ww,separationAngstrom:separation,signedDeltaTransitRelativeToReferenceAngstrom:delta,signedDeltaReferenceRelativeToTransitAngstrom:-delta,headingCosine:cos,adherent},energyEV:energy,potentialEV:U});
   }
   try{
    if(relative)reconstruct(0);force();observe(0);
    for(step=1;step<=steps;step++){
     const h=c*dt/2,t=step*dt;
     if(relative){w=plus(w,scale(F,h));r=plus(r,scale(w,c*dt/mu));reconstruct(t);force();w=plus(w,scale(F,h));reconstruct(t)}
     else{P1=minus(P1,scale(F,h));P2=plus(P2,scale(F,h));X=plus(X,scale(P1,c*dt/m));Y=plus(Y,scale(P2,c*dt/n));force();P1=minus(P1,scale(F,h));P2=plus(P2,scale(F,h))}
     observe(t);completed=step;
    }
   }catch(e){if(!["nonfinite-state","classical-speed-guard"].includes(e.message)&&!e.message.startsWith("interaction:")&&!e.message.startsWith("pair-backend:"))throw e;stop={code:e.message,attemptedStep:step}}
   return {status:stop?"stopped":"complete",stop,stepsCompleted:completed,forceEvaluations:evaluations,checkpoints,final:stop?null:checkpoints.at(-1),diagnostics:checkpoints.length?{maxAcceptedEnergyDriftEV:maxEnergy,maxAcceptedTotalMomentumDriftEVPerC:maxMomentum,maxAcceptedRelativeAngularMomentumDriftAngstromEVPerC:maxL,maxAcceptedCenterOfMassDeviationAngstrom:maxCenter,minAcceptedSeparationAngstrom:minSeparation,maxAcceptedAbsoluteRelativeDeltaAngstrom:maxDelta,maxAcceptedAbsoluteReferenceLabDisplacementAngstrom:maxOwnA,maxAcceptedAbsoluteTransitLabDisplacementAngstrom:maxOwnB,minAcceptedHeadingCosine:minCos,firstObservedNonadherence:firstSampledLoss}:null};
  }
  const direct=route("direct-pair"),reduced=route("reduced-relative"),matched=direct.checkpoints.slice(0,Math.min(direct.checkpoints.length,reduced.checkpoints.length)).map((a,i)=>{const b=reduced.checkpoints[i];return {step:a.step,timeFs:a.timeFs,referencePositionDifferenceAngstrom:dist(a.reference.positionAngstrom,b.reference.positionAngstrom),transitPositionDifferenceAngstrom:dist(a.transit.positionAngstrom,b.transit.positionAngstrom),referenceMomentumDifferenceEVPerC:dist(a.reference.momentumEVPerC,b.reference.momentumEVPerC),transitMomentumDifferenceEVPerC:dist(a.transit.momentumEVPerC,b.transit.momentumEVPerC),relativePositionDifferenceAngstrom:dist(a.relative.positionAngstrom,b.relative.positionAngstrom)}});
  return R("ok",{method:"classical-reciprocal-kick-drift-kick",input,units:{position:"angstrom",momentum:"eV/c",mass:"eV/c^2",time:"fs",energy:"eV"},reducedMassEVPerC2:mu,initial:{relativePositionAngstrom:r0,relativeMomentumEVPerC:relativeMomentum0,totalMomentumEVPerC:total,centerOfMassAngstrom:center0,entry,heading:H,normal:N},direct,reduced,comparison:{status:direct.final&&reduced.final?"complete":"partial",matched},limitations:{nonrelativistic:true,sharedForceModel:true,independentPhysicalModel:false,continuousClearanceCertified:false,continuousDeltaExtremaCertified:false,firstNonadherenceCertified:false,originalQCoherenceReplaced:false,electronicExcitationIncluded:false,nuclearReactionIncluded:false,physicalValidation:false}});
 }
 return Object.freeze({integrate});
}
export const {integrate}=createPairEvolution(K,P);
