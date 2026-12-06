function exercise(){
 const pi=Math.PI,sum=a=>a.reduce((s,x)=>s+x,0),dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k),norm=a=>Math.hypot(...a),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],T=A=>A[0].map((_,i)=>A.map(r=>r[i])),mv=(A,x)=>A.map(r=>dot(r,x)),mm=(A,B)=>A.map(r=>T(B).map(c=>dot(r,c))),I=[[1,0,0],[0,1,0],[0,0,1]];
 const counts={},errors={};function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51463037;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const normal=()=>Math.sqrt(-2*Math.log(Math.max(rand(),1e-15)))*Math.cos(2*pi*rand()),vec=()=>Array.from({length:3},()=>2*rand()-1),unit=a=>mul(a,1/norm(a));
 function rotate(v,n,t){return add(add(mul(v,Math.cos(t)),mul(cross(n,v),Math.sin(t))),mul(n,dot(n,v)*(1-Math.cos(t))))}
 const rotation=()=>{const n=unit(vec()),t=2*pi*rand();return T(I.map(v=>rotate(v,n,t)))};
 // Standard proper rigid transforms with moderate offsets.
 const compose=(a,b)=>({R:mm(a.R,b.R),o:add(a.o,mv(a.R,b.o))}),apply=(a,v)=>add(a.o,mv(a.R,v)),inverse=a=>({R:T(a.R),o:mul(mv(T(a.R),a.o),-1)}),rigid=()=>({R:rotation(),o:mul(vec(),10)});
 for(let i=0;i<1500;i++){
  const A=rigid(),B=rigid(),C=rigid(),x=vec(),y=vec(),n=unit(vec()),l=compose(compose(A,B),C),r=compose(A,compose(B,C));
  check("rigid composition agrees with nested application",norm(sub(apply(compose(A,B),x),apply(A,apply(B,x)))));
  check("rigid associativity",norm(sub(apply(l,x),apply(r,x))));
  check("rigid inverse",norm(sub(apply(inverse(A),apply(A,x)),x)));
  check("shared rigid transform preserves separation",Math.abs(norm(sub(apply(A,x),apply(A,y)))-norm(sub(x,y))));
  check("inherited plane signed offset invariant",Math.abs(dot(sub(apply(A,x),apply(A,y)),mv(A.R,n))-dot(sub(x,y),n)));
 }
 // Exact local dyadic inputs, generic proper rotation, large common origin. Algebraic reference result R*d.
 const scaleRows=[],scales=[1,1e6,1e9,1e12,1e15,1e18],N=2000;
 for(const s of scales){
  let sq=0,localSq=0,separateSq=0,planeSq=0,collapse=0,max=0;
  for(let i=0;i<N;i++){
   const a=Array.from({length:3},()=>Math.floor(20481*rand())/1024-10),d=Array.from({length:3},()=>Math.floor(17*rand()-8)/1024);
   if(norm(d)===0){i--;continue}
   const b=add(a,d),R=rotation(),o=Array.from({length:3},()=>s*(rand()<.5?-1:1)*(1+rand())),ref=mv(R,d),normRef=norm(ref),A=add(o,mv(R,a)),B=add(o,mv(R,b)),global=sub(B,A),local=mv(R,sub(b,a)),separate=sub(mv(R,b),mv(R,a)),e=norm(sub(global,ref))/normRef,l=norm(sub(local,ref))/normRef,c=norm(sub(separate,ref))/normRef,n=unit(vec()),delta=dot(d,n),globalDelta=dot(global,mv(R,n));
   sq+=e*e;localSq+=l*l;separateSq+=c*c;planeSq+=((globalDelta-delta)/norm(d))**2;collapse+=+(norm(global)===0);max=Math.max(max,e);
   check("dyadic difference exact",norm(sub(sub(b,a),d)),0);
   check("source preserved local transform exact against declared reference",l,1e-12);
   check("local inherited plane offset",Math.abs(dot(local,mv(R,n))-delta),1e-12);
  }
  scaleRows.push({originMagnitude:s,fixtures:N,globalRelativeRMSE:Math.sqrt(sq/N),anchoredRelativeRMSE:Math.sqrt(localSq/N),localRotateThenSubtractRMSE:Math.sqrt(separateSq/N),globalPlaneErrorNormalizedRMSE:Math.sqrt(planeSq/N),collapse,maxRelativeError:max});
 }
 // Covariance comparison: same shared additive reference perturbation for both measurements.
 const noiseRows=[],M=40000,sigma=.2,relativeSigma=Math.sqrt(2)*sigma;
 for(const sharedSigma of [0,.5,2,10]){
  let sq=0,coverCorrect=0,coverIndependent=0,coverSharedOmitted=0,sxy=0,sx=0,sy=0,sxx=0,syy=0;
  const independentSigma=Math.sqrt(2*(sigma*sigma+sharedSigma*sharedSigma));
  for(let i=0;i<M;i++){
   const common=sharedSigma*normal(),ex=sigma*normal(),ey=sigma*normal(),x=common+ex,y=common+ey,e=y-x;
   check("shared translation noise cancels",Math.abs(e-(ey-ex)),1e-12);
   sq+=e*e;sx+=x;sy+=y;sxx+=x*x;syy+=y*y;sxy+=x*y;
   coverCorrect+=+(Math.abs(e)<=1.95996398454*relativeSigma);coverIndependent+=+(Math.abs(e)<=1.95996398454*independentSigma);
  }
  const varX=sxx/M-(sx/M)**2,varY=syy/M-(sy/M)**2,cov=sxy/M-(sx/M)*(sy/M);
  noiseRows.push({sharedSigma,relativeRMS:Math.sqrt(sq/M),correctSigma:relativeSigma,independentSigma,correctCoverage:coverCorrect/M,independentCoverage:coverIndependent/M,correctHalfWidth:1.95996398454*relativeSigma,independentHalfWidth:1.95996398454*independentSigma,sampleCov:cov,sampleRelativeVariance:varX+varY-2*cov});
 }
 // Exact nonlinear rotation uncertainty moments for fixed unit x vector and Gaussian planar angle.
 const orientationRows=[],Mrot=100000;
 for(const s of [.01,.1,.5,1]){
  let sx=0,sy=0,sxx=0,syy=0,sxy=0;
  for(let i=0;i<Mrot;i++){const t=s*normal(),x=Math.cos(t),y=Math.sin(t);sx+=x;sy+=y;sxx+=x*x;syy+=y*y;sxy+=x*y;check("rotated direction remains unit",Math.abs(x*x+y*y-1))}
  const meanX=sx/Mrot,meanY=sy/Mrot,radialVar=sxx/Mrot-meanX*meanX,tangentVar=syy/Mrot-meanY*meanY;
  // Stable closed forms from E[cos(k theta)]=exp(-k²s²/2).
  const exactMean=Math.exp(-s*s/2),exactRadial=.5*(-Math.expm1(-s*s))**2,exactTangent=-.5*Math.expm1(-2*s*s);
  orientationRows.push({sigmaRad:s,meanX,meanY,radialVar,tangentVar,crossCov:sxy/Mrot-meanX*meanY,exactMean,exactRadial,exactTangent,linearMean:1,linearRadial:0,linearTangent:s*s,linearTangentRelativeOverestimate:(s*s-exactTangent)/exactTangent});
 }
 return {seed:"0x51463037",rigidFixtures:1500,scaleRows,noiseRows,noiseFixturesPerRegime:M,orientationRows,orientationFixturesPerRegime:Mrot,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
