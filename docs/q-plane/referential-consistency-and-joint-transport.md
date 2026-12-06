# Q-Plane — referential consistency and joint probability transport

Research continuation, 2026-12-06 Alaska. Base revision f42b7bee6daab73078f2e0bc8e34f5d14d6f8f34. Related: [quantum measurement and joint observability](quantum-measurement-and-joint-range-observability.md), [moving frames](moving-reference-frames-and-quantum-observation.md), [prime directional ranges](prime-directional-measurement-ranges.md), [origin-plane correction](origin-traversal-plane-correction.md).

Status: exact finite-support probability bookkeeping using standard total variation and max-flow/min-cut, with executed generic synthetic checks. Not a particle-motion model, a physical transition law, a new quantum probability law, or a calibration of Critical Delta. The Q nomenclature, chosen partitions, fixtures and thresholds are provisional research conventions.

## 1. Referential consistency versus physical state change

Preserve the original Q traversal plane, prime progression, attachment identity, full frame transforms, measurement definitions and observation provenance. Distinguish passive coordinate change, grouping or loss of measurement resolution, actual evolution of the measured state, and incompatible observables. A change of numerical representation is not by itself a referential succession or physical interaction.

This exercise assumes a specified compatible classical outcome space (including, where appropriate, grouped outcomes of a declared quantum measurement). Source support is finite and known. The transformation to a destination partition is known and fixed. It is not a substitute for quantum state/effect transformations when observations are incompatible. No continuous particle trajectory is assumed.

Let m_i and q_j be normalized source and observed destination cell masses. Let A_i be the destination indices reachable from at least one allowed support point in source cell i under the declared transformation. All positive-mass source cells must have an allowed destination, including any residual/undefined outcomes if applicable. Unknown within-cell probability allocation is unrestricted. The set of possible target distributions is

    C = { c : c_j=sum_i X_ij, X_ij>=0,
          sum_j X_ij=m_i, X_ij=0 for j not in A_i }.

This is a compact convex polytope. Define the proposed Q-referential discrepancy

    D_Q = min_(c in C) TV(c,q)
        = min_X (1/2) sum_j |sum_i X_ij-q_j|.

It lies in [0,1]. Zero means the observations are compatible under these assumptions, not that the state was unchanged. Positive means at least that much probability mass must be reassigned to make the observations compatible. It does not identify the cause of the discrepancy. This is a statistical/representational descriptor, not a geometric Delta or quantum coherence measure.

## 2. Exact solution by maximum flow and joint exclusion witness

Create a directed network: source to row i capacity m_i; row i to column j for j in A_i with capacity greater than one (effectively infinite here); column j to sink capacity q_j. Let F be its maximum flow. Then

    D_Q = 1-F.

Proof: for any feasible c the total variation equals 1-sum_j min(c_j,q_j). The overlap can be implemented by reducing the row-to-column allocations in each column to the smaller total, which gives a feasible network flow of that overlap. Hence overlap<=F. Conversely, a max flow can be completed by sending each remaining source-row mass to any allowed destination. The resulting c is feasible and has overlap at least F; therefore its TV is at most 1-F. Combining both directions gives equality and an attaining witness.

For any set J of destination cells, let N(J) be the source cells having at least one allowed edge into J. Necessarily

    q(J) <= m(N(J))

for an exactly compatible distribution. By max-flow/min-cut, the maximum violated inequality gives the exact residual:

    D_Q = max_J [q(J)-m(N(J))].

The empty set gives zero. A finite cut crossing no row-column arc has capacity 1-q(J)+m(N(J)) after minimizing over row placement; cuts crossing an arc of capacity greater than one cannot be optimal. This proves the formula. A witness J identifies the jointly incompatible region. Checking each cell's separate upper/lower probability bounds is insufficient.

Worked example: m=[0.5,0.5], allowed sets [[0,1],[2,3]], observed q=[0.4,0.4,0.1,0.1]. Each individual target cell is allowed between 0 and 0.5, so all singleton checks pass. But J={0,1} has target mass 0.8 and accessible source mass 0.5. Exact D_Q=0.3. The matching network gives F=0.7. The computed witness is J=[0,1]. Thus even individually plausible prime ranges can be jointly incompatible.

If the source partition is refined without changing actual support and the fine masses are known, its feasible target set is a subset of the coarse feasible set. Consequently the minimum discrepancy cannot decrease. If full point weights are known, only one destination distribution remains and the residual is its ordinary TV from q. A different partition at equal cell count need not be a refinement; compare empirically rather than assuming prime superiority.

## 3. Reference transformation uncertainty and measurement error

If a single shared transformation is known only to lie in a finite admissible set T, compute the minimum D_Q(T) over its members. Taking the union of all reachable edges is an outer relaxation: it permits incompatible transformation choices across portions of the mass. Its residual is a lower bound on the true shared-transform residual, not a sufficient compatibility test. Example: two source cells with equal masses, frame A maps both into destination 0, frame B maps both into destination 1. q=[0.5,0.5]. Each frame gives residual 0.5, but the union graph gives 0. This is a schematic abstract graph example, not a claim about any particular physical rotation.

If q_obs is independently known to lie within TV error epsilon of the true q and the source graph/masses are exact, then distance-to-C is 1-Lipschitz in TV:

    max(0,D_Q(q_obs)-epsilon) <= D_Q(q_true) <= min(1,D_Q(q_obs)+epsilon).

This follows from the triangle inequality and minimization. In particular D_Q(q_obs)>epsilon rules out exact compatibility under the declared deterministic error bound. If the source masses are uncertain too, let their true and recorded vectors differ by TV<=eta over the same source partition with nonempty allowed sets. Feasible distributions can be moved by at most eta in TV by keeping common row mass and redistributing the remainder along allowed edges. Thus |D_Q(m_true,q_true)-D_Q(m_obs,q_obs)|<=eta+epsilon. These are conditional bounds, not calibrated significance tests. Unknown measurement dependence, support, instrument effects and frame transforms require separate treatment.

Do not assign a physical Critical Delta threshold from this probability residual. An observed discrepancy could reflect a genuine state change, a changed measurement, noise outside its assumed bound, incorrect support, or incorrect calibration. Zero discrepancy can conceal state changes lost through coarse-graining.

## 4. Executed mathematical tests

Seed 0x5154524e, Mulberry32. 700 arbitrary small graph fixtures with 2–7 rows and 2–8 columns; positive random normalized masses, randomly allowed edges (each source row has at least one), plus an exactly compatible target generated by a random allowed transfer for each. Compare numerical flow residual against exhaustive enumeration of all target subsets, recover a cut witness, check the completed distribution and TV. This is generic probability transport rather than a simulation of a physical process. Average random target residual 0.297167.

### Abstract joint-range benchmark

400 fixtures on 384 dimensionless support points (128 Fibonacci-sphere directions times magnitudes 0.5, 1, 2). Source heading is inherited local x and normal is local z; these are local coordinates, not an arbitrary new reference plane. Source radial partitions: 6 bins with boundaries 0, r²/(1+r²) for primes 2,3,5,7,11 and r=p/7, and 1; equal-solid-angle control with 6 equal intervals. Refine with 6 azimuth bins, then the 3 exact magnitude levels. Thus nominal cells 6/36/108. Fixed target partition: 4 equal-solid-angle polar bands times 6 azimuths, plus undefined zero-heading outcome. Coordinate shifts sampled independently in [-0.8,0.8]³; positive support weights sampled uniformly from [0.05,1.05) then normalized. This is a generic vector-valued observation rebinning exercise, not a neutron or physical particle simulation.

For each fixture compute exact passive target q0. Construct a changed probability field by mixing q0 with 30% mass at one randomly selected supported destination cell. This deliberately generated alternative is equivalent to mixing the fine source measure with a point mass at a supported point; it is not a physical change model. Evaluate whether the coarse representation rules out passive compatibility. Illustrative flag threshold D_Q>0.01 (not a statistically calibrated threshold). All passive cases have residual zero within tolerance. Full-resolution mean discrepancy 0.273002; flags 400/400. Source refinement increases storage budget; equal-budget prime vs equal-solid comparisons do not guarantee equal occupied cell count.

| Partition | Representation | Mean minimum discrepancy | Alternatives flagged above 0.01 | Max passive residual |
|---|---|---:|---:|---:|
| prime | radial | 0.025201 | 129/400 | 6.994e-15 |
| prime | angular | 0.137919 | 363/400 | 6.994e-15 |
| prime | joint | 0.201972 | 400/400 | 7.105e-15 |
| equalSolid | radial | 0.027344 | 136/400 | 6.994e-15 |
| equalSolid | angular | 0.142256 | 374/400 | 6.994e-15 |
| equalSolid | joint | 0.210969 | 400/400 | 6.994e-15 |

At the joint level, higher residual (stronger discrimination for these known generated changes) occurred for prime in 120/400, equal-solid in 262/400, ties 18. This is a selected benchmark, not empirical or universal superiority. An alternative that remains compatible is unresolved, not an assertion of no change. The monotone-refinement property follows from feasible-set inclusion, independently of the synthetic scores.

## 5. Proposed next criteria and integration

- Add Q discrepancy and cut witnesses as optional observation-layer diagnostics. Preserve original measures, support, transformations, cell boundaries, measurement uncertainty and observation dependencies.
- Verify full-sphere coverage, residual outcomes, zero-magnitude cases and covariance under common coordinate re-expression. For continuum support, require certified reachable-region relations rather than a sampled approximation presented as exact.
- Test shared frame uncertainty, stochastic measurement mappings, uncertain source/target masses and finite sample calibration. Preserve uncertainty rather than interpreting an arbitrary discrepancy threshold as physical succession.
- Compare equal-budget prime, regular, equal-solid and adaptive representations on held-out abstract distributions. Test multiple observations with a joint rather than independently relaxed feasible set.
- Keep geometrical Critical Delta, B, eccentricity and phase separate. A quantum measurement in a different basis is not generally determined by coarse classical probabilities.

## 6. Verification and reproduction

33,403 individual assertions passed. Repeated mathematical checks, not independent experiments. Maximum residuals and counts:

| Check | Count | Largest numerical discrepancy |
|---|---:|---:|
| cut witness agrees with residual | 6200 | 7.438494264988549e-15 |
| completed distribution normalized | 6200 | 7.105427357601002e-15 |
| completed distribution attains minimum TV | 6200 | 7.0724676115574425e-15 |
| residual domain | 6200 | 0 |
| max flow versus exhaustive subset | 700 | 4.996003610813204e-16 |
| coarse residual bounded by exact change | 5500 | 7.105427357601002e-15 |
| individual interval checks all pass | 1 | 0 |
| joint contradiction despite singleton compatibility | 1 | 5.551115123125783e-17 |
| union over uncertain frames is only relaxation | 1 | 0 |
| refinement cannot reduce inconsistency | 2400 | 5.551115123125783e-16 |

All calculations were executed in-session. No independent physical validation or general prime advantage; standalone execution and live site deployment not yet independently checked.

```js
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
```
