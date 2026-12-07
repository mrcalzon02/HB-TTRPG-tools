function exercise(){
 const X=17,H=3,T=120,rep=120,states=Array.from({length:X},(_,i)=>i-8),contexts=[-2,0,2],families=["stable","knownFrame","step","reciprocalSteps","drift","outliers","stepWithOutliers","hiddenFrame"],methods=["fixed","rolling","greedy","hardDP","robustDP"],counts={},sum=a=>a.reduce((s,x)=>s+x,0);
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 let seed=0x51493535;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const draw=a=>a[Math.floor(rand()*a.length)],clip=(x,a,b)=>Math.max(a,Math.min(b,x)),idx=(h,x)=>h*X+x,ids=Array.from({length:H*X},(_,i)=>i),val=i=>states[i%X],ctx=i=>contexts[Math.floor(i/X)],min=a=>Math.min(...a),pred=(c)=>{const m=min(c),s=ids.filter(i=>c[i]===m);return {lo:Math.min(...s.map(val)),hi:Math.max(...s.map(val)),point:sum(s.map(val))/s.length,context:s.map(ctx),cost:m,ids:s}};
 function generate(kind){
  const h=draw(contexts),base=draw([-3,-2,-1,0,1,2,3]),sign=draw([-1,1]),out=[];
  for(let t=0;t<T;t++){
   let x=base,f=0,hidden=0,spike=0;
   if(kind==="knownFrame"&&t>=50)f=4*sign;
   if(["step","stepWithOutliers"].includes(kind)&&t>=50)x+=4*sign;
   if(kind==="reciprocalSteps"&&t>=40&&t<80)x+=4*sign;
   if(kind==="drift"&&t>=40)x+=sign*Math.min(4,Math.floor((t-40)/12)+1);
   if(kind==="hiddenFrame"&&t>=50)hidden=4*sign;
   if(["outliers","stepWithOutliers"].includes(kind)&&[25,53,94].includes(t))spike=draw([-5,5]);
   const a=t%5===0?0:1,noise=draw([-1,0,1]),y=x+a*h+f+hidden+noise+spike;
   out.push({x,h,a,f,y,noise,spike,hidden});
  }return out;
 }
 const emission=(o,i)=>+(Math.abs(o.y-o.f-val(i)-o.a*ctx(i))>1);
 function update(c,o,penalty,skip,slow=false){
  const result=Array(H*X).fill(Infinity),parent=Array(H*X).fill(-1);
  for(let h=0;h<H;h++){
   let best=Infinity,bestId=-1;
   for(let x=0;x<X;x++){const j=idx(h,x);if(c[j]<best){best=c[j];bestId=j}}
   for(let x=0;x<X;x++){
    const j=idx(h,x),e=emission(o,j)?skip:0;if(!Number.isFinite(e))continue;
    if(slow){for(let z=0;z<X;z++){const k=idx(h,z),v=c[k]+(z===x?0:penalty)+e;if(v<result[j]){result[j]=v;parent[j]=k}}}
    else{const same=c[j],jump=best+penalty;result[j]=Math.min(same,jump)+e;parent[j]=same<=jump?j:bestId}
   }
  }return {c:result,parent};
 }
 function evaluate(D){
  let fixed=ids.map(()=>0),greedy=ids.slice(),hard=ids.map(()=>0),robust=ids.map(()=>0),hardRef=hard.slice(),robustRef=robust.slice(),reset=0,roll=[],fixedBroken=false;
  const trace={},hist=[],parents=[];
  for(const m of methods)trace[m]=[];
  for(let t=0;t<D.length;t++){
   const o=D[t],em=ids.map(i=>emission(o,i));
   fixed=fixed.map((v,i)=>v+em[i]); // best static fit under mismatch count, no reset.
   roll.push(em);if(roll.length>12)roll.shift();
   const rolling=ids.map(i=>sum(roll.map(e=>e[i])));
   let next=greedy.filter(i=>!em[i]);
   if(!next.length){reset++;next=ids.filter(i=>!em[i]);if(!next.length)next=ids.slice()}
   greedy=next;
   const g=ids.map(i=>greedy.includes(i)?0:Infinity);
   const hp=update(hard,o,3,Infinity),rp=update(robust,o,3,1);
   hard=hp.c;robust=rp.c;
   // The hard model can become globally impossible due to an observation outside the state/context support.
   // Keep the failure explicit; robust model always admits an outlier.
   hardRef=update(hardRef,o,3,Infinity,true).c;robustRef=update(robustRef,o,3,1,true).c;
   check("optimized hard DP equals exhaustive transition DP",hard.every((v,i)=>v===hardRef[i]));
   check("optimized robust DP equals exhaustive transition DP",robust.every((v,i)=>v===robustRef[i]));
   if(t>0)check("minimum cumulative robust objective nondecreasing",min(robust)>=hist[hist.length-1]);
   hist.push(min(robust));parents.push(rp.parent);
   for(const [m,c] of [["fixed",fixed],["rolling",rolling],["greedy",g],["hardDP",hard],["robustDP",robust]]){
    if(!Number.isFinite(min(c))){trace[m].push(null);continue}
    const z=pred(c);check("finite ordered candidate interval",z.lo<=z.point&&z.point<=z.hi);trace[m].push(z);
   }
  }
  // Backtrack a globally optimal robust path using the stored predecessor IDs.
  let j=pred(robust).ids[0],path=Array(T);
  for(let t=T-1;t>=0;t--){path[t]=j;j=parents[t][j]}
  let changes=0,skips=0;
  for(let t=0;t<T;t++){skips+=emission(D[t],path[t]);if(t){check("backtracked context unchanged",ctx(path[t])===ctx(path[t-1]));changes+=+(val(path[t])!==val(path[t-1]))}}
  check("backtracked history certifies optimal objective",3*changes+skips===min(robust));
  return {trace,changes,skips,reset};
 }
 const summary={};
 for(const f of families){
  const v={fixtures:rep,greedyResets:0,robustChanges:0,robustSkips:0,methods:Object.fromEntries(methods.map(m=>[m,{mae:0,postMAE:0,width:0,cover:0,contextCover:0,valid:0,postValid:0,invalid:0,settled:0,delaySum:0}]))};
  for(let k=0;k<rep;k++){
   const D=generate(f),R=evaluate(D);v.greedyResets+=R.reset/rep;v.robustChanges+=R.changes/rep;v.robustSkips+=R.skips/rep;
   for(const m of methods){const s=v.methods[m],tr=R.trace[m];for(let t=0;t<T;t++){const z=tr[t];if(!z){s.invalid++;continue}const o=D[t];s.valid++;s.mae+=Math.abs(z.point-o.x);s.width+=z.hi-z.lo;s.cover+=+(z.lo<=o.x&&o.x<=z.hi);s.contextCover+=+z.context.includes(o.h);if(t>=50){s.postValid++;s.postMAE+=Math.abs(z.point-o.x)}}
    if(f==="step"||f==="stepWithOutliers"){let first=-1;for(let t=50;t<=T-5;t++){if(tr.slice(t,t+5).every(z=>z&&Math.abs(z.point-D[t].x)<=1)){first=t;break}}if(first>=0){s.settled++;s.delaySum+=first-50}}
   }
  }
  for(const s of Object.values(v.methods)){for(const k of ["mae","width","cover","contextCover"])s[k]/=s.valid||1;s.postMAE/=s.postValid||1;s.meanSettlingDelay=s.settled?s.delaySum/s.settled:null}
  summary[f]=v;
 }
 // Exhaustively enumerate short histories independently, with context fixed, to validate objective.
 const shortStates=[-1,0,1],shortH=[-1,1];for(let k=0;k<120;k++){
  const obs=Array.from({length:4},(_,t)=>({a:t%2,y:draw([-2,-1,0,1,2])})),cost=(o,x,h)=>+(Math.abs(o.y-x-o.a*h)>0);
  let exhaustive=Infinity;for(const h of shortH){function visit(t,last,c){if(t===obs.length){exhaustive=Math.min(exhaustive,c);return}for(const x of shortStates)visit(t+1,x,c+cost(obs[t],x,h)+(t&&x!==last?3:0))}visit(0,0,0)}
  const ds=shortH.map(h=>{let v=shortStates.map(()=>0);for(const o of obs){const old=v;v=shortStates.map((x,i)=>cost(o,x,h)+Math.min(old[i],Math.min(...old)+3))}return Math.min(...v)});
  check("short history optimum matches exhaustive path enumeration",Math.min(...ds)===exhaustive);
 }
 return {seed:"0x51493535",T,rep,X,H,families,methods,summary,fixtures:rep*families.length,points:rep*families.length*T,counts,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
