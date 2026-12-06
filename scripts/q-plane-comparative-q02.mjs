function exercise(){
 const pi=Math.PI,K=5,h=.25,methods=["Q","Hermite","QResidual","Spline"],families=["eccentricSine","cubicHermite","broadNarrow","localBump","twoLobes","hiddenOscillation"],Ncal=300,Ntest=500,grid=256,counts={},errors={};
 function check(key,e,tol=1e-10){if(!Number.isFinite(e)||e>tol)throw Error(key+": "+e);counts[key]=(counts[key]||0)+1;errors[key]=Math.max(errors[key]||0,e)}
 let seed=0x51443032;
 function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const normal=()=>Math.sqrt(-2*Math.log(Math.max(rand(),1e-15)))*Math.cos(2*pi*rand());
 const qshape=(A,e,t)=>A*Math.sin(pi*(t+e*t*(1-t)));
 const herm=(m0,m1,t)=>t*(1-t)*(m0*(1-t)-m1*t);
 function spline(y,m0,m1){
  const a=[0,h,h,h,h],b=[2*h,4*h,4*h,4*h,2*h],c=[h,h,h,h,0],d=Array(K).fill(0);
  d[0]=6*((y[1]-y[0])/h-m0);d[K-1]=6*(m1-(y[K-1]-y[K-2])/h);
  for(let i=1;i<K-1;i++)d[i]=6*(y[i+1]-2*y[i]+y[i-1])/h;
  for(let i=1;i<K;i++){const v=a[i]/b[i-1];b[i]-=v*c[i-1];d[i]-=v*d[i-1]}
  const M=Array(K);M[K-1]=d[K-1]/b[K-1];for(let i=K-2;i>=0;i--)M[i]=(d[i]-c[i]*M[i+1])/b[i];
  function evaluate(t){const i=Math.min(3,Math.max(0,Math.floor(t/h))),v=(t-i*h)/h,u=1-v;return u*y[i]+v*y[i+1]+h*h*((u*u*u-u)*M[i]+(v*v*v-v)*M[i+1])/6}
  return {evaluate,start:(y[1]-y[0])/h-h*(2*M[0]+M[1])/6,end:(y[4]-y[3])/h+h*(M[3]+2*M[4])/6};
 }
 function fixture(family){
  const A=.5+rand(),e=1.5*rand()-.75,m0=pi*A*(1+e),m1=-pi*A*(1-e),Ahat=(m0-m1)/(2*pi),ehat=(m0+m1)/(m0-m1);
  const Q=t=>qshape(Ahat,ehat,t),H=t=>herm(m0,m1,t);
  const k=-.55+2.05*rand(),b=.8+1.4*rand(),center=.2+.6*rand(),width=.05+.08*rand(),c=.6+.25*rand(),osc=.2+1.8*rand();
  const truth=t=>{const z=Q(t),v=H(t),u=4*t*(1-t);switch(family){
    case "eccentricSine":return qshape(A,e,t);
    case "cubicHermite":return v;
    case "broadNarrow":return v/(1+k*u);
    case "localBump":return v*(1+b*u*Math.exp(-(((t-center)/width)**2)));
    case "twoLobes":return v*(1+c*u*Math.cos(4*pi*(t-.25)));
    case "hiddenOscillation":return z*(1+osc*Math.sin(4*pi*t)**2);
  }};
  check("boundary parameter recovery",Math.max(Math.abs(A-Ahat),Math.abs(e-ehat)));
  const y=[0,...[.25,.5,.75].map(t=>truth(t)+.03*A*normal()),0],res=y.map((v,i)=>i===0||i===4?0:v-Q(i*h)),S=spline(y,m0,m1),R=spline(res,0,0);
  const models={Q,Hermite:H,QResidual:t=>Q(t)+R.evaluate(t),Spline:S.evaluate};
  check("clamped endpoint derivatives",Math.max(Math.abs(S.start-m0),Math.abs(S.end-m1),Math.abs(R.start),Math.abs(R.end)));
  check("interior knot reproduction",Math.max(...y.map((v,i)=>Math.abs(S.evaluate(i*h)-v)),...res.map((v,i)=>Math.abs(R.evaluate(i*h)-v))));
  const HC=spline(Array.from({length:5},(_,i)=>H(i*h)),m0,m1);
  check("exact cubic reproduction",Math.max(...[.13,.39,.62,.91].map(t=>Math.abs(HC.evaluate(t)-H(t)))));
  const stats=Object.fromEntries(methods.map(m=>[m,{sq:0,n:0,peak:-Infinity,signViolation:false}]));let actualPeak=0;
  for(let j=0;j<=grid;j++){
   const t=j/grid,z=truth(t);actualPeak=Math.max(actualPeak,z);
   check("truth nonnegative",Math.max(0,-z));
   for(const m of methods){const v=models[m](t),s=stats[m];s.peak=Math.max(s.peak,Math.abs(v));if(v < -1e-10*A)s.signViolation=true;
    if(j!==0&&j!==grid&&j%64!==0){s.sq+=((v-z)/A)**2;s.n++}
   }
  }
  return Object.fromEntries(methods.map(m=>[m,{mse:stats[m].sq/stats[m].n,peakError:Math.abs(stats[m].peak-actualPeak)/A,signedPeakError:(stats[m].peak-actualPeak)/A,signViolation:stats[m].signViolation}]));
 }
 function quantile(values){const x=values.slice().sort((a,b)=>a-b);return Math.max(1e-10,x[Math.ceil((x.length+1)*.9)-1])}
 const cal={},test={};
 for(const f of families){cal[f]=Array.from({length:Ncal},()=>fixture(f));test[f]=Array.from({length:Ntest},()=>fixture(f))}
 const rows={};
 for(const f of families){
  rows[f]={};
  for(const m of methods){
   const tr=test[f].map(v=>v[m]),r=quantile(cal[f].map(v=>v[m].peakError)),shift=quantile(cal.eccentricSine.map(v=>v[m].peakError));
   rows[f][m]={rmse:Math.sqrt(tr.reduce((s,v)=>s+v.mse,0)/Ntest),peakMAE:tr.reduce((s,v)=>s+v.peakError,0)/Ntest,peakBias:tr.reduce((s,v)=>s+v.signedPeakError,0)/Ntest,signViolations:tr.filter(v=>v.signViolation).length,calibratedHalfWidth:r,matchedCoverage:tr.filter(v=>v.peakError<=r).length/Ntest,sineCalibratedHalfWidth:shift,sineCalibratedCoverage:tr.filter(v=>v.peakError<=shift).length/Ntest};
  }
 }
 const pooled=Object.fromEntries(methods.map(m=>[m,{rmse:Math.sqrt(families.reduce((s,f)=>s+rows[f][m].rmse**2,0)/families.length),peakMAE:families.reduce((s,f)=>s+rows[f][m].peakMAE,0)/families.length,signViolations:families.reduce((s,f)=>s+rows[f][m].signViolations,0),matchedCoverage:families.reduce((s,f)=>s+rows[f][m].matchedCoverage,0)/families.length,sineCalibratedCoverage:families.reduce((s,f)=>s+rows[f][m].sineCalibratedCoverage,0)/families.length}]));
 const counterexample=[0,1,3,10].map(c=>({c,observedQuarterValues:[0,.25,.5,.75,1].map(t=>Math.sin(pi*t)*(1+c*Math.sin(4*pi*t)**2)),sampledPeak:Math.max(...Array.from({length:1025},(_,j)=>{const t=j/1024;return Math.sin(pi*t)*(1+c*Math.sin(4*pi*t)**2)}))}));
 for(const x of counterexample)check("hidden mode matches all positional samples",Math.max(...x.observedQuarterValues.map((v,i)=>Math.abs(v-Math.sin(pi*i/4)))));
 return {seed:"0x51443032",families,methods,Ncal,Ntest,grid,rows,pooled,counterexample,counts,errors,assertions:Object.values(counts).reduce((a,b)=>a+b,0)};
}
console.log(JSON.stringify(exercise(),null,2));
