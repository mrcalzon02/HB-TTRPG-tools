import * as K from '../tools/q-plane/kernel.mjs';
import * as M from '../tools/q-plane/gravity-trajectory.mjs';
// Frozen N09b baseline, prior to projection integration.
// N09b finite Newtonian trajectory comparison, numerical binary64 RK4.

function createLegacyOrbit(K){
 const {exact,arr,label,integer,R,bad}=K;
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=v=>Math.hypot(...v),scale=(v,c)=>v.map(x=>x*c),plus=(a,b)=>a.map((x,i)=>x+b[i]),minus=(a,b)=>a.map((x,i)=>x-b[i]),finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,valid=(a,n)=>arr(a)&&a.length===n&&a.every(finite);
 function compare(scope,input){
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
  function integrate(kind){
   const compact=kind==="compact",rhs=compact?compactRhs:sourceRhs;let y,step=0,evaluations=0,maxEnergyDrift=0,maxAngularDrift=0,maxSphereDefect=0,maxTangencyDefect=0,minRadius=Infinity,minDenominator=Infinity;
   const checkpoints=[];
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
    observe();
    for(step=1;step<=steps;step++){y=rk4(y,counted);observe()}
    return {status:"complete",stepsCompleted:steps,rhsEvaluations:evaluations,checkpoints,final:checkpoints.at(-1),diagnostics:{maxAcceptedSpecificEnergyDrift:maxEnergyDrift,maxAcceptedAngularMomentumDrift:maxAngularDrift,minAcceptedRadius:minRadius,maxAcceptedSphereDefect:compact?maxSphereDefect:null,maxAcceptedTangencyDefect:compact?maxTangencyDefect:null,minAcceptedChartDenominator:compact?minDenominator:null}};
   }catch(e){if(!["gravity-radius-guard","compact-source-infinity-guard","nonfinite-numerical-state"].includes(e.message))throw e;return {status:"stopped",code:e.message,attemptedStep:step,rhsEvaluations:evaluations,checkpoints,final:null,diagnostics:null}}
  }
  const source=integrate("source"),compact=integrate("compact"),matched=source.checkpoints.slice(0,Math.min(source.checkpoints.length,compact.checkpoints.length)).map((p,i)=>({step:p.step,time:p.time,positionDifference:norm(minus(p.position,compact.checkpoints[i].position)),velocityDifference:norm(minus(p.velocity,compact.checkpoints[i].velocity))}));
  if(matched.some(v=>!finite(v.positionDifference)||!finite(v.velocityDifference)))return bad("comparison-overflow","undefined");
  return R("ok",{scope,method:"matched-fixed-step-rk4-binary64",input,stepSize:dt,source,compact,comparison:{status:source.status==="complete"&&compact.status==="complete"?"complete":"partial",matched,final:source.final&&compact.final?matched.at(-1):null},limitations:{certifiedErrorBounds:false,continuousCollisionClearanceCertified:false,compactConstraintsProjected:false,symplecticIntegrator:false,physicalValidation:false,movingFrameIncluded:false}});
 }
 return Object.freeze({compare});
}


function verify(K,M,Old){
 const counts={};function check(k,b){if(!b)throw Error(k);counts[k]=(counts[k]??0)+1}
 const norm=v=>Math.hypot(...v),dist=(a,b)=>norm(a.map((x,i)=>x-b[i])),scope=n=>({id:"N09f",frame:"inertial",unit:"normalized",dimension:n}),zeros=n=>Array(n).fill(0);
 const input=(n,steps,C,a=1,kind="circle")=>({position:[1,...zeros(n-1)],velocity:[0,kind==="circle"?1:0.7,...zeros(n-2)],gravityCenter:zeros(n),coordinateCenter:C,scale:a,mu:1,duration:kind==="circle"?Math.PI/2:0.8,steps,sampleEvery:steps/8,minimumRadius:1e-8,minimumChartDenominator:1e-10});
 const metrics=[],summary={physicalErrorImproved:0,physicalErrorWorsened:0,physicalErrorEqual:0,energyImproved:0,energyWorsened:0,energyEqual:0};let fixtures=0;
 for(const n of [2,3,4,8,16,32])for(const center of ["gravity","start-pole","end-pole"]){
  const C=zeros(n);if(center==="start-pole")C[0]=1;if(center==="end-pole")C[1]=1;
  const target=[0,1,...zeros(n-2)],vel=[-1,...zeros(n-1)],rows=[];
  for(const steps of [32,64,128]){
   fixtures++;const i=input(n,steps,C),h=M.compareProjected(scope(n),i),s=h.source,c=h.compact,p=h.projected,old=Old.compare(scope(n),i);
   check("all routes complete",h.status==="ok"&&p.status==="complete"&&h.comparison.status==="complete");check("baseline byte equivalence",JSON.stringify(M.compare(scope(n),i))===JSON.stringify(old)&&JSON.stringify(h.source)===JSON.stringify(old.source)&&JSON.stringify(h.compact)===JSON.stringify(old.compact));
   check("matched rhs count",s.rhsEvaluations===4*steps&&c.rhsEvaluations===4*steps&&p.rhsEvaluations===4*steps);check("projection accounting",p.diagnostics.projectionCount===steps+1);
   check("sphere defect near roundoff",p.diagnostics.maxAcceptedSphereDefect<3e-15);check("tangent defect near roundoff",p.diagnostics.maxAcceptedTangencyDefect<3e-15);
   check("projection improves sphere constraint",p.diagnostics.maxAcceptedSphereDefect<c.diagnostics.maxAcceptedSphereDefect);check("projection improves tangent constraint",p.diagnostics.maxAcceptedTangencyDefect<c.diagnostics.maxAcceptedTangencyDefect);
   check("finite correction diagnostics",p.diagnostics.maxPositionCorrection>0&&p.diagnostics.maxVelocityCorrection>0);
   const se=dist(s.final.position,target)+dist(s.final.velocity,vel),ce=dist(c.final.position,target)+dist(c.final.velocity,vel),pe=dist(p.final.position,target)+dist(p.final.velocity,vel);
   check("analytic projected trajectory proximity",pe<1e-4);check("aligned comparison",h.projectedComparison.source.matched.length===9&&h.projectedComparison.unprojected.final.step===steps);
   check("no physical guarantee",!h.projection.physicalAccuracyGuaranteed&&!h.limitations.projectionSymplecticCertified&&!h.limitations.certifiedErrorBounds);
   summary[pe<ce?"physicalErrorImproved":pe>ce?"physicalErrorWorsened":"physicalErrorEqual"]++;
   const en=p.diagnostics.maxAcceptedSpecificEnergyDrift,eu=c.diagnostics.maxAcceptedSpecificEnergyDrift;summary[en<eu?"energyImproved":en>eu?"energyWorsened":"energyEqual"]++;
   rows.push({steps,sourceError:se,unprojectedError:ce,projectedError:pe,unprojectedEnergyDrift:eu,projectedEnergyDrift:en,unprojectedSphere:c.diagnostics.maxAcceptedSphereDefect,projectedSphere:p.diagnostics.maxAcceptedSphereDefect,unprojectedTangent:c.diagnostics.maxAcceptedTangencyDefect,projectedTangent:p.diagnostics.maxAcceptedTangencyDefect});
  }
  for(let j=1;j<rows.length;j++){const ratio=rows[j-1].projectedError/rows[j].projectedError;check("projected fourth order control",ratio>9&&ratio<28)}
  if(n===2)metrics.push({center,rows});
 }
 // Eccentric finite trajectories, varying scales: finer conventional reference is numerical, not exact.
 const eccentric=[];
 for(const a of [0.5,1,2])for(const C of [[0,0],[1,0],[-1,1]]){
  const i=input(2,64,C,a,"eccentric"),h=M.compareProjected(scope(2),i),ref=M.compare(scope(2),{...i,steps:1024,sampleEvery:128}).source.final;
  check("eccentric routes complete",h.projected.status==="complete"&&h.compact.status==="complete"&&!!ref);
  const err=r=>dist(r.final.position,ref.position)+dist(r.final.velocity,ref.velocity),u=err(h.compact),p=err(h.projected);
  check("eccentric projected proximity",p<1e-4);check("eccentric constraint preservation",h.projected.diagnostics.maxAcceptedSphereDefect<3e-15&&h.projected.diagnostics.maxAcceptedTangencyDefect<1e-14);
  eccentric.push({scale:a,center:C,unprojectedError:u,projectedError:p,improved:p<u});
 }
 const i=input(2,32,[0,0]),s=scope(2);
 const guard=M.compareProjected(s,{...i,coordinateCenter:[1000,0],minimumChartDenominator:0.001});check("independent partial routes",guard.source.status==="complete"&&guard.compact.status==="stopped"&&guard.projected.status==="stopped"&&guard.projected.code==="compact-source-infinity-guard"&&guard.projectedComparison.source.status==="partial");
 const rad=M.compareProjected(s,{...i,velocity:[-1,0],duration:0.5,minimumRadius:0.8});check("physical radius guard",rad.projected.status==="stopped"&&rad.projected.code==="gravity-radius-guard");check("initial collision rejected",M.compareProjected(s,{...i,position:[0,0]}).code==="gravity-radius-guard");check("invalid input rejected",M.compareProjected(s,{...i,steps:0}).status==="invalid");check("deterministic projected output",JSON.stringify(M.compareProjected(s,i))===JSON.stringify(M.compareProjected(s,i)));
 return {fixtures,eccentricFixtures:eccentric.length,counts,assertions:Object.values(counts).reduce((a,b)=>a+b,0),summary,metrics,eccentric};
}
console.log(JSON.stringify(verify(K,M,createLegacyOrbit(K))));
