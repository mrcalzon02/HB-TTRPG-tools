function exercise(){
 const N=8,S=8,rep=120,range=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((s,x)=>s+x,0),counts={};
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 let seed=0x51493333;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const bit=(x,j)=>(x>>j)&1,mask=f=>sum(range(S).map(x=>f(x)?1<<x:0)),unary=range(3).map(j=>mask(x=>bit(x,j))),diff=[[0,1],[1,2],[0,2]].map(([a,b])=>mask(x=>bit(x,a)!==bit(x,b))),cells=[[0,1],[1,2],[0,2]].flatMap(([a,b])=>range(4).map(k=>mask(x=>bit(x,a)===(k&1)&&bit(x,b)===(k>>1)))),parity=mask(x=>bit(x,0)^bit(x,1)^bit(x,2)),queries=[...unary,...diff,...cells,parity,mask(x=>x===7)];
 const unique=[...new Set([...queries])],hist=[],values=[];
 function enumerate(i,left,a){if(i===S-1){hist.push([...a,left]);return}for(let k=0;k<=left;k++)enumerate(i+1,left-k,[...a,k])}
 enumerate(0,N,[]);
 const ev=(h,m)=>sum(h.map((v,i)=>m&(1<<i)?v:0));
 const V=new Map(unique.map(m=>[m,Uint8Array.from(hist,h=>ev(h,m))]));
 const all=range(hist.length),ok=(j,c)=>{const x=V.get(c.m)[j];return x>=c.lo&&x<=c.hi},filter=(cs)=>all.filter(j=>cs.every(c=>ok(j,c)));
 function fixture(kind){
  const h=Array(S).fill(0);for(let j=0;j<N;j++){let x=Math.floor(rand()*S);if(kind==="contextCorrelated"){const z=rand()<.5?0:1,a=rand()<.85?z:1-z,b=rand()<.85?z:1-z;x=a+2*b+4*z}h[x]++}
  let cs=[];
  const add=(m,w)=>{const x=ev(h,m);cs.push({id:"obs"+cs.length,m,lo:Math.max(0,x-w),hi:Math.min(N,x+w)})};
  if(kind==="triangleConflict"){for(const m of diff)cs.push({id:"obs"+cs.length,m,lo:6,hi:8});for(const m of unary)add(m,4)}
  else if(kind==="directConflict"){add(unary[0],0);const v=cs[0].lo;cs.push({id:"obs1",m:unary[0],lo:v===N?N-1:v+1,hi:v===N?N-1:v+1});for(const m of diff)add(m,1)}
  else if(kind==="broad"){for(const m of [...unary,...diff])add(m,2)}
  else if(kind==="pairExact"){for(const m of [...unary,...diff])add(m,0)}
  else{for(const m of [...unary,...diff,...cells.filter((_,j)=>j%4===3)])add(m,1)}
  return {h,cs}
 }
 // Independent exact search with residual-capacity pruning of interval constraints.
 function solve(cs,query=null){
  let count=0,lo=Infinity,hi=-Infinity,visits=0,pruned=0;
  const prefix=cs.map(()=>0),remaining=cs.map(c=>range(S+1).map(i=>{const a=range(S).slice(i).map(j=>!!(c.m&(1<<j)));return {any:a.some(Boolean),all:a.length>0&&a.every(Boolean)}}));
  function visit(i,left,q){
   visits++;
   for(let j=0;j<cs.length;j++){const t=remaining[j][i],l=prefix[j]+(t.all?left:0),u=prefix[j]+(t.any?left:0);if(l>cs[j].hi||u<cs[j].lo){pruned++;return}}
   if(i===S){if(left!==0)return;count++;lo=Math.min(lo,q);hi=Math.max(hi,q);return}
   const max=left,min=i===S-1?left:0;
   for(let k=min;k<=max;k++){for(let j=0;j<cs.length;j++)if(cs[j].m&(1<<i))prefix[j]+=k;visit(i+1,left-k,q+(query!==null&&(query&(1<<i))?k:0));for(let j=0;j<cs.length;j++)if(cs[j].m&(1<<i))prefix[j]-=k}
  }
  visit(0,N,0);return {count,lo,hi,visits,pruned}
 }
 function extrema(ids,m){let lo=Infinity,hi=-Infinity;for(const j of ids){const v=V.get(m)[j];lo=Math.min(lo,v);hi=Math.max(hi,v)}return [lo,hi]}
 function core(cs){let c=cs.slice();for(let i=0;i<c.length;){const next=c.filter((_,j)=>j!==i);if(solve(next).count===0)c=next;else i++}return c}
 const kinds=["broad","pairExact","contextCorrelated","triangleConflict","directConflict"],result={};
 for(const kind of kinds){
  const v={fixtures:rep,consistent:0,localPass:0,pairPass:0,falsePairPass:0,queries:0,meanJointWidth:0,meanSingleWidth:0,meanPairWidth:0,forced:0,narrowedVsPair:0,meanFeasibleHist:0,coreSizes:{},meanSearchVisits:0,meanSearchPruned:0};
  for(let t=0;t<rep;t++){
   const {h,cs}=fixture(kind),E=filter(cs),J=solve(cs);check("pruned search agrees with exhaustive feasibility and count",J.count===E.length);
   const bad=kind.endsWith("Conflict");check("planted outcome",!!E.length===!bad);v.meanSearchVisits+=J.visits/rep;v.meanSearchPruned+=J.pruned/rep;
   const single=cs.map(c=>filter([c])),pairs=[];for(let i=0;i<cs.length;i++)for(let j=i+1;j<cs.length;j++)pairs.push(filter([cs[i],cs[j]]));
   const local=single.every(a=>a.length),pair=pairs.every(a=>a.length);v.localPass+=+local;v.pairPass+=+pair;
   if(!E.length){v.falsePairPass+=+pair;const C=core(cs);check("core infeasible by exhaustive oracle",filter(C).length===0);for(let i=0;i<C.length;i++){const sub=C.filter((_,j)=>j!==i);check("each core deletion admits witness",filter(sub).length>0)}v.coreSizes[C.length]=(v.coreSizes[C.length]||0)+1;continue}
   v.consistent++;v.meanFeasibleHist+=E.length/rep;check("original observed population still admissible",cs.every(c=>ev(h,c.m)>=c.lo&&ev(h,c.m)<=c.hi));
   // All queries use same full and relaxed observation sets.
   for(const m of queries){const a=extrema(E,m),b=solve(cs,m),truth=ev(h,m),sl=single.map(ids=>extrema(ids,m)),pl=pairs.map(ids=>extrema(ids,m)),s=[Math.max(...sl.map(x=>x[0])),Math.min(...sl.map(x=>x[1]))],p=[Math.max(...pl.map(x=>x[0])),Math.min(...pl.map(x=>x[1]))];
    check("joint bounds equal exhaustive extrema",a[0]===b.lo&&a[1]===b.hi&&b.count===E.length);check("truth contained",a[0]<=truth&&truth<=a[1]);check("nested relaxed bounds",s[0]<=p[0]&&p[0]<=a[0]&&a[1]<=p[1]&&p[1]<=s[1]);v.queries++;v.meanJointWidth+=(a[1]-a[0])/N;v.meanSingleWidth+=(s[1]-s[0])/N;v.meanPairWidth+=(p[1]-p[0])/N;v.forced+=+(a[0]===a[1]);v.narrowedVsPair+=+(a[1]-a[0]<p[1]-p[0])
   }
  }
  if(v.queries)for(const k of ["meanJointWidth","meanSingleWidth","meanPairWidth"])v[k]/=v.queries;
  result[kind]=v
 }
 // Minimal exact example with all pairwise constraints individually feasible.
 const cs=diff.map((m,i)=>({id:"D"+i,m,lo:6,hi:8})),c=core(cs);
 check("three-way contradiction and minimal certificate",c.length===3&&filter(c).length===0);
 const example=c.map((_,i)=>{const a=filter(c.filter((_,j)=>j!==i));return {removed:c[i].id,witness:hist[a[0]],counts:c.map(z=>ev(hist[a[0]],z.m))}});
 return {seed:"0x51493333",N,S,rep,queryCount:queries.length,universe:hist.length,kinds,result,example,counts,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
