function exercise(){
 const L=256,TOTAL=4096,K=8,Ntrain=256,Qtrain=4096,Ntest=1000,SHUFFLES=32,counts={};
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>14),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x51503038),shuffleRandom=rng(0x51474150),sum=a=>a.reduce((s,x)=>s+x,0),normal=r=>Math.sqrt(-2*Math.log(Math.max(r(),1e-15)))*Math.cos(2*Math.PI*r()),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),prefix=a=>{const p=[0];for(const x of a)p.push(p[p.length-1]+x);return p},cells=E=>E.slice(0,-1).map((v,i)=>[v,E[i+1]]),valid=E=>E.length===K+1&&E[0]===0&&E[K]===L&&E.every((v,i)=>Number.isInteger(v)&&(i===0||v>E[i-1]));
 const primes=[2,3,5,7,11,13,17],p0=7,prime=[0,...primes.map(p=>Math.round(L*p*p/(p*p+p0*p0))),L],uniform=Array.from({length:K+1},(_,i)=>L*i/K),angle=Array.from({length:K+1},(_,i)=>Math.round(L*Math.sin(Math.PI*i/(2*K))**2)),widths=cells(prime).map(([a,b])=>b-a);
 const shuffled=Array.from({length:SHUFFLES},()=>{const w=widths.slice();for(let j=w.length-1;j>0;j--){const k=Math.floor(shuffleRandom()*(j+1));[w[j],w[k]]=[w[k],w[j]]}return prefix(w)});
 const composite=[0,...primes.map(p=>Math.round(L*(2*p)**2/((2*p)**2+(2*p0)**2))),L];
 check("scaled composite boundaries identical",composite.every((x,i)=>x===prime[i]));
 for(const E of [prime,uniform,angle,...shuffled])check("partition exhaustive positive cells",valid(E));
 for(const E of shuffled)check("shuffled width multiset identical",cells(E).map(([a,b])=>b-a).sort((a,b)=>a-b).join()===widths.slice().sort((a,b)=>a-b).join());
 const exactUniformWidth=E=>sum(cells(E).map(([a,b])=>(b-a)*(b-a-1)))/(L*(L-1));
 for(const E of shuffled){check("uniform tail objective invariant under width permutations",Math.abs(exactUniformWidth(E)-exactUniformWidth(prime))<1e-14);check("balanced grid no worse for uniform objective",exactUniformWidth(uniform)<=exactUniformWidth(E)+1e-14)}
 const regimes=["uniform","low","central","bimodal","high"];
 function mass(kind,r){
  if(kind==="uniform")return Array(L).fill(TOTAL/L);
  const centers=kind==="bimodal"?[.22+.035*normal(r),.78+.035*normal(r)]:[(kind==="low"?.18:kind==="high"?.82:.5)+.045*normal(r)];
  const s=.045+.075*r(),strengths=centers.map(()=>.8+2*r()),w=Array.from({length:L},(_,i)=>.12+sum(centers.map((c,j)=>strengths[j]*Math.exp(-.5*(((i+.5)/L-c)/s)**2))));
  const total=sum(w),raw=w.map(x=>x*TOTAL/total),a=raw.map(Math.floor),order=raw.map((x,i)=>({i,f:x-a[i]})).sort((a,b)=>b.f-a.f||a.i-b.i);
  for(let j=0;j<TOTAL-sum(a);){ // Compute remaining once below; loop replaced by explicit deterministic allocation.
   break;
  }
  const remainder=TOTAL-sum(a);for(let j=0;j<remainder;j++)a[order[j].i]++;
  check("fine count normalization",sum(a)===TOTAL&&a.every(x=>x>=0));return a;
 }
 function cut(kind,r){
  if(kind==="uniform")return 1+Math.floor((L-1)*r());
  const c=kind==="low"?.18:kind==="high"?.82:kind==="central"?.5:r()<.5?.22:.78;
  return clamp(Math.round(L*(c+.065*normal(r))),1,L-1);
 }
 const training={};
 for(const kind of regimes){
  const r=rng((0x51414400+regimes.indexOf(kind))>>>0),m=Array(L).fill(0),f=Array(L).fill(0);
  for(let t=0;t<Ntrain;t++){const a=mass(kind,r);for(let i=0;i<L;i++)m[i]+=a[i]/(TOTAL*Ntrain)}
  for(let t=0;t<Qtrain;t++)f[cut(kind,r)]++;
  training[kind]={mass:prefix(m),cuts:prefix(f.map(x=>x/Qtrain))};
 }
 function cost(a,b,groups){return sum(groups.map(g=>{const {mass:m,cuts:c}=training[g];return (m[b]-m[a])*(c[b]-c[a+1])}))/groups.length}
 function optimize(groups){
  const D=Array.from({length:K+1},()=>Array(L+1).fill(Infinity)),P=Array.from({length:K+1},()=>Array(L+1).fill(-1));D[0][0]=0;
  for(let k=1;k<=K;k++)for(let b=k;b<=L;b++)for(let a=k-1;a<b;a++){const v=D[k-1][a]+cost(a,b,groups);if(v<D[k][b]){D[k][b]=v;P[k][b]=a}}
  let b=L;const E=[L];for(let k=K;k>0;k--){b=P[k][b];E.push(b)}E.reverse();check("optimized partition valid",valid(E));
  const score=sum(cells(E).map(([a,b])=>cost(a,b,groups)));check("dynamic programming objective reproduced",Math.abs(score-D[K][L])<1e-12);
  for(const A of [prime,uniform,angle,...shuffled])check("trained optimum no worse than fixed grid in training objective",score<=sum(cells(A).map(([a,b])=>cost(a,b,groups)))+1e-12);
  return {edges:E,trainingObjective:score};
 }
 const designs=Object.fromEntries(regimes.map(k=>[k,optimize([k])])),robust=optimize(regimes);
 function bounds(E,m,a,b){let lo=0,hi=0;for(let i=0;i<K;i++){if(E[i]>=a&&E[i+1]<=b)lo+=m[i];if(Math.min(E[i+1],b)>Math.max(E[i],a))hi+=m[i]}return [lo,hi]}
 function metric(E,pr,a,b){const m=cells(E).map(([x,y])=>pr[y]-pr[x]),[lo,hi]=bounds(E,m,a,b),truth=pr[b]-pr[a];check("integer mass retained exactly",sum(m)===TOTAL);check("sharp finite-support bounds contain actual event",lo<=truth&&truth<=hi&&lo>=0&&hi<=TOTAL);return [(hi-lo)/TOTAL,Math.abs((lo+hi)/2-truth)/TOTAL,+(lo===hi)]}
 // Explicit small-support exhaustive allocation check, with known allowed bins and all integer masses.
 let sharpFixtures=0;
 for(let m0=0;m0<=5;m0++)for(let m1=0;m1<=5;m1++)for(let a=0;a<=4;a++)for(let b=a;b<=4;b++){
  let actualLo=Infinity,actualHi=-Infinity;
  for(let x=0;x<=m0;x++)for(let y=0;y<=m1;y++){const p=[x,m0-x,y,m1-y],t=sum(p.slice(a,b));actualLo=Math.min(actualLo,t);actualHi=Math.max(actualHi,t)}
  let lo=0,hi=0;for(const [i,m] of [[0,m0],[1,m1]]){const x=2*i,y=x+2;if(a<=x&&y<=b)lo+=m;if(Math.min(y,b)>Math.max(x,a))hi+=m}
  check("enumerated sharp bounds attain extrema",lo===actualLo&&hi===actualHi);sharpFixtures++;
 }
 const summary={};
 for(const kind of regimes){
  const active=kind==="high"?designs.low.edges:designs[kind].edges,books={prime,uniformSolidAngle:uniform,uniformPolarAngle:angle,taskDesigned:active,robustDesigned:robust.edges},all={...books,...Object.fromEntries(shuffled.map((E,i)=>["shuffle"+i,E]))},acc=Object.fromEntries(Object.keys(all).map(k=>[k,{tailWidth:0,intervalWidth:0,tailMidpointMAE:0,intervalMidpointMAE:0,tailExact:0,intervalExact:0}]));
  for(let t=0;t<Ntest;t++){
   const p=prefix(mass(kind,random)),k=cut(kind,random),j=cut(kind,random),a=Math.min(k,j),b=Math.max(k,j);
   for(const [name,E] of Object.entries(all)){
    const tail=metric(E,p,0,k),interval=metric(E,p,a,b),s=acc[name];
    s.tailWidth+=tail[0]/Ntest;s.tailMidpointMAE+=tail[1]/Ntest;s.tailExact+=tail[2]/Ntest;
    s.intervalWidth+=interval[0]/Ntest;s.intervalMidpointMAE+=interval[1]/Ntest;s.intervalExact+=interval[2]/Ntest;
   }
  }
  const variants=Object.entries(acc).filter(([k])=>k.startsWith("shuffle")).map(([,v])=>v),avg=Object.fromEntries(Object.keys(variants[0]).map(k=>[k,sum(variants.map(v=>v[k]))/variants.length])),out=Object.fromEntries(Object.keys(books).map(k=>[k,acc[k]]));out.shuffledGapMean=avg;
  summary[kind]={methods:out,shufflesBetterTail:variants.filter(v=>v.tailWidth<acc.prime.tailWidth-1e-12).length,shufflesBetterInterval:variants.filter(v=>v.intervalWidth<acc.prime.intervalWidth-1e-12).length,shuffledTailRange:[Math.min(...variants.map(v=>v.tailWidth)),Math.max(...variants.map(v=>v.tailWidth))],shuffledIntervalRange:[Math.min(...variants.map(v=>v.intervalWidth)),Math.max(...variants.map(v=>v.intervalWidth))]};
 }
 return {seed:"0x51503038",shuffleSeed:"0x51474150",L,TOTAL,K,Ntrain,Qtrain,Ntest,SHUFFLES,prime,uniform,angle,widths,designs,robust,sharpFixtures,exactUniform:{prime:exactUniformWidth(prime),uniform:exactUniformWidth(uniform),angle:exactUniformWidth(angle)},summary,counts,assertions:sum(Object.values(counts)),payload:{massBits:7*13,boundaryBits:7*8,totalBits:7*21}};
}
console.log(JSON.stringify(exercise(),null,2));
