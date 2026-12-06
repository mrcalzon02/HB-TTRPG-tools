function exercise(){
 const pi=Math.PI,dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>Math.hypot(...a),clamp=x=>Math.max(-1,Math.min(1,x)),sum=a=>a.reduce((s,x)=>s+x,0);
 const counts={},errors={};function check(k,e,tol=1e-11){if(!Number.isFinite(e)||e>tol)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51514d31);
 // Abstract two-dimensional quantum measurement, not a particle simulation.
 const quantumN=6000;let maxPhaseEnvelopeWidth=0,meanPhaseEnvelopeWidth=0,meanDephaseDifference=0;
 function traceEffect(p,coh,phi,a,xi){const c=Math.cos(a),s=Math.sin(a),r=coh*Math.sqrt(p*(1-p)),rho=[r*Math.cos(phi),-r*Math.sin(phi)],eff=[c*s*Math.cos(xi),-c*s*Math.sin(xi)];return p*c*c+(1-p)*s*s+2*dot(rho,eff)}
 for(let i=0;i<quantumN;i++){
  const p=random(),coh=random(),phi=2*pi*random(),a=pi*random()/2,xi=2*pi*random(),lambda=2*pi*random(),c=Math.cos(a),s=Math.sin(a);
  const base=p*c*c+(1-p)*s*s,amp=2*c*s*Math.sqrt(p*(1-p)),q=traceEffect(p,coh,phi,a,xi),q1=traceEffect(p,coh,phi,pi/2-a,xi+pi);
  const re=c*Math.sqrt(p)+s*Math.sqrt(1-p)*Math.cos(phi-xi),im=s*Math.sqrt(1-p)*Math.sin(phi-xi),direct=coh*(re*re+im*im)+(1-coh)*base;
  check("Born trace versus independent mixture",Math.abs(q-direct));
  check("complementary effects normalize",Math.abs(q+q1-1));
  check("nonnegative measurement outcomes",Math.max(0,-q,-q1,q-1,q1-1));
  check("passive simultaneous phase covariance",Math.abs(traceEffect(p,coh,phi+lambda,a,xi+lambda)-q));
  check("unknown phase and coherence bounds",Math.max(0,base-amp-q,q-base-amp));
  check("known coherence phase bounds",Math.max(0,base-coh*amp-q,q-base-coh*amp));
  check("sharp phase extrema",Math.max(Math.abs(traceEffect(p,1,xi,a,xi)-base-amp),Math.abs(traceEffect(p,1,xi+pi,a,xi)-base+amp)));
  check("dephased result",Math.abs(traceEffect(p,0,phi,a,xi)-base));
  maxPhaseEnvelopeWidth=Math.max(maxPhaseEnvelopeWidth,2*amp);meanPhaseEnvelopeWidth+=2*amp/quantumN;meanDephaseDifference+=Math.abs(q-base)/quantumN;
 }
 const phases=[0,30,60,90,120,150,180,270,360].map(degrees=>({degrees,coherent:traceEffect(.5,1,degrees*pi/180,pi/4,0),dephased:.5}));
 check("same marginals different outcome",Math.abs(phases[0].coherent-1)+Math.abs(phases[6].coherent));
 // Generic finite known support for transformed vector-valued outcomes.
 // The origin plane is z=0 in its own inherited local basis; x is the reference heading.
 const primes=[2,3,5,7,11,13,17],ref=7,K=8,azN=8,mag=[.4,.9,1.6,2.4],dirN=256,points=[];
 const edges={prime:[0,...primes.map(p=>p*p/(p*p+ref*ref)),1],equalSolid:Array.from({length:9},(_,i)=>i/8),equalAngle:Array.from({length:9},(_,i)=>Math.sin(pi*i/16)**2)};
 function bin(e,x){let j=0;while(j<e.length-2&&x>=e[j+1])j++;return j}
 for(let i=0;i<dirN;i++){
  const x=1-2*(i+.5)/dirN,phi=(i*pi*(3-Math.sqrt(5)))%(2*pi),h=Math.sqrt(1-x*x),u=[x,h*Math.cos(phi),h*Math.sin(phi)],az=Math.min(azN-1,Math.floor(phi/(2*pi)*azN)),U=(1-x)/2;
  for(let j=0;j<mag.length;j++)points.push({v:u.map(x=>x*mag[j]),j,az,U});
 }
 const types=Object.keys(edges),levels=["radial","angular","joint"],events=["positiveNormal","forwardCap"],N=600;
 const stats=Object.fromEntries(types.map(k=>[k,Object.fromEntries(levels.map(l=>[l,Object.fromEntries(events.map(e=>[e,{width:0,midpointMAE:0}]))]))]));
 const wins=Object.fromEntries(events.map(e=>[e,{primeVsEqualSolid:0,primeVsEqualAngle:0,tiesSolid:0,tiesAngle:0}]));
 function labels(type,level){return points.map(p=>{const b=bin(edges[type],p.U);return level==="radial"?b:level==="angular"?azN*b+p.az:(azN*b+p.az)*mag.length+p.j})}
 const allLabels=Object.fromEntries(types.map(k=>[k,Object.fromEntries(levels.map(l=>[l,labels(k,l)]))]));
 function bounds(P,lab,inside){
  const groups=new Map();let actual=0;
  for(let i=0;i<P.length;i++){const g=groups.get(lab[i])||{m:0,yes:false,no:false};g.m+=P[i];if(inside[i]){g.yes=true;actual+=P[i]}else g.no=true;groups.set(lab[i],g)}
  let lo=0,hi=0;for(const g of groups.values()){if(!g.no)lo+=g.m;if(g.yes)hi+=g.m}
  return {lo,hi,actual,width:hi-lo};
 }
 function kl(P,Q){return sum(P.map((p,i)=>p*Math.log2(p/Q[i])))}
 function coarseKL(P,Q,lab){
  const gp=[],gq=[];for(let i=0;i<P.length;i++){const j=lab[i];gp[j]=(gp[j]||0)+P[i];gq[j]=(gq[j]||0)+Q[i]}
  let coarse=0,residual=0;for(let j=0;j<gp.length;j++)if(gp[j]>0)coarse+=gp[j]*Math.log2(gp[j]/gq[j]);
  for(let i=0;i<P.length;i++){const j=lab[i];residual+=P[i]*Math.log2((P[i]/gp[j])/(Q[i]/gq[j]))}
  return {coarse,residual}
 }
 const info={fine:0,coarse:Object.fromEntries(types.map(k=>[k,Object.fromEntries(levels.map(l=>[l,0]))]))};
 for(let trial=0;trial<N;trial++){
  const w=points.map(()=>.05+random()),P=w.map(x=>x/sum(w)),Q=points.map(()=>1/points.length),shift=[0,1,2].map(()=>2.2*random()-1.1),fine=kl(P,Q),trialJoint={};
  info.fine+=fine/N;
  const transformed=points.map(p=>p.v.map((x,j)=>x-shift[j]));
  const indicators={positiveNormal:transformed.map(v=>v[2]>0),forwardCap:transformed.map(v=>norm(v)>0&&v[0]/norm(v)>=Math.cos(50*pi/180))};
  for(const type of types){trialJoint[type]={};
   for(const event of events){
    let previous=Infinity;
    for(const level of levels){
     const b=bounds(P,allLabels[type][level],indicators[event]),s=stats[type][level][event];
     check("target event covered by sharp finite-support bounds",Math.max(0,b.lo-b.actual,b.actual-b.hi,b.lo-b.hi,b.hi-1,-b.lo));
     check("partition refinement cannot widen bound",Math.max(0,b.width-previous));
     previous=b.width;s.width+=b.width/N;s.midpointMAE+=Math.abs((b.lo+b.hi)/2-b.actual)/N;
     if(level==="joint")trialJoint[type][event]=b.width;
    }
   }
   let previous=0;
   for(const level of levels){
    const b=coarseKL(P,Q,allLabels[type][level]);
    check("KL chain decomposition",Math.abs(fine-b.coarse-b.residual));
    check("nonnegative information components",Math.max(0,-b.coarse,-b.residual));
    check("refinement preserves more discrimination",Math.max(0,previous-b.coarse));previous=b.coarse;
    info.coarse[type][level]+=b.coarse/N;
   }
  }
  for(const e of events){
   const v=trialJoint.prime[e],s=trialJoint.equalSolid[e],a=trialJoint.equalAngle[e];
   wins[e].primeVsEqualSolid+=+(v<s-1e-12);wins[e].primeVsEqualAngle+=+(v<a-1e-12);
   wins[e].tiesSolid+=+(Math.abs(v-s)<=1e-12);wins[e].tiesAngle+=+(Math.abs(v-a)<=1e-12);
  }
 }
 // Identical marginals, distinct joint measures. Abstract sign event after coordinate shift.
 // Values {-2,-1,+1,+2}, magnitude and sign marginals both 1/2.
 const marginalCounterexample={A:{support:[-1,2],weights:[.5,.5]},B:{support:[-2,1],weights:[.5,.5]},shift:1.5,positiveA:.5,positiveB:0};
 for(const k of ["A","B"]){const a=marginalCounterexample[k];check("same sign and magnitude marginals",Math.abs(sum(a.weights.filter((_,i)=>a.support[i]>0))-.5)+Math.abs(sum(a.weights.filter((_,i)=>Math.abs(a.support[i])===1))-.5))}
 check("different target probability despite same marginals",Math.abs(marginalCounterexample.A.weights[1]-.5)+Math.abs(marginalCounterexample.B.support[1]-1));
 // Exact cancellation remains an undefined directional outcome with mass.
 const cancel=[{v:[1,0,0],m:.4},{v:[2,0,0],m:.6}].map(p=>({v:[p.v[0]-1,p.v[1],p.v[2]],m:p.m}));
 check("zero magnitude mass retained",Math.abs(sum(cancel.filter(p=>norm(p.v)===0).map(p=>p.m))-.4));
 return {seed:"0x51514d31",counts,errors,totalAssertions:sum(Object.values(counts)),quantum:{fixtures:quantumN,phases,maxPhaseEnvelopeWidth,meanPhaseEnvelopeWidth,meanDephaseDifference},rebin:{fixtures:N,points:points.length,radialBins:K,azimuthBins:azN,magnitudeLevels:mag,referenceScale:ref,stats,wins,information:info,marginalCounterexample,zeroMagnitudeMass:.4}};
}
console.log(JSON.stringify(exercise(),null,2));
