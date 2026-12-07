function exercise(){
 const N=128,rep=160,eps=.02,es=.04,pi=Math.PI,range=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((s,v)=>s+v,0),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),counts={},errors={};
 function check(k,e,t=1e-9){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51493434;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const families=["eccentric","cubic","quarticBump","hiddenOscillation"],levels=[0,3,7],methods=["linear","QResidual","HermiteResidual","QClipped"],grid=range(N+1).map(i=>i/N);
 function generate(kind){
  const A=.5+rand(),e=1.5*(rand()-.5),m0=pi*A*(1+e),m1=-pi*A*(1-e),Q=q=>A*Math.sin(pi*(q+e*q*(1-q))),H=q=>q*(1-q)*(m0*(1-q)-m1*q),M0=A*(pi*pi*(1+Math.abs(e))**2+2*pi*Math.abs(e)),M1=A*pi*(1+Math.abs(e)),MH=Math.max(Math.abs(-4*m0-2*m1),Math.abs(2*m0+4*m1)),c=.1+.5*rand();
  let z,M;
  if(kind==="eccentric"){z=Q;M=M0}
  else if(kind==="cubic"){z=H;M=MH}
  else if(kind==="quarticBump"){z=q=>H(q)+16*A*c*q*q*(1-q)**2;M=MH+32*A*c}
  else{z=q=>Q(q)*(1+c*Math.sin(4*pi*q)**2);M=M0*(1+c)+8*pi*c*M1+32*pi*pi*A*c}
  const b=.4*(rand()-.5),d=.8*(rand()-.5),y=q=>q*(1-q)*(b+d*(2*q-1)),yp=q=>b*(1-2*q)+d*(-6*q*q+6*q-1),My=2*Math.abs(b)+6*Math.abs(d);
  return {z,M,y,yp,My,m0,m1}
 }
 function obs(g){
  const p=range(9).map(i=>i/8),zs=p.map((x,i)=>i===0||i===8?0:g.z(x)+eps*(2*rand()-1)),ys=p.map((x,i)=>i===0||i===8?0:g.y(x)+eps*(2*rand()-1));
  return {p,zs,ys,s0:g.m0+es*(2*rand()-1),s1:g.m1+es*(2*rand()-1)}
 }
 function subset(o,l){const ix=l===0?[0,8]:l===3?[0,2,4,6,8]:range(9);return {p:ix.map(i=>o.p[i]),z:ix.map(i=>o.zs[i]),y:ix.map(i=>o.ys[i]),err:ix.map(i=>i===0||i===8?0:eps),s0:o.s0,s1:o.s1}}
 function envelope(g,o,x){
  let lo=Math.max(0,o.s0*x-es*x-g.M*x*x/2,-o.s1*(1-x)-es*(1-x)-g.M*(1-x)**2/2),hi=Math.min(o.s0*x+es*x+g.M*x*x/2,-o.s1*(1-x)+es*(1-x)+g.M*(1-x)**2/2);
  for(let i=0;i<o.p.length-1;i++)for(let j=i+1;j<o.p.length;j++){
   const a=o.p[i],b=o.p[j];if(x<a||x>b)continue;
   const t=(x-a)/(b-a),mid=(1-t)*o.z[i]+t*o.z[j],rad=(1-t)*o.err[i]+t*o.err[j]+g.M*(x-a)*(b-x)/2;
   lo=Math.max(lo,mid-rad);hi=Math.min(hi,mid+rad)
  }
  return [lo,hi]
 }
 const avgDistance=(q,a,b)=>q<=a?(a+b)/2-q:q>=b?q-(a+b)/2:((q-a)**2+(b-q)**2)/(2*(b-a));
 function heading(g,o,a,b){
  let lo=-Infinity,hi=Infinity;
  for(let i=0;i<o.p.length-1;i++)for(let j=i+1;j<o.p.length;j++){
   const u=o.p[i],v=o.p[j],s=(o.y[j]-o.y[i])/(v-u),r=(o.err[i]+o.err[j])/(v-u)+g.My*Math.max(avgDistance(a,u,v),avgDistance(b,u,v));
   lo=Math.max(lo,s-r);hi=Math.min(hi,s+r)
  }return [Math.atan(lo),Math.atan(hi)]
 }
 function certificate(g,o){
  const E=grid.map(q=>envelope(g,o,q)),lower=Math.max(...E.map(v=>v[0])),cellUpper=range(N).map(i=>Math.max(E[i][1],E[i+1][1])+g.M/(8*N*N)),upper=Math.max(...cellUpper),cand=range(N).filter(i=>cellUpper[i]>=lower-1e-12),B=cand.map(i=>heading(g,o,i/N,(i+1)/N));
  return {E,lower,upper,cand,heading:[Math.min(...B.map(x=>x[0])),Math.max(...B.map(x=>x[1]))]}
 }
 function lerp(p,y,q){let j=1;while(j<p.length-1&&p[j]<q)j++;const t=(q-p[j-1])/(p[j]-p[j-1]);return (1-t)*y[j-1]+t*y[j]}
 function model(o,q,kind){
  if(kind==="linear")return lerp(o.p,o.z,q);
  const a=Math.max(.001,(o.s0-o.s1)/(2*pi)),e=clamp((o.s0+o.s1)/(2*pi*a),-.99,.99);
  const f=kind==="HermiteResidual"?x=>x*(1-x)*(o.s0*(1-x)-o.s1*x):x=>a*Math.sin(pi*(x+e*x*(1-x)));
  return f(q)+lerp(o.p,o.p.map((x,i)=>o.z[i]-f(x)),q)
 }
 const result={};
 for(const kind of families){
  const stat=Object.fromEntries(levels.map(l=>[l,{peakWidth:0,peakCellFraction:0,headingWidth:0,meanEnvelopeWidth:0,rmse:Object.fromEntries(methods.map(m=>[m,0])),maxError:Object.fromEntries(methods.map(m=>[m,0]))}]));
  for(let j=0;j<rep;j++){
   const g=generate(kind),raw=obs(g),truth=grid.map(g.z),fine=range(1025).map(i=>g.z(i/1024)),samplePeak=Math.max(...fine),refUpper=samplePeak+g.M/(8*1024**2),peakQ=fine.indexOf(samplePeak)/1024,refB=Math.atan(g.yp(peakQ));let prev=null;
   for(const l of levels){
    const o=subset(raw,l),C=certificate(g,o),s=stat[l];
    check("envelope nonempty at all grid points",Math.max(...C.E.map(v=>Math.max(0,v[0]-v[1]))));
    check("true sampled profile lies in envelope",Math.max(...truth.map((v,i)=>Math.max(0,C.E[i][0]-v,v-C.E[i][1]))));
    check("peak lower bound below reference sample peak",Math.max(0,C.lower-samplePeak));check("peak upper bound above reference sample peak",Math.max(0,samplePeak-C.upper));
    check("reference fine-grid peak cell retained",C.cand.includes(Math.min(N-1,Math.floor(peakQ*N)))?0:1,0);
    check("heading at fine-grid peak retained",Math.max(0,C.heading[0]-refB,refB-C.heading[1]));
    // Check all fine-sampled values against a continuous cell upper and direct envelope; analytic proof covers between points.
    for(let k=0;k<fine.length;k++){const q=k/1024,v=envelope(g,o,q);check("fine sampled profile covered",Math.max(0,v[0]-fine[k],fine[k]-v[1]));}
    if(prev){check("nested data narrows peak bounds",Math.max(0,prev.lower-C.lower,C.upper-prev.upper));check("nested data narrows peak candidate cells",C.cand.every(i=>prev.cand.includes(i))?0:1,0);check("nested data narrows heading",Math.max(0,prev.heading[0]-C.heading[0],C.heading[1]-prev.heading[1]))}prev=C;
    s.peakWidth+=(C.upper-C.lower)/samplePeak/rep;s.peakCellFraction+=C.cand.length/N/rep;s.headingWidth+=(C.heading[1]-C.heading[0])*180/pi/rep;s.meanEnvelopeWidth+=sum(C.E.map(v=>v[1]-v[0]))/(N+1)/samplePeak/rep;
    const E=sum(truth.map(x=>x*x));
    const q=grid.map(x=>model(o,x,"QResidual")),p=q.map((x,i)=>clamp(x,...C.E[i]));
    const models={linear:grid.map(x=>model(o,x,"linear")),QResidual:q,HermiteResidual:grid.map(x=>model(o,x,"HermiteResidual")),QClipped:p};
    const mse=z=>sum(z.map((x,i)=>(x-truth[i])**2))/E;
    check("pointwise clipping never increases squared error",Math.max(0,mse(p)-mse(q)));
    for(const m of methods){s.rmse[m]+=mse(models[m])/rep;s.maxError[m]+=Math.abs(Math.max(...models[m])-Math.max(...truth))/samplePeak/rep}
   }
  }
  for(const s of Object.values(stat))for(const m of methods)s.rmse[m]=Math.sqrt(s.rmse[m]);result[kind]=stat
 }
 const pooled=Object.fromEntries(levels.map(l=>[l,{peakWidth:sum(families.map(k=>result[k][l].peakWidth))/families.length,peakCellFraction:sum(families.map(k=>result[k][l].peakCellFraction))/families.length,headingWidth:sum(families.map(k=>result[k][l].headingWidth))/families.length,rmse:Object.fromEntries(methods.map(m=>[m,Math.sqrt(sum(families.map(k=>result[k][l].rmse[m]**2))/families.length)]))}]));
 return {seed:"0x51493434",N,rep,eps,es,families,levels,methods,fixtures:rep*families.length,result,pooled,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
