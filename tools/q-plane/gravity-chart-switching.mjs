// N09j direct compact RK4 with bounded accepted-boundary chart switching.
import * as K from './kernel.mjs';
function createSwitching(K){
 const {exact,arr,label,integer,R,bad}=K,finite=x=>typeof x==="number"&&Number.isFinite(x),positive=x=>finite(x)&&x>0,dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=v=>Math.hypot(...v),scale=(v,c)=>v.map(x=>x*c),plus=(a,b)=>a.map((x,i)=>x+b[i]),minus=(a,b)=>a.map((x,i)=>x-b[i]),dist=(a,b)=>norm(minus(a,b));
 function integrate(scope,input){
  if(!exact(scope,["id","frame","unit","dimension"])||!label(scope.id)||!label(scope.frame)||!label(scope.unit)||!integer(scope.dimension,2,32))return bad("scope");
  if(!exact(input,["trajectory","charts","initialChartId","switchPolicy"]))return bad("record");
  const n=scope.dimension,b=n+1,{trajectory:t,charts,initialChartId,switchPolicy:p}=input;
  if(!exact(t,["position","velocity","gravityCenter","mu","duration","steps","sampleEvery","minimumRadius","minimumChartDenominator"]))return bad("trajectory");
  const {position:X0,velocity:v0,gravityCenter:G,mu,duration,steps,sampleEvery,minimumRadius,minimumChartDenominator:guard}=t;
  const vec=x=>arr(x)&&x.length===n&&x.every(finite);
  if(![X0,v0,G].every(vec)||![mu,duration,minimumRadius,guard].every(positive)||guard>=2||!integer(steps,1,4096)||!integer(sampleEvery,1,steps)||steps%sampleEvery!==0||steps/sampleEvery>64||!positive(duration/steps))return bad("trajectory-domain");
  if(!arr(charts)||charts.length<1||charts.length>8)return bad("charts");
  const ids=new Set();
  for(const c of charts){if(!exact(c,["id","center","scale"])||!label(c.id)||ids.has(c.id)||!vec(c.center)||!positive(c.scale))return bad("chart-domain");ids.add(c.id)}
  if(!ids.has(initialChartId)||!exact(p,["triggerDenominator","minimumGain","maxSwitches"])||!positive(p.triggerDenominator)||p.triggerDenominator<=guard||p.triggerDenominator>2||!positive(p.minimumGain)||p.minimumGain>=2||!integer(p.maxSwitches,0,64))return bad("switch-policy");
  const dt=duration/steps,fail=code=>{throw Error(code)},check=v=>{if(!v.every(finite))fail("nonfinite-numerical-state");return v};
  function radius(X){const r=minus(X,G),rho=norm(r);if(!finite(rho))fail("nonfinite-numerical-state");if(rho<=minimumRadius)fail("gravity-radius-guard");return {r,rho}}
  function field(X){const {r,rho}=radius(X);return check(scale(r,-mu/rho/rho/rho))}
  function embed(c,X,v,w){
   const a=c.scale,z=scale(minus(X,c.center),1/a),u=scale(v,1/a),acc=scale(w,1/a),d=1+dot(z,z),dd=2*dot(z,u),ddd=2*(dot(u,u)+dot(z,acc));
   const f=1/d,fd=-dd/d/d,fdd=2*dd*dd/d/d/d-ddd/d/d;
   const U=[...scale(z,-2*f),2*f-1],V=[...scale(plus(scale(u,f),scale(z,fd)),-2),2*fd],W=[...scale(plus(plus(scale(acc,f),scale(u,2*fd)),scale(z,fdd)),-2),2*fdd];
   check([...U,...V,...W]);return {U,V,W};
  }
  function recover(c,y){const U=y.slice(0,b),V=y.slice(b),d=1+U[n],a=c.scale;check(y);if(d<=guard)fail("compact-source-infinity-guard");
   const x=scale(U.slice(0,n),-a/d),v=scale(plus(V.slice(0,n),scale(x,V[n]/a)),-a/d);return {X:check(plus(c.center,x)),v:check(v)}}
  function covector(c,y){const U=y.slice(0,b),V=y.slice(b),s=(1+U[n])/c.scale;return check(V.map(x=>x/s/s))}
  function condition(c,X){const z=scale(minus(X,c.center),1/c.scale),s=dot(z,z);return finite(s)?2/(1+s):0}
  function inv(X,v){const {r,rho}=radius(X),energy=dot(v,v)/2-mu/rho,L=[];for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)L.push(r[i]*v[j]-r[j]*v[i]);check([energy,...L]);return {energy,L,rho}}
  let c=charts.find(x=>x.id===initialChartId),y,step=0,completed=0,evaluations=0,conditioningEvaluations=0,suppressedSwitches=0,minAcceptedDenominator=Infinity,maxSphere=0,maxTangent=0,maxEnergy=0,maxL=0,maxPositionJump=0,maxMomentumJump=0;
  const switches=[],checkpoints=[];let initial;
  try{initial=inv(X0,v0)}catch(e){return R("undefined",{code:e.message,stage:"initial-physical-state"})}
  function choose(X,v,initialSelection=false){
   const scores=charts.map(chart=>({chart,denominator:condition(chart,X)}));conditioningEvaluations+=scores.length;
   const current=scores.find(s=>s.chart.id===c.id),best=scores.slice().sort((a,b)=>b.denominator-a.denominator||(a.chart.id<b.chart.id?-1:a.chart.id>b.chart.id?1:0))[0];
   if(current.denominator>=p.triggerDenominator||best.chart.id===c.id||best.denominator<=guard||(current.denominator>guard&&best.denominator-current.denominator<p.minimumGain))return;
   if(switches.length>=p.maxSwitches){suppressedSwitches++;return}
   const old=c,oldPi=initialSelection?null:covector(old,y),e=embed(best.chart,X,v,Array(n).fill(0)),next=[...e.U,...e.V],recovered=recover(best.chart,next);
   const posJump=dist(X,recovered.X),momJump=dist(v,recovered.v),newPi=covector(best.chart,next);check([posJump,momJump]);
   maxPositionJump=Math.max(maxPositionJump,posJump);maxMomentumJump=Math.max(maxMomentumJump,momJump);
   switches.push({step,time:step*dt,from:old.id,to:best.chart.id,reason:current.denominator<=guard?"initial-or-nominal-guard":"conditioning-improvement",oldDenominator:current.denominator,newDenominator:best.denominator,positionBefore:X,positionAfter:recovered.X,unitMassMomentumBefore:v,unitMassMomentumAfter:recovered.v,oldCompactCovector:oldPi,newCompactCovector:newPi,positionJump:posJump,unitMassMomentumJump:momJump});
   c=best.chart;y=next;
  }
  function rhs(y){evaluations++;const {X,v}=recover(c,y);return [...y.slice(b),...embed(c,X,v,field(X)).W]}
  function rk4(y){const k1=rhs(y),k2=rhs(plus(y,scale(k1,dt/2))),k3=rhs(plus(y,scale(k2,dt/2))),k4=rhs(plus(y,scale(k3,dt)));return check(plus(y,scale(plus(plus(k1,scale(k2,2)),plus(scale(k3,2),k4)),dt/6)))}
  function observe(){
   const {X,v}=recover(c,y),s=inv(X,v),U=y.slice(0,b),V=y.slice(b);
   minAcceptedDenominator=Math.min(minAcceptedDenominator,1+U[n]);maxSphere=Math.max(maxSphere,Math.abs(dot(U,U)-1));maxTangent=Math.max(maxTangent,Math.abs(dot(U,V)));
   maxEnergy=Math.max(maxEnergy,Math.abs(s.energy-initial.energy));maxL=Math.max(maxL,dist(s.L,initial.L));check([minAcceptedDenominator,maxSphere,maxTangent,maxEnergy,maxL]);
   if(step%sampleEvery===0)checkpoints.push({step,time:step*dt,chartId:c.id,position:X,velocity:v,specificEnergy:s.energy});
  }
  let stop=null;
  try{
   choose(X0,v0,true);if(!y){const e=embed(c,X0,v0,field(X0));y=[...e.U,...e.V]}
   observe();
   for(step=1;step<=steps;step++){y=rk4(y);const {X,v}=recover(c,y);radius(X);if(step<steps)choose(X,v);observe();completed=step}
  }catch(e){if(!["gravity-radius-guard","compact-source-infinity-guard","nonfinite-numerical-state"].includes(e.message))throw e;stop={code:e.message,attemptedStep:step}}
  return R("ok",{scope,method:"accepted-boundary-compact-rk4-chart-switching",input,statusDetail:stop?"stopped":"complete",stop,stepsCompleted:completed,stepSize:dt,initialChartId,finalChartId:c.id,checkpoints,final:stop?null:checkpoints.at(-1),switches,diagnostics:{rhsEvaluations:evaluations,conditioningEvaluations,suppressedSwitches,minAcceptedChartDenominator:checkpoints.length?minAcceptedDenominator:null,maxAcceptedSphereDefect:checkpoints.length?maxSphere:null,maxAcceptedTangencyDefect:checkpoints.length?maxTangent:null,maxAcceptedSpecificEnergyDrift:checkpoints.length?maxEnergy:null,maxAcceptedAngularMomentumDrift:checkpoints.length?maxL:null,maxSwitchPositionJump:maxPositionJump,maxSwitchUnitMassMomentumJump:maxMomentumJump},limitations:{certifiedErrorBounds:false,continuousCollisionClearanceCertified:false,uncertaintyTransportIncluded:false,intermediateStageSwitching:false,symplecticIntegrator:false,chartSwitchReembeddingResetsGeometricDefects:true,physicalValidation:false,performanceAdvantageEstablished:false}});
 }
 return Object.freeze({integrate});
}
export const {integrate}=createSwitching(K);
