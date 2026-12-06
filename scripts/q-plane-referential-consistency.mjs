function exercise(){
  const sum=a=>a.reduce((s,x)=>s+x,0),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),eps=1e-12;
  const counts={},errors={};
  function check(k,e,t=2e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
  function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
  const r=rng(0x5154524e),normalize=a=>{const s=sum(a);return a.map(x=>x/s)},tv=(a,b)=>sum(a.map((x,i)=>Math.abs(x-b[i])))/2;
  function solve(m,q,A){
    const n=m.length,k=q.length,S=n+k,T=S+1,N=T+1,g=Array.from({length:N},()=>[]);
    if(Math.abs(sum(m)-1)>1e-10||Math.abs(sum(q)-1)>1e-10||m.some(x=>!Number.isFinite(x)||x<0)||q.some(x=>!Number.isFinite(x)||x<0)||A.length!==n||A.some((a,i)=>a.some(j=>!Number.isInteger(j)||j<0||j>=k)||m[i]>0&&!a.length))throw Error("invalid probability or unsupported source cell");
    function edge(a,b,c){const f={to:b,rev:g[b].length,c},z={to:a,rev:g[a].length,c:0};g[a].push(f);g[b].push(z);return f}
    const start=m.map((v,i)=>edge(S,i,v)),links=A.map((a,i)=>[...new Set(a)].map(j=>({j,e:edge(i,n+j,2)}))),end=q.map((v,j)=>edge(n+j,T,v));
    let F=0,level,ptr;
    function bfs(){level=Array(N).fill(-1);level[S]=0;const queue=[S];for(let h=0;h<queue.length;h++){const v=queue[h];for(const e of g[v])if(e.c>eps&&level[e.to]<0){level[e.to]=level[v]+1;queue.push(e.to)}}return level[T]>=0}
    function dfs(v,f){if(v===T)return f;while(ptr[v]<g[v].length){const e=g[v][ptr[v]];if(e.c>eps&&level[e.to]===level[v]+1){const d=dfs(e.to,Math.min(f,e.c));if(d>eps){e.c-=d;g[e.to][e.rev].c+=d;return d}}ptr[v]++}return 0}
    while(bfs()){ptr=Array(N).fill(0);for(;;){const f=dfs(S,2);if(f<=eps)break;F+=f}}
    const J=Array.from({length:k},(_,j)=>j).filter(j=>level[n+j]<0),set=new Set(J),neighbors=A.map((a,i)=>a.some(j=>set.has(j))?i:-1).filter(i=>i>=0);
    const deficiency=sum(J.map(j=>q[j]))-sum(neighbors.map(i=>m[i]));
    const predicted=q.map((_,j)=>g[T][end[j].rev].c);
    for(let i=0;i<n;i++)if(start[i].c>0&&A[i].length)predicted[A[i][0]]+=start[i].c;
    return {deficit:Math.max(0,1-F),F,J,neighbors,deficiency,predicted};
  }
  function brute(m,q,A){let best=0;for(let mask=0;mask<2**q.length;mask++){let t=0;for(let j=0;j<q.length;j++)if(mask&(1<<j))t+=q[j];for(let i=0;i<m.length;i++)if(A[i].some(j=>mask&(1<<j)))t-=m[i];best=Math.max(best,t)}return best}
  function verify(m,q,A,s,knownUpper){
    check("cut witness agrees with residual",Math.abs(s.deficit-s.deficiency));
    check("completed distribution normalized",Math.abs(sum(s.predicted)-1));
    check("completed distribution attains minimum TV",Math.abs(tv(s.predicted,q)-s.deficit));
    check("residual domain",Math.max(0,-s.deficit,s.deficit-1));
    if(knownUpper!==undefined)check("coarse residual bounded by exact change",Math.max(0,s.deficit-knownUpper));
  }
  const smallN=700;let meanRandomDeficit=0;
  for(let t=0;t<smallN;t++){
    const n=2+Math.floor(6*r()),k=2+Math.floor(7*r()),m=normalize(Array.from({length:n},()=>.01+r())),q=normalize(Array.from({length:k},()=>.01+r())),A=Array.from({length:n},()=>{const a=Array.from({length:k},(_,j)=>j).filter(()=>r()<.35);return a.length?a:[Math.floor(k*r())]});
    const s=solve(m,q,A);verify(m,q,A,s);check("max flow versus exhaustive subset",Math.abs(s.deficit-brute(m,q,A)));meanRandomDeficit+=s.deficit/smallN;
    const feasible=Array(k).fill(0);for(let i=0;i<n;i++){const f=normalize(A[i].map(()=>.01+r()));for(let l=0;l<A[i].length;l++)feasible[A[i][l]]+=m[i]*f[l]}
    const f=solve(m,feasible,A);verify(m,feasible,A,f,0);
  }
  const group={m:[.5,.5],q:[.4,.4,.1,.1],A:[[0,1],[2,3]]},g=solve(group.m,group.q,group.A);
  check("individual interval checks all pass",Math.max(...group.q.map(v=>Math.max(0,v-.5))));
  check("joint contradiction despite singleton compatibility",Math.abs(g.deficit-.3));
  const frameM=[.5,.5],frameQ=[.5,.5],frameA=[[0],[0]],frameB=[[1],[1]],union=[[0,1],[0,1]];
  const ambiguity={A:solve(frameM,frameQ,frameA).deficit,B:solve(frameM,frameQ,frameB).deficit,union:solve(frameM,frameQ,union).deficit};
  check("union over uncertain frames is only relaxation",Math.abs(ambiguity.A-.5)+Math.abs(ambiguity.B-.5)+ambiguity.union);
  // Generic dimensionless vector-valued outcome space, not a physical trajectory model.
  const dirN=128,magnitudes=[.5,1,2],points=[],nr=6,na=6;
  const prime=[2,3,5,7,11],scale=7,edges={prime:[0,...prime.map(p=>p*p/(p*p+scale*scale)),1],equalSolid:Array.from({length:nr+1},(_,i)=>i/nr)};
  function bin(E,u){let i=0;while(i<E.length-2&&u>=E[i+1])i++;return i}
  for(let i=0;i<dirN;i++){const x=1-2*(i+.5)/dirN,phi=(i*Math.PI*(3-Math.sqrt(5)))%(2*Math.PI),h=Math.sqrt(1-x*x),a=Math.floor(na*phi/(2*Math.PI));for(let j=0;j<magnitudes.length;j++)points.push({p:[x,h*Math.cos(phi),h*Math.sin(phi)].map(v=>v*magnitudes[j]),u:(1-x)/2,a,j})}
  const kinds=Object.keys(edges),levels=["radial","angular","joint"],labels={};
  for(const k of kinds){labels[k]={};for(const l of levels)labels[k][l]=points.map(p=>{const b=bin(edges[k],p.u);return l==="radial"?b:l==="angular"?na*b+p.a:(na*b+p.a)*magnitudes.length+p.j})}
  function target(v){const s=Math.hypot(...v);if(s<=eps)return 24;const u=(1-v[0]/s)/2,phi=(Math.atan2(v[2],v[1])+2*Math.PI)%(2*Math.PI);return Math.min(3,Math.floor(4*u))*6+Math.min(5,Math.floor(6*phi/(2*Math.PI)))}
  function rows(P,source,dest){const R=new Map();for(let i=0;i<P.length;i++){if(!R.has(source[i]))R.set(source[i],{mass:0,adj:new Set()});const a=R.get(source[i]);a.mass+=P[i];a.adj.add(dest[i])}return {m:[...R.values()].map(v=>v.mass),A:[...R.values()].map(v=>[...v.adj])}}
  const trials=400,changedWeight=.3,threshold=.01;
  const stats=Object.fromEntries(kinds.map(k=>[k,Object.fromEntries(levels.map(l=>[l,{mean:0,flagged:0,maxPassiveResidual:0}]))]));
  let exactMean=0,exactFlagged=0;
  const wins={primeVsEqualSolid:0,equalSolidVsPrime:0,ties:0};
  for(let t=0;t<trials;t++){
    const P=normalize(points.map(()=>.05+r())),shift=[0,1,2].map(()=>1.6*r()-.8),dest=points.map(p=>target(p.p.map((v,j)=>v-shift[j]))),q0=Array(25).fill(0);P.forEach((p,i)=>q0[dest[i]]+=p);
    const j=dest[Math.floor(r()*dest.length)],q1=q0.map((v,i)=>(1-changedWeight)*v+(i===j?changedWeight:0)),exact=tv(q0,q1);exactMean+=exact/trials;exactFlagged+=+(exact>threshold);
    const scores={};
    for(const k of kinds){let previous=0;for(const l of levels){
      const a=rows(P,labels[k][l],dest),p=solve(a.m,q0,a.A),s=solve(a.m,q1,a.A);
      verify(a.m,q0,a.A,p,0);verify(a.m,q1,a.A,s,exact);check("refinement cannot reduce inconsistency",Math.max(0,previous-s.deficit));
      const b=stats[k][l];b.mean+=s.deficit/trials;b.flagged+=+(s.deficit>threshold);b.maxPassiveResidual=Math.max(b.maxPassiveResidual,p.deficit);previous=s.deficit;if(l==="joint")scores[k]=s.deficit;
    }}
    if(scores.prime>scores.equalSolid+1e-10)wins.primeVsEqualSolid++;else if(scores.equalSolid>scores.prime+1e-10)wins.equalSolidVsPrime++;else wins.ties++;
  }
  return {seed:"0x5154524e",counts,errors,total:sum(Object.values(counts)),small:{fixtures:smallN,meanRandomDeficit},examples:{group:{...group,result:g},uncertainFrames:ambiguity},benchmark:{trials,points:points.length,sourcePartitions:{radial:nr,angular:nr*na,joint:nr*na*magnitudes.length},targetCells:25,changedWeight,threshold,exactMean,exactFlagged,stats,wins}};
}
console.log(JSON.stringify(exercise(),null,2));
