function exercise(){
 const M=16,maskAll=15,states=Array.from({length:M},(_,i)=>i),pop=m=>{let n=0;while(m){n+=m&1;m>>>=1}return n},sign=(x,m)=>pop(x&m)%2?-1:1,signs=Array.from({length:M},(_,m)=>states.map(x=>sign(x,m))),plus=signs.map(s=>states.filter(i=>s[i]===1)),minus=signs.map(s=>states.filter(i=>s[i]===-1)),sum=a=>a.reduce((a,b)=>a+b,0),entropy=p=>-sum(p.map(x=>x===0?0:x*Math.log2(x))),dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),moment=(p,m)=>dot(p,signs[m]),counts={},errors={};
 function check(k,e,t=1e-9){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51523039),testRandom=rng(0x51544839);
 const order=k=>states.filter(m=>m!==0&&pop(m)<=k),features={independent:order(1),pairwise:order(2),thirdOrder:order(3),parityOnly:[15],pairPlusFourth:[...order(2),15],full:order(4)};
 const methods=Object.keys(features),dimensions=Object.fromEntries(methods.map(k=>[k,features[k].length]));
 // IPF on binary parity partitions. All selected moment constraints are imposed on a positive smoothed target.
 let maxSweeps=0;function fit(target,fs){
  if(fs.length===15)return target.slice();
  const goal=fs.map(m=>sum(plus[m].map(i=>target[i]))),p=Array(M).fill(1/M);
  for(let sweep=1;sweep<=2000;sweep++){
   for(let j=0;j<fs.length;j++){
    const m=fs[j],a=sum(plus[m].map(i=>p[i])),g=goal[j],u=g/a,v=(1-g)/(1-a);
    for(const i of plus[m])p[i]*=u;for(const i of minus[m])p[i]*=v;
   }
   const res=Math.max(...fs.map((m,j)=>Math.abs(sum(plus[m].map(i=>p[i]))-goal[j])));
   if(res<2e-10){maxSweeps=Math.max(maxSweeps,sweep);check("maximum entropy moment matching",res,2e-10);check("fit normalized",Math.abs(sum(p)-1));check("fit strictly positive",p.every(x=>x>0)?0:1,0);return p}
  }
  throw Error("IPF failed to converge");
 }
 const walsh=p=>states.map(m=>moment(p,m)),reconstruct=w=>states.map(x=>sum(states.map(m=>w[m]*signs[m][x]))/M);
 const conditional=p=>Array.from({length:8},(_,c)=>p[c]/(p[c]+p[c+8])); // bit 3 absent => X4=+1.
 const exactParity=[];
 for(const lambda of [-1,-.8,-.3,0,.3,.8,1]){
  const p=states.map(x=>(1+lambda*signs[15][x])/M),mom=walsh(p);
  check("all proper nonconstant moments vanish",Math.max(...mom.slice(1,15).map(Math.abs)),1e-14);
  check("fourth moment equals lambda",Math.abs(mom[15]-lambda),1e-14);
  check("Walsh inverse",Math.max(...reconstruct(mom).map((v,i)=>Math.abs(v-p[i]))),1e-14);
  for(let mask=1;mask<15;mask++){const z=states.filter(x=>(x&mask)===0).reduce((s,x)=>s+p[x],0);check("proper subset all-plus probability uniform",Math.abs(z-2**(-pop(mask))),1e-14)}
  exactParity.push({lambda,entropy:entropy(p),hiddenBits:4-entropy(p),optimalAccuracy:(1+Math.abs(lambda))/2});
 }
 const families=["independent","pairwise","thirdParity","fourthParity","mixed"];
 function generator(kind,r){
  const s=Array.from({length:4},()=>r()<.5?-1:1),flip=m=>states.reduce((v,i)=>i<4&&(m&(1<<i))?v*s[i]:v,1);
  let p;
  if(kind==="independent"){const beta=[.4,.3,.5,.35].map((x,i)=>x*s[i]);p=states.map(x=>Math.exp(sum(beta.map((b,j)=>b*signs[1<<j][x]))))}
  if(kind==="pairwise"){const coeff=[[1,.25],[2,-.3],[4,.2],[8,.15],[9,.65],[10,.45],[6,.5],[12,-.4]].map(([m,b])=>[m,b*flip(m)]);p=states.map(x=>Math.exp(sum(coeff.map(([m,b])=>b*signs[m][x]))))}
  if(kind==="thirdParity")p=states.map(x=>1+.8*flip(11)*signs[11][x]);
  if(kind==="fourthParity")p=states.map(x=>1+.8*flip(15)*signs[15][x]);
  if(kind==="mixed")p=states.map(x=>1+.35*flip(9)*signs[9][x]+.3*flip(11)*signs[11][x]+.25*flip(15)*signs[15][x]);
  const z=sum(p);return p.map(x=>x/z);
 }
 function sample(p,r){const c=[];let s=0;for(const v of p){s+=v;c.push(s)}return()=>{const u=r();let i=0;while(i<15&&u>=c[i])i++;return i}}
 function metrics(pred,truth,held){
  const q=conditional(pred),t=conditional(truth);let loss=0,brier=0,cal=0,kl=0,oracleLoss=0;
  for(let c=0;c<8;c++){const w=truth[c]+truth[c+8],a=t[c],b=q[c];oracleLoss+=w*(-a*Math.log2(a)-(1-a)*Math.log2(1-a));loss+=w*(-a*Math.log2(b)-(1-a)*Math.log2(1-b));brier+=w*(a*(1-b)**2+(1-a)*b*b);cal+=w*(a-b)**2}
  for(let i=0;i<M;i++)kl+=truth[i]*Math.log2(truth[i]/pred[i]);
  const heldLoss=-sum(held.map(i=>Math.log2(i<8?q[i]:1-q[i-8])))/held.length;
  check("conditional excess loss nonnegative",Math.max(0,oracleLoss-loss));check("joint KL nonnegative",Math.max(0,-kl));return {logLoss:loss,excess:loss-oracleLoss,brier,conditionalSquaredError:cal,heldLoss,kl,oracleLoss};
 }
 // Exact information-order decomposition on fixed population laws, using conventional max-entropy projections.
 const hierarchy={};for(const kind of families){
  const p=generator(kind,random),fits=[fit(p,order(1)),fit(p,order(2)),fit(p,order(3)),p],h=fits.map(entropy),gains=[h[0]-h[1],h[1]-h[2],h[2]-h[3]];
  for(const v of gains)check("nested entropy decreases",Math.max(0,-v),1e-8);
  for(let k=0;k<3;k++){const kl=sum(p.map((v,i)=>v*Math.log2(v/fits[k][i])));check("entropy gap equals KL to moment projection",Math.abs(kl-(h[k]-h[3])),2e-8)}
  hierarchy[kind]={entropies:h,gains,total:h[0]-h[3]};
 }
 const sizes=[96,768],rep=100,H=512,summary={};
 for(const n of sizes){
  summary[n]={};
  for(const kind of families){
   const accum=Object.fromEntries(methods.map(k=>[k,{logLoss:0,excess:0,brier:0,conditionalSquaredError:0,heldLoss:0,kl:0,oracleLoss:0}]));
   for(let t=0;t<rep;t++){
    const truth=generator(kind,random),draw=sample(truth,random),hist=Array(M).fill(.5);
    for(let i=0;i<n;i++)hist[draw()]++;
    const target=hist.map(x=>x/(n+8)),drawTest=sample(truth,testRandom),held=Array.from({length:H},drawTest);
    check("smoothed histogram normalized",Math.abs(sum(target)-1));
    const inv=reconstruct(walsh(target));check("sample moment representation exact",Math.max(...inv.map((v,i)=>Math.abs(v-target[i]))));
    const fitted={};
    for(const m of methods){
     const p=fit(target,features[m]);fitted[m]=p;
     const s=metrics(p,truth,held);for(const k of Object.keys(s))accum[m][k]+=s[k]/rep;
    }
    for(const [a,b] of [["independent","pairwise"],["pairwise","thirdOrder"],["thirdOrder","full"],["pairwise","pairPlusFourth"],["pairPlusFourth","full"]])check("nested sample entropy decreases",Math.max(0,entropy(fitted[b])-entropy(fitted[a])),2e-8);
    // Pure parity projection is the exact one-parameter algebraic formula.
    const lam=moment(target,15),closed=states.map(x=>(1+lam*signs[15][x])/M);check("Q parity descriptor equals conventional maximum entropy",Math.max(...closed.map((v,i)=>Math.abs(v-fitted.parityOnly[i]))),1e-9);
   }
   for(const v of Object.values(accum))v.conditionalRMSE=Math.sqrt(v.conditionalSquaredError);
   summary[n][kind]=accum;
  }
 }
 return {seed:"0x51523039",heldSeed:"0x51544839",sizes,rep,H,families,methods,dimensions,exactParity,hierarchy,summary,maxSweeps,counts,errors,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
