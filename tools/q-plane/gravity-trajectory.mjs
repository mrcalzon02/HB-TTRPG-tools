// N09b finite Newtonian trajectory comparison, numerical binary64 RK4.
import * as K from './kernel.mjs';
function createOrbit(K){
 const {exact,arr,label,integer,R,bad}=K;
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=v=>Math.hypot(...v),scale=(v,c)=>v.map(x=>x*c),plus=(a,b)=>a.map((x,i)=>x+b[i]),minus=(a,b)=>a.map((x,i)=>x-b[i]),finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,valid=(a,n)=>arr(a)&&a.length===n&&a.every(finite);
 function compareInternal(scope,input,projected=false,compactOnly=false){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["position","velocity","gravityCenter","coordinateCenter","scale","mu","duration","steps","sampleEvery","minimumRadius","minimumChartDenominator"]))return bad("record");
  const n=scope.dimension,b=n+1,{position:X0,velocity:v0,gravityCenter:G,coordinateCenter:C,scale:a,mu,duration,steps,sampleEvery,minimumRadius,minimumChartDenominator}=input;
  if(![X0,v0,G,C].every(v=>valid(v,n))||![a,mu,duration,minimumRadius,minimumChartDenominator].every(positive)||minimumChartDenominator>=2||!integer(steps,1,4096)||!integer(sampleEvery,1,steps)||steps%sampleEvery!==0||steps/sampleEvery>64)return bad("domain");
  const dt=duration/steps;if(!positive(dt))return bad("step-underflow");
  const fail=code=>{throw new Error(code)};
  function check(v){if(!v.every(finite))fail("nonfinite-numerical-state");return v}
  function field(X){const r=minus(X,G),rho=norm(r);if(!finite(rho))fail("nonfinite-numerical-state");if(rho<=minimumRadius)fail("gravity-radius-guard");return check(scale(r,-mu/rho/rho/rho))}
  // Fixed-chart reciprocal sphere embedding with normalized coordinates.
  function embed(X,v,w){
   const z=scale(minus(X,C),1/a),u=scale(v,1/a),acc=scale(w,1/a),d=1+dot(z,z),dd=2*dot(z,u),ddd=2*(dot(u,u)+dot(z,acc));
   const f=1/d,fd=-dd/d/d,fdd=2*dd*dd/d/d/d-ddd/d/d;
   const U=[...scale(z,-2*f),2*f-1],V=[...scale(plus(scale(u,f),scale(z,fd)),-2),2*fd],W=[...scale(plus(plus(scale(acc,f),scale(u,2*fd)),scale(z,fdd)),-2),2*fdd];
   check([...U,...V,...W]);return {U,V,W};
  }
  function recover(U,V){
   check([...U,...V]);const t=1+U[n];if(t<=minimumChartDenominator)fail("compact-source-infinity-guard");
   const x=scale(U.slice(0,n),-a/t),v=scale(plus(V.slice(0,n),scale(x,V[n]/a)),-a/t);
   return {X:check(plus(C,x)),v:check(v)};
  }
  function sourceRhs(y){const X=y.slice(0,n),v=y.slice(n);return [...v,...field(X)]}
  function compactRhs(y){const U=y.slice(0,b),V=y.slice(b),{X,v}=recover(U,V);return [...V,...embed(X,v,field(X)).W]}
  function rk4(y,rhs){const k1=rhs(y),k2=rhs(plus(y,scale(k1,dt/2))),k3=rhs(plus(y,scale(k2,dt/2))),k4=rhs(plus(y,scale(k3,dt)));return check(plus(y,scale(plus(plus(k1,scale(k2,2)),plus(scale(k3,2),k4)),dt/6)))}
  function invariants(X,v){
   const r=minus(X,G),rho=norm(r);field(X);const energy=dot(v,v)/2-mu/rho,L=[];
   for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)L.push(r[i]*v[j]-r[j]*v[i]);
   check([energy,...L]);return {energy,L,radius:rho};
  }
  let initial;
  try{initial=invariants(X0,v0)}catch(e){return R("undefined",{code:e.message,stage:"initial-physical-state"})}
  // Tangent lift of radial normalization: D(U/|U|) V.
  // Only accepted endpoints are projected, not intermediate RK4 stages.
  function project(y){
   const U=y.slice(0,b),V=y.slice(b),r=norm(U);
   if(!positive(r))fail("compact-projection-degenerate");
   const u=U.map(x=>x/r),v=minus(V,scale(u,dot(u,V))).map(x=>x/r);
   return check([...u,...v]);
  }
  function integrate(kind){
   const compact=kind!=="source",useProjection=kind==="projected",rhs=compact?compactRhs:sourceRhs;let y,step=0,evaluations=0,maxEnergyDrift=0,maxAngularDrift=0,maxSphereDefect=0,maxTangencyDefect=0,minRadius=Infinity,minDenominator=Infinity;
   const checkpoints=[];let projectionCount=0,maxPositionCorrection=0,maxVelocityCorrection=0,maxPreProjectionSphereDefect=0,maxPreProjectionTangencyDefect=0;
   function correct(y){const u=y.slice(0,b),v=y.slice(b),p=project(y);maxPositionCorrection=Math.max(maxPositionCorrection,norm(minus(u,p.slice(0,b))));maxVelocityCorrection=Math.max(maxVelocityCorrection,norm(minus(v,p.slice(b))));maxPreProjectionSphereDefect=Math.max(maxPreProjectionSphereDefect,Math.abs(dot(u,u)-1));maxPreProjectionTangencyDefect=Math.max(maxPreProjectionTangencyDefect,Math.abs(dot(u,v)));check([maxPositionCorrection,maxVelocityCorrection,maxPreProjectionSphereDefect,maxPreProjectionTangencyDefect]);projectionCount++;return p;}
   try{
    if(compact){const s=embed(X0,v0,field(X0));y=[...s.U,...s.V]}else y=[...X0,...v0];
    const counted=y=>{evaluations++;return rhs(y)};
    function observe(){
     let X,v;
     if(compact){const U=y.slice(0,b),V=y.slice(b),r=recover(U,V);X=r.X;v=r.v;maxSphereDefect=Math.max(maxSphereDefect,Math.abs(dot(U,U)-1));maxTangencyDefect=Math.max(maxTangencyDefect,Math.abs(dot(U,V)));minDenominator=Math.min(minDenominator,1+U[n]);}
     else{X=y.slice(0,n);v=y.slice(n)}
     const h=invariants(X,v);maxEnergyDrift=Math.max(maxEnergyDrift,Math.abs(h.energy-initial.energy));maxAngularDrift=Math.max(maxAngularDrift,norm(minus(h.L,initial.L)));minRadius=Math.min(minRadius,h.radius);
     check([maxEnergyDrift,maxAngularDrift,maxSphereDefect,maxTangencyDefect,minRadius]);
     if(step%sampleEvery===0)checkpoints.push({step,time:step*dt,position:X,velocity:v,specificEnergy:h.energy,radius:h.radius});
    }
    if(useProjection)y=correct(y);
    observe();
    for(step=1;step<=steps;step++){y=rk4(y,counted);if(useProjection)y=correct(y);observe()}
    return {status:"complete",stepsCompleted:steps,rhsEvaluations:evaluations,checkpoints,final:checkpoints.at(-1),diagnostics:{maxAcceptedSpecificEnergyDrift:maxEnergyDrift,maxAcceptedAngularMomentumDrift:maxAngularDrift,minAcceptedRadius:minRadius,maxAcceptedSphereDefect:compact?maxSphereDefect:null,maxAcceptedTangencyDefect:compact?maxTangencyDefect:null,minAcceptedChartDenominator:compact?minDenominator:null,...(useProjection?{projectionCount,maxPositionCorrection,maxVelocityCorrection,maxPreProjectionSphereDefect,maxPreProjectionTangencyDefect}:{})}};
   }catch(e){if(!["gravity-radius-guard","compact-source-infinity-guard","nonfinite-numerical-state","compact-projection-degenerate"].includes(e.message))throw e;return {status:"stopped",code:e.message,attemptedStep:step,rhsEvaluations:evaluations,checkpoints,final:null,diagnostics:null}}
  }
  if(compactOnly)return R("ok",{scope,input,stepSize:dt,compact:integrate("compact"),projected:integrate("projected"),method:"compact-routes-only-rk4"});
  const source=integrate("source"),compact=integrate("compact"),matched=source.checkpoints.slice(0,Math.min(source.checkpoints.length,compact.checkpoints.length)).map((p,i)=>({step:p.step,time:p.time,positionDifference:norm(minus(p.position,compact.checkpoints[i].position)),velocityDifference:norm(minus(p.velocity,compact.checkpoints[i].velocity))}));
  if(matched.some(v=>!finite(v.positionDifference)||!finite(v.velocityDifference)))return bad("comparison-overflow","undefined");
  const result={scope,method:"matched-fixed-step-rk4-binary64",input,stepSize:dt,source,compact,comparison:{status:source.status==="complete"&&compact.status==="complete"?"complete":"partial",matched,final:source.final&&compact.final?matched.at(-1):null},limitations:{certifiedErrorBounds:false,continuousCollisionClearanceCertified:false,compactConstraintsProjected:false,symplecticIntegrator:false,physicalValidation:false,movingFrameIncluded:false}};
  if(!projected)return R("ok",result);
  const corrected=integrate("projected");
  function compareRoutes(a,b){
   const matched=a.checkpoints.slice(0,Math.min(a.checkpoints.length,b.checkpoints.length)).map((p,i)=>({step:p.step,time:p.time,positionDifference:norm(minus(p.position,b.checkpoints[i].position)),velocityDifference:norm(minus(p.velocity,b.checkpoints[i].velocity))}));
   if(matched.some(v=>!finite(v.positionDifference)||!finite(v.velocityDifference)))return {status:"undefined",code:"comparison-overflow",matched:[],final:null};
   return {status:a.final&&b.final?"complete":"partial",matched,final:a.final&&b.final?matched.at(-1):null};
  }
  return R("ok",{...result,method:"matched-rk4-with-optional-endpoint-tangent-lift-projection",projected:corrected,projectedComparison:{source:compareRoutes(source,corrected),unprojected:compareRoutes(compact,corrected)},projection:{method:"radial-normalization-tangent-lift",initialAndAcceptedEndpoints:true,intermediateStagesProjected:false,exactArithmetic:false,physicalAccuracyGuaranteed:false},limitations:{...result.limitations,compactConstraintsProjected:true,projectionSymplecticCertified:false}});
 }
 function compare(scope,input){return compareInternal(scope,input,false)}
 function compareProjected(scope,input){return compareInternal(scope,input,true)}
 function compactRoutes(scope,input){return compareInternal(scope,input,true,true)}
 return Object.freeze({compare,compareProjected,compactRoutes});
}
export const {compare,compareProjected,compactRoutes}=createOrbit(K);
