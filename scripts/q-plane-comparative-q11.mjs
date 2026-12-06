function exercise(){
 const counts={},check=(k,v)=>{if(!v)throw Error(k);counts[k]=(counts[k]||0)+1},sum=a=>a.reduce((s,x)=>s+x,0),pop=m=>{let n=0;while(m){m&=m-1;n++}return n},parity=m=>pop(m)&1;
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const random=rng(0x514e3131);
 function shuffled(n){const a=Array.from({length:n},(_,i)=>i);for(let i=n-1;i>0;i--){const j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
 function generate(n,kind,conflict){
  const p=shuffled(n).map(i=>1<<i),truth=Math.floor(random()*(1<<n)),masks=[];let closing=0;
  if(kind==="pairChain"){for(let i=0;i<n-1;i++)masks.push(p[i]|p[i+1]);closing=p[0]|p[2]}
  else{
   masks.push(p[0]|p[1]|p[2],p[2]|p[3]|p[4]);closing=masks[0]^masks[1];
   const target=kind==="sparseHyper"?Math.max(3,Math.floor(.65*n)):n+3;
   while(masks.length<target){const a=shuffled(n),k=3+Math.floor(random()*Math.min(3,n-2)),m=a.slice(0,k).reduce((s,i)=>s|(1<<i),0);if(m!==closing&&!masks.includes(m))masks.push(m)}
  }
  masks.push(closing);
  return {rows:masks.map((m,i)=>({m,b:parity(m&truth)^(conflict&&i===masks.length-1?1:0)})),truth};
 }
 // Exact binary row elimination, maintaining an original-row provenance certificate.
 function reduce(n,rows){
  const basis=Array(n).fill(null);let rank=0,xors=0;
  for(let i=0;i<rows.length;i++){
   let {m,b}=rows[i],cert=1<<i;
   for(let j=n-1;j>=0;j--)if(m&(1<<j)){
    const z=basis[j];if(!z){basis[j]={m,b,cert};rank++;m=0;b=0;cert=0;break}
    m^=z.m;b^=z.b;cert^=z.cert;xors++;
   }
   if(m===0&&b===1)return {consistent:false,rank,basis,cert,xors};
  }
  return {consistent:true,rank,basis,xors};
 }
 function query(n,system,m){
  let b=0,cert=0;
  for(let j=n-1;j>=0;j--)if(m&(1<<j)){const z=system.basis[j];if(z){m^=z.m;b^=z.b;cert^=z.cert}}
  return m===0?{forced:true,value:b,cert}:{forced:false};
 }
 function combine(rows,cert){let m=0,b=0;for(let i=0;i<rows.length;i++)if(cert&(1<<i)){m^=rows[i].m;b^=rows[i].b}return {m,b}}
 const factor=(m,b)=>({m,v:Array.from({length:1<<pop(m)},(_,i)=>+(parity(i)===b))});
 function unaryProjectionFull(rows){for(const {m,b} of rows){const F=factor(m,b),k=pop(m);for(let j=0;j<k;j++)for(let x=0;x<2;x++)if(!F.v.some((v,i)=>v>0&&((i>>j)&1)===x))return false}return true}
 function project(x,m){let v=0,k=0;while(m){const bit=m&-m;if(x&bit)v|=1<<k;k++;m^=bit}return v}
 // Generic tabular sum-product variable elimination; greedy smallest bucket union scope.
 function eliminate(n,rows,weights){
  let fs=[...rows.map(z=>factor(z.m,z.b)),...Array.from({length:n},(_,i)=>({m:1<<i,v:weights?weights[i].slice():[1,1]}))],left=(1<<n)-1,visits=0,maxScope=0,peakLive=sum(fs.map(f=>f.v.length));
  while(left){
   let bit=0,scope=0,best=Infinity;
   for(let v=left;v;v&=v-1){const j=v&-v,u=fs.reduce((s,f)=>f.m&j?s|f.m:s,0),c=pop(u);if(c<best){best=c;bit=j;scope=u}}
   const bucket=fs.filter(f=>f.m&bit),rest=fs.filter(f=>!(f.m&bit)),outMask=scope^bit,values=Array(1<<pop(outMask)).fill(0);
   maxScope=Math.max(maxScope,pop(scope));peakLive=Math.max(peakLive,sum(fs.map(f=>f.v.length))+values.length);
   for(let x=scope;;x=(x-1)&scope){let v=1;for(const F of bucket){v*=F.v[project(x,F.m)];if(v===0)break}values[project(x,outMask)]+=v;visits++;if(x===0)break}
   fs=[...rest,{m:outMask,v:values}];left^=bit;
  }
  return {count:fs.reduce((p,f)=>p*f.v[0],1),visits,maxScope,peakLive};
 }
 function brute(n,rows,qs,weights){
  let count=0,yes=qs.map(()=>0);
  for(let x=0;x<(1<<n);x++)if(rows.every(z=>parity(x&z.m)===z.b)){
   let w=1;if(weights)for(let j=0;j<n;j++)w*=weights[j][(x>>j)&1];
   count+=w;for(let j=0;j<qs.length;j++)if(parity(x&qs[j]))yes[j]+=w;
  }
  return {count,yes};
 }
 const sizes=[6,10,14],kinds=["pairChain","sparseHyper","denseHyper"],rep=30,results=[],tot={networks:0,contradictions:0,localPassContradictions:0,queries:0,forced:0,ambiguous:0};
 for(const n of sizes)for(const kind of kinds){
  let rank=0,solution=0,forced=0,queryN=0,certLen=0,xors=0,visits=0,maxScope=0,peak=0,inputRows=0,tableEntries=0;
  for(let t=0;t<rep;t++)for(const conflict of [false,true]){
   const {rows}=generate(n,kind,conflict),q1=1+Math.floor(random()*((1<<n)-1)),q2=rows[0].m^rows[1].m,qs=[q1,q2],S=reduce(n,rows),V=eliminate(n,rows),E=brute(n,rows,qs);
   tot.networks++;inputRows+=rows.length;tableEntries+=sum(rows.map(z=>1<<pop(z.m)));xors+=S.xors;visits+=V.visits;maxScope=Math.max(maxScope,V.maxScope);peak+=V.peakLive;
   check("planted consistency outcome",S.consistent===!conflict);
   check("rank-derived count equals exhaustive count",E.count===(S.consistent?2**(n-S.rank):0));
   check("tabular factor elimination equals exhaustive count",V.count===E.count);
   const local=unaryProjectionFull(rows);check("every factor permits both states of every incident variable",local);
   if(conflict){
    tot.contradictions++;tot.localPassContradictions+=+local;const W=combine(rows,S.cert);check("conflict certificate XORs to zero equals one",W.m===0&&W.b===1);certLen+=pop(S.cert);
   }else{
    rank+=S.rank;solution+=E.count;
    for(let j=0;j<qs.length;j++){
     const m=qs[j],Q=query(n,S,m),v=Q.forced?Q.value*E.count:E.count/2,A=eliminate(n,[...rows,{m,b:1}]);
     check("query count agrees with exhaustive",v===E.yes[j]);
     check("query count agrees with factor inference",A.count===E.yes[j]);queryN++;tot.queries++;
     if(Q.forced){const W=combine(rows,Q.cert);check("forced query certificate valid",W.m===m&&W.b===Q.value);forced++;tot.forced++}
     else{tot.ambiguous++;check("nonforced affine parity balanced under uniform law",E.yes[j]*2===E.count)}
    }
   }
  }
  results.push({n,kind,networks:2*rep,meanRows:inputRows/(2*rep),meanRank:rank/rep,meanSolutions:solution/rep,meanCertificateRows:certLen/rep,forcedRate:forced/queryN,meanRowXors:xors/(2*rep),meanVEVisits:visits/(2*rep),maxVEScope:maxScope,meanPeakLiveTableEntries:peak/(2*rep),meanInitialConstraintTableEntries:tableEntries/(2*rep)});
 }
 // A stronger conventional solver handles nonuniform weights that rank cannot determine.
 let weightedDifferent=0,weightedN=100;
 for(let t=0;t<weightedN;t++){
  const n=8,{rows}=generate(n,"sparseHyper",false),weights=Array.from({length:n},()=>[1+Math.floor(3*random()),1+Math.floor(3*random())]),m=1<<Math.floor(n*random()),E=brute(n,rows,[m],weights),V=eliminate(n,rows,weights),Q=eliminate(n,[...rows,{m,b:1}],weights),S=reduce(n,rows),q=query(n,S,m),uniform=q.forced?q.value:.5;
  check("weighted factor partition sum equals exhaustive",V.count===E.count);check("weighted event numerator equals exhaustive",Q.count===E.yes[0]);
  weightedDifferent+=+(Math.abs(Q.count/V.count-uniform)>1e-12);
 }
 const exampleRows=[{m:3,b:0},{m:5,b:0},{m:6,b:1}],example=reduce(3,exampleRows);
 check("three-edge example contradiction",!example.consistent&&combine(exampleRows,example.cert).m===0&&combine(exampleRows,example.cert).b===1);
 const W=[{m:3,b:0}],w=[[1,3],[1,1]],wz=eliminate(2,W,w).count,wy=eliminate(2,[...W,{m:1,b:1}],w).count;
 check("explicit nonuniform example",wz===4&&wy===3);
 return {seed:"0x514e3131",sizes,kinds,rep,results,tot,weightedN,weightedDifferent,weightedExample:{partition:wz,event:wy},counts,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
