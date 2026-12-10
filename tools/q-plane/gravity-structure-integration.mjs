// N09i conventional symplectic comparison and canonical compact conjugacy control.
import * as K from './kernel.mjs';
function createStructure(K){
 const {exact,arr,label,integer,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=v=>Math.hypot(...v),scale=(v,c)=>v.map(x=>x*c),plus=(a,b)=>a.map((x,i)=>x+b[i]),minus=(a,b)=>a.map((x,i)=>x-b[i]),dist=(a,b)=>norm(minus(a,b));
 function compare(scope,input){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["position","velocity","gravityCenter","coordinateCenter","scale","mu","duration","steps","sampleEvery","minimumRadius","minimumChartDenominator","verletStepRatio"]))return bad("record");
  const n=scope.dimension,{position:X0,velocity:v0,gravityCenter:G,coordinateCenter:C,scale:a,mu,duration,steps,sampleEvery,minimumRadius,minimumChartDenominator,verletStepRatio:ratio}=input;
  if(![X0,v0,G,C].every(v=>arr(v)&&v.length===n&&v.every(finite))||![a,mu,duration,minimumRadius,minimumChartDenominator].every(positive)||minimumChartDenominator>=2||!integer(steps,1,4096)||!integer(sampleEvery,1,steps)||steps%sampleEvery||steps/sampleEvery>64||![1,4].includes(ratio)||!positive(duration/(steps*ratio)))return bad("domain");
  const fail=code=>{throw Error(code)},check=v=>{if(!v.every(finite))fail("nonfinite-numerical-state");return v};
  function radius(X){const r=minus(X,G),rho=norm(r);if(!finite(rho))fail("nonfinite-numerical-state");if(rho<=minimumRadius)fail("gravity-radius-guard");return {r,rho}}
  function field(X){const {r,rho}=radius(X);return check(scale(r,-mu/rho/rho/rho))}
  // Unit mass, canonical covector P for fixed stereographic chart.
  function embed(X,v){
   const z=scale(minus(X,C),1/a),d=1+dot(z,z),p=scale(v,a),b=dot(z,p),U=[...scale(z,-2/d),2/d-1],P=[...plus(scale(p,-d/2),scale(z,b)),-b];
   check([...U,...P]);if(1+U[n]<=minimumChartDenominator)fail("compact-source-infinity-guard");return {U,P};
  }
  function recover(y){const {U,P}=y,t=1+U[n];check([...U,...P]);if(t<=minimumChartDenominator)fail("compact-source-infinity-guard");
   const z=scale(U.slice(0,n),-1/t),d=1+dot(z,z),v=scale(plus(P.slice(0,n),scale(z,P[n])),-2/d/a);return {X:check(plus(C,scale(z,a))),v:check(v)}}
  function inv(X,v){const {r,rho}=radius(X),energy=dot(v,v)/2-mu/rho,L=[];for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)L.push(r[i]*v[j]-r[j]*v[i]);check([energy,...L]);return {energy,L,rho}}
  let initial;try{initial=inv(X0,v0)}catch(e){return R("undefined",{code:e.message,stage:"initial-physical-state"})}
  function integrate(kind){
   const rk=kind==="rk4",compact=kind==="compact-verlet",N=rk?steps:steps*ratio,cadence=rk?sampleEvery:sampleEvery*ratio,h=duration/N;
   let X=X0.slice(),v=v0.slice(),chart=null,acc=null,evaluations=0,step=0,completed=0,checkpoints=[],maxEnergy=0,minEnergy=0,maxSignedEnergy=0,maxL=0,minRadius=Infinity,maxSphere=0,maxTangent=0,minDenominator=Infinity;
   const force=X=>{evaluations++;return field(X)};
   function observe(){const s=inv(X,v),e=s.energy-initial.energy;maxEnergy=Math.max(maxEnergy,Math.abs(e));minEnergy=Math.min(minEnergy,e);maxSignedEnergy=Math.max(maxSignedEnergy,e);maxL=Math.max(maxL,dist(s.L,initial.L));minRadius=Math.min(minRadius,s.rho);
    if(compact){maxSphere=Math.max(maxSphere,Math.abs(dot(chart.U,chart.U)-1));maxTangent=Math.max(maxTangent,Math.abs(dot(chart.U,chart.P)));minDenominator=Math.min(minDenominator,1+chart.U[n]);check([maxSphere,maxTangent,minDenominator])}
    check([maxEnergy,minEnergy,maxSignedEnergy,maxL,minRadius]);
    if(step%cadence===0)checkpoints.push({step,time:duration*(step/N),position:X,velocity:v,specificEnergy:s.energy});
   }
   function rhs(y){return [...y.slice(n),...force(y.slice(0,n))]}
   try{
    if(compact){chart=embed(X,v);({X,v}=recover(chart))}
    if(!rk)acc=force(X);
    observe();
    for(step=1;step<=N;step++){
     if(rk){const y=[...X,...v],k1=rhs(y),k2=rhs(plus(y,scale(k1,h/2))),k3=rhs(plus(y,scale(k2,h/2))),k4=rhs(plus(y,scale(k3,h))),out=check(plus(y,scale(plus(plus(k1,scale(k2,2)),plus(scale(k3,2),k4)),h/6)));X=out.slice(0,n);v=out.slice(n)}
     else{
      // Same canonical kick/drift/kick map conjugated by chart for compact route.
      const half=check(plus(v,scale(acc,h/2)));X=check(plus(X,scale(half,h)));
      acc=force(X);v=check(plus(half,scale(acc,h/2)));
      if(compact){
       chart=embed(X,v);({X,v}=recover(chart));
       // In exact arithmetic recovery equals the pre-embedding point. In binary64
       // reuse the just-computed acceleration, with an explicitly reported cache caveat.
      }
     }
     observe();completed=step;
    }
    return {status:"complete",steps:N,stepsCompleted:completed,forceEvaluations:evaluations,checkpoints,final:checkpoints.at(-1),diagnostics:{maxAbsoluteSpecificEnergyDrift:maxEnergy,signedSpecificEnergyDriftRange:[minEnergy,maxSignedEnergy],finalSpecificEnergyDrift:checkpoints.at(-1).specificEnergy-initial.energy,maxSpecificAngularMomentumDrift:maxL,minAcceptedRadius:minRadius,maxSphereDefect:compact?maxSphere:null,maxCotangentDefect:compact?maxTangent:null,minChartDenominator:compact?minDenominator:null}};
   }catch(e){if(!["gravity-radius-guard","compact-source-infinity-guard","nonfinite-numerical-state"].includes(e.message))throw e;return {status:"stopped",code:e.message,attemptedStep:step,stepsCompleted:completed,forceEvaluations:evaluations,checkpoints,final:null,diagnostics:null}}
  }
  const rk4=integrate("rk4"),verlet=integrate("verlet"),compactVerlet=integrate("compact-verlet");
  function differences(a,b){const aligned=a.checkpoints.slice(0,Math.min(a.checkpoints.length,b.checkpoints.length)).map((x,i)=>({time:x.time,positionDifference:dist(x.position,b.checkpoints[i].position),velocityDifference:dist(x.velocity,b.checkpoints[i].velocity)}));if(aligned.some(x=>!finite(x.positionDifference)||!finite(x.velocityDifference)))return {status:"undefined",code:"comparison-overflow",matched:[],final:null};return {status:a.final&&b.final?"complete":"partial",matched:aligned,final:a.final&&b.final?aligned.at(-1):null}}
  return R("ok",{scope,method:"rk4-versus-canonical-kick-drift-kick",input,rk4,verlet,compactVerlet,comparison:{rk4Verlet:differences(rk4,verlet),verletCompact:differences(verlet,compactVerlet)},accounting:{rk4PlannedForceEvaluations:4*steps,eachVerletPlannedForceEvaluations:steps*ratio+1,matchedStepSize:ratio===1,forceBudgetDifferencePerVerletRoute:steps*ratio+1-4*steps},limitations:{sourceVerletSymplecticInExactArithmetic:true,compactMapCanonicalConjugateInExactArithmetic:true,compactCachedAccelerationUsesPreRoundtripPosition:true,binary64SymplecticityCertified:false,independentCompactForceLaw:false,certifiedErrorBounds:false,continuousCollisionClearanceCertified:false,physicalValidation:false,measuredRuntimeComparison:false}});
 }
 return Object.freeze({compare});
}
export const {compare}=createStructure(K);
