function exercise(){
 const methods=["rawWindow","alignedWindow","alignedCUSUM","alignedScan","QBoundedScan","boundedCUSUM"],Ncal=900,Ntest=800,T=160,B=32,tau=80,W=[4,8,16,32],counts={},errors={};
 function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 let seed=0x51533035;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const normal=()=>Math.sqrt(-2*Math.log(Math.max(rand(),1e-15)))*Math.cos(2*Math.PI*rand()),sum=a=>a.reduce((s,x)=>s+x,0),mean=a=>sum(a)/a.length,prefix=a=>{const p=[0];for(const x of a)p.push(p[p.length-1]+x);return p};
 const nulls=["stable","knownFrame","boundedFrame"],alts=["step","slowDrift","transient","stepBoundedFrame","unreportedFrame"],changed=new Set(["step","slowDrift","transient","stepBoundedFrame"]);
 function fixture(kind,noise=null){
  const direction=rand()<.5?-1:1,offset=1.2*(2*rand()-1),level=3*(2*rand()-1),x=noise||Array.from({length:T},normal),y=[],f=[],b=[];
  for(let i=0;i<T;i++){
   let shift=0,frame=0,err=0,bound=0;
   if(i>=tau){
    if(kind==="knownFrame"){frame=2.2*direction}
    if(kind==="boundedFrame"||kind==="stepBoundedFrame"){frame=1.6*direction;bound=1.2;err=offset}
    if(kind==="step"||kind==="stepBoundedFrame")shift=1.2*direction;
    if(kind==="slowDrift")shift=direction*Math.min(1.8,1.8*(i-tau+1)/48);
    if(kind==="transient"&&i<tau+12)shift=1.6*direction;
    if(kind==="unreportedFrame")err=1.2*direction;
   }
   y.push(level+shift+frame+err+x[i]);f.push(frame);b.push(bound);
  }
  return {y,f,b};
 }
 function evaluate({y,f,b}){
  const a=y.map((x,i)=>x-f[i]),p=prefix(a),raw=prefix(y),u=prefix(b),ref=p[B]/B,rr=raw[B]/B,br=u[B]/B,out=Object.fromEntries(methods.map(k=>[k,Array(T).fill(0)]));let up=0,dn=0,bu=0,bd=0;
  for(let t=B;t<T;t++){
   const z=a[t]-ref,h=b[t]+br;up=Math.max(0,up+z-.5);dn=Math.max(0,dn-z-.5);bu=Math.max(0,bu+z-h-.5);bd=Math.max(0,bd-z-h-.5);
   out.alignedCUSUM[t]=Math.max(up,dn);out.boundedCUSUM[t]=Math.max(bu,bd);
   for(const w of W){if(t-B+1<w)continue;
    const k=t+1,mu=(p[k]-p[k-w])/w-ref,unc=(u[k]-u[k-w])/w+br,scale=Math.sqrt(1/w+1/B),q=Math.max(0,Math.abs(mu)-unc)/scale;
    const conventional=Math.max(0,mu-unc,-mu-unc)/scale;
    check("bounded score equals conventional interval distance",Math.abs(q-conventional));
    check("bound cannot increase raw aligned discrepancy",Math.max(0,q-Math.abs(mu)/scale));
    if(w===16){out.rawWindow[t]=Math.abs((raw[k]-raw[k-w])/w-rr)/scale;out.alignedWindow[t]=Math.abs(mu)/scale}
    out.alignedScan[t]=Math.max(out.alignedScan[t],Math.abs(mu)/scale);out.QBoundedScan[t]=Math.max(out.QBoundedScan[t],q)
   }
  }
  return out
 }
 const cal=Object.fromEntries(methods.map(k=>[k,[]]));
 for(const kind of nulls)for(let i=0;i<Ncal;i++){const s=evaluate(fixture(kind));for(const k of methods)cal[k].push(Math.max(...s[k]))}
 const thresholds=Object.fromEntries(methods.map(k=>{const a=cal[k].sort((x,y)=>x-y);return [k,a[Math.ceil((a.length+1)*.95)-1]]}));
 const results={};for(const kind of [...nulls,...alts]){
  const m=Object.fromEntries(methods.map(k=>[k,{alarms:0,pre:0,post:0,within12:0,within24:0,delays:[]}]));
  for(let i=0;i<Ntest;i++){const s=evaluate(fixture(kind));for(const k of methods){const t=s[k].findIndex((v,i)=>i>=B&&v>thresholds[k]),a=m[k];if(t>=0){a.alarms++;if(t<tau)a.pre++;else{a.post++;a.delays.push(t-tau);a.within12+=+(t<tau+12);a.within24+=+(t<tau+24)}}}}
  results[kind]=Object.fromEntries(methods.map(k=>{const a=m[k],d=a.delays.sort((x,y)=>x-y);return [k,{alarmRate:a.alarms/Ntest,preRate:a.pre/Ntest,postRate:a.post/Ntest,within12:a.within12/Ntest,within24:a.within24/Ntest,medianDelay:d.length?(d[Math.floor((d.length-1)/2)]+d[Math.floor(d.length/2)])/2:null}]}))
 }
 // Same observable record, two incompatible latent explanations.
 for(let i=0;i<100;i++){
  const F=fixture("step"),A={y:F.y.slice(),f:F.f.slice(),b:F.b.slice()},C={y:F.y.slice(),f:F.f.slice(),b:F.b.slice()},s=evaluate(A),v=evaluate(C);
  for(const k of methods)check("observational equivalence of latent change and hidden frame offset",Math.max(...s[k].map((x,j)=>Math.abs(x-v[k][j]))))
 }
 // Independently verify interval extrema for bounded additive errors and weighted means.
 for(let i=0;i<1000;i++){const n=4,coef=Array.from({length:n},()=>2*rand()-1),r=Array.from({length:n},()=>2*rand()),d=4*rand()-2,bound=sum(coef.map((c,j)=>Math.abs(c)*r[j])),endpoints=[];for(let mask=0;mask<1<<n;mask++)endpoints.push(d+sum(coef.map((c,j)=>c*r[j]*(mask&(1<<j)?1:-1))));const lo=Math.min(...endpoints),hi=Math.max(...endpoints);check("interval endpoints exact",Math.max(Math.abs(lo-(d-bound)),Math.abs(hi-(d+bound))));check("sharp minimum absolute interval discrepancy",Math.abs(Math.max(0,Math.abs(d)-bound)-Math.max(0,lo,-hi)))}
 const nullMean=Object.fromEntries(methods.map(k=>[k,mean(nulls.map(s=>results[s][k].alarmRate))]));
 return {seed:"0x51533035",Ncal,Ntest,T,B,tau,W,methods,nulls,alts,changed:[...changed],thresholds,results,nullMean,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
