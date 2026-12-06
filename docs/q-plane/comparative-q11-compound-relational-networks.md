# Q11 — compound relational networks: exact constraints, query closure and conflict provenance

Research continuation, December 2026 Alaska. Comparative register base blob e7155e054b6c8e7d24fbd4c1064179ff91d68f5e (main readback). [Comparative register](comparative-mathematics-research-register.md) · [Joint probability transport](referential-consistency-and-joint-transport.md) · [Q01 structural identity](comparative-mathematics-research-register.md#2-q01-prime-structural-identity) · [Q09 higher-order dependence](comparative-q09-distributed-referentials.md).

Status: established affine binary constraint arithmetic, standard exact factor-graph inference and executed generic discrete comparisons. No physical model, particle or material interaction calculation, new probability law, causal attribution or prime-specific advantage. These binary variables encode arbitrary compatible abstract predicates, not the four signed Q branches or a physical geometry. Preserve original attachment identities, branch, progression, inherited traversal plane, Strange Entry, B, signed Delta, measurement provenance and uncertainty. This exercise only tests one exact algebraic class of constraints.

## 1. Local consistency is not global feasibility

Let x_i be binary (0/1) states. A hard parity relationship on a subset S is XOR_(i in S) x_i = b, b in {0,1}. A constraint with at least two variables permits both states of every individual variable. Generalized arc consistency over initially unrestricted unary domains therefore removes no values even if the entire set of such constraints is contradictory. For example A=B, A=C, B!=C are individually possible; XOR the three equalities over GF(2) to obtain 0=1. Pairwise checking is not a complete global solver. Higher-arity parity factors can additionally have all proper-subset projections unrestricted, so replacing them by pairwise projections loses information (cf. Q09).

The system A x=b over GF(2) describes affine binary constraints. Ordinary Gaussian elimination by row XOR gives:
- inconsistent iff a zero coefficient row has right-hand side one;
- if consistent and rank r, exactly 2^(n-r) feasible assignments, from n-r free binary coordinates;
- an arbitrary parity query c*x either belongs to the row space, in which case its value is determined by the same row combination of b, or does not, in which case both values occur in exactly half the feasible assignments. For the latter, a null-space vector v with c*v=1 exists by row-space/null-space orthogonality; adding v pairs solutions with opposite query values.

The probability of a query in the nonforced case is 1/2 **only if the distribution is uniform over feasible assignments**. Without a within-feasible-set probability model, an unresolved query may have probability anywhere in [0,1]. A hard constraint is not an observed probability. These are conventional linear-algebra results, not a new Q operation or physical interaction law.

## 2. Certificate-preserving relational composition

For each intermediate row store a bitset of original relation IDs, initially a singleton; every row XOR also XORs its certificate. By induction the intermediate relation is exactly the XOR of the named original rows. A derived 0=1 supplies a checkable inconsistent subset. A forced query comes with a subset certifying its value. The certificate need not be minimal or unique; it cannot identify which original observation is wrong, or why the inconsistency arose. Numerical/geometric equality and record identity remain separate. A derived relation should retain references to original constraints, scope, units/type, observation validity and time frame rather than overwrite them.

The tested operator is standard provenance-augmented elimination. Using the same data and arithmetic, a conventional linear solver with elimination certificates gives the same result. A general factor graph can represent the same hard constraints as indicator tables, and arbitrary soft/weighted or nonparity factors in addition. A Q record could dispatch each typed constraint class to an appropriate solver; no proof of general Q network closure or unique representational capability is supplied.

## 3. Exact comparative protocol

Seed 0x514e3131 (Mulberry32). Three variable counts (6,10,14), three network types, 30 independently generated satisfiable and 30 independently generated inconsistent fixtures per size/type. 540 total networks. Each draws a random planted assignment and random distinct variable ordering:
- pairChain: n-1 chain equalities/inequalities plus closure between positions 0 and 2.
- sparseHyper: two designated triple-parity factors overlapping in one variable, plus random distinct arity 3–5 factors up to max(3,floor(.65*n)), excluding the designated closure support. Add closure equal to XOR of the two designated factors (arity four).
- denseHyper: same construction with n+3 initial factors and one closure.
All original RHS values agree with the planted assignment except that the designated closure is flipped in the inconsistent condition. The design deliberately guarantees inconsistency by a short parity dependency; it is not representative of arbitrary constraint networks or noise. Inconsistent and consistent fixtures are separate random draws, not paired versions of the same network.

Compare identical constraint information:
1. Full unary-domain projections of individual factors (local-only diagnostic, deliberately incomplete; not presented as an exact solver).
2. GF(2) row elimination with original-row certificates, counting solutions by rank.
3. Conventional exact tabular sum-product variable elimination with greedy smallest bucket union scope (not necessarily optimal order). Each factor is a 0/1 table, all variables get a unit unary factor. Eliminate a variable by multiplying its incident factors and summing over its two states; product of final scalar factors counts assignments. Reference: [Exact or approximate inference in graphical models: why the choice is dictated by the treewidth, and how variable elimination can be exploited](https://doi.org/10.1111/anzs.12257). A structure-aware conventional XOR solver uses method 2 and avoids generic tabular expansion.
4. Exhaustive enumeration of all binary assignments as exact oracle, feasible at these small sizes.

For every consistent network also test two parity queries: one uniformly random nonzero support, one derived as XOR of the first two constraints. Query count via rank/row-space, exact tabular variable elimination with extra query factor, and exhaustive counts. Compare only the same uniform-feasible probability model. Integer counts remain safely representable in binary64 at these sizes. Bitwise row masks and certificate masks are safe for the tested small dimensions and row counts, not general large-network implementations.

## 4. Feasibility, certificates and query results

- 540 networks; all three exact count methods agreed on every network.
- 270 inconsistent networks; all had unrestricted unary projections (270/270) and valid original-row contradiction certificates.
- 540 queries on consistent networks: 407 forced and 133 ambiguous, all exact query counts agreed. All forced values had valid certificates. This query sample deliberately includes one known-derived query per network, so the forced rate is not a general estimate of observable-network identifiability.

| Variables | Network | Mean rows | Mean rank (consistent) | Mean feasible assignments | Mean contradiction certificate rows | Forced query fraction |
|---:|---|---:|---:|---:|---:|---:|---:|
| 6 | pairChain | 6.000 | 5.000 | 2.000 | 3.000 | 75.00% |
| 6 | sparseHyper | 4.000 | 3.000 | 8.000 | 3.000 | 55.00% |
| 6 | denseHyper | 10.000 | 5.933 | 1.067 | 3.000 | 98.33% |
| 10 | pairChain | 10.000 | 9.000 | 2.000 | 3.000 | 80.00% |
| 10 | sparseHyper | 7.000 | 6.000 | 16.000 | 3.000 | 50.00% |
| 10 | denseHyper | 14.000 | 10.000 | 1.000 | 3.000 | 100.00% |
| 14 | pairChain | 14.000 | 13.000 | 2.000 | 3.000 | 75.00% |
| 14 | sparseHyper | 10.000 | 8.933 | 34.133 | 3.000 | 50.00% |
| 14 | denseHyper | 18.000 | 13.833 | 1.167 | 3.000 | 95.00% |

## 5. Computational structure comparison

For initial feasibility/count only (not the two additional query runs), count row XOR operations in parity elimination, and union-scope assignments visited in tabular elimination. A single row XOR and a single table visit are different operations and these counts are not a runtime speed ratio. Table visits include zero-valued assignments even when products short-circuit. Record maximum union scope across all elimination runs and mean peak number of simultaneously allocated factor entries (including input and new result tables during elimination, excluding JS objects, indices, temporary arrays and other overhead). This is a table-entry count, not actual RAM. The tabular algorithm need not allocate the full union product table; it enumerates its entries and accumulates into a smaller marginalized output. No benchmarking of optimized sparse XOR libraries, solver runtime, memory bytes, or real deployment.

| Variables | Network | Mean row XORs | Mean tabular union visits | Largest union scope (variables) | Mean peak live table entries | Mean original constraint table entries |
|---:|---|---:|---:|---:|---:|---:|
| 6 | pairChain | 3.767 | 26.000 | 3 | 38.000 | 24.000 |
| 6 | sparseHyper | 3.017 | 79.167 | 5 | 75.817 | 51.467 |
| 6 | denseHyper | 18.617 | 124.933 | 6 | 206.667 | 163.200 |
| 10 | pairChain | 6.733 | 42.000 | 3 | 62.000 | 40.000 |
| 10 | sparseHyper | 6.267 | 209.667 | 8 | 141.400 | 107.333 |
| 10 | denseHyper | 32.033 | 808.300 | 9 | 400.417 | 232.133 |
| 14 | pairChain | 9.867 | 58.000 | 3 | 86.000 | 56.000 |
| 14 | sparseHyper | 11.100 | 576.367 | 8 | 238.950 | 170.133 |
| 14 | denseHyper | 46.250 | 2817.933 | 11 | 968.933 | 304.133 |

An arity-k parity equation requires k participating variable IDs plus a right-hand-side bit (or an n-bit support mask and RHS), while a naive binary factor table contains 2^k entries. This is a structural encoding advantage over generic tables, not a demonstrated advantage over a conventional factor graph using specialized parity factors. Certificate storage can add O(m) bits per retained row for m original relations, and dense elimination can lose sparsity. Full general factor-graph inference remains necessary for broader factor types. The general solver does not intrinsically have to use this naive tabular implementation.

## 6. Nonuniform probability limitation

One hundred additional independent 8-variable sparse hypergraph fixtures with positive integer unary weights in {1,2,3}, weighted assignment mass = product of unary weights restricted to feasible assignments. For each, exact weighted tabular partition sum and event numerator agreed with exhaustive weighted sums. 83/100 tested weighted event probabilities differed from the uniform-feasible rank result. Thus rank alone does not determine weighted probabilities even when exact feasibility is known. For a minimal example A=B with unary weights [1,3] on A and [1,1] on B, feasible states 00 and 11 have masses 1 and 3, giving P(A=1)=3/4 rather than 1/2. The weighted factor solver retains this information. No equal-information superiority claim from comparing a rank method that ignores these weights.

## 7. Q11 verdict and integration

A typed relational graph may preserve exact consistency, query closure and checkable conflict provenance using standard specialized algebra. Do not discard higher-arity constraints, reduce them to pairwise summaries or assign independent probabilities after composition. Distinguish a constraint that is forced, ambiguous, contradictory, or dependent on an independently declared probability model. A contradiction witness supports a Q05 reassessment, not automatic blame or a physical interpretation. The specialized parity solver is conventional and exact only for affine binary constraints; no exclusive Q advantage over established specialized solvers. Other relation classes (intervals, nonlinear geometry, uncertain frames, temporal constraints, continuous variables and weighted dependence) need compatible standard solver backends and independent validation. No general network solver implemented beyond this experiment.

Next Q12 — integrated Delta and signal representation versus standard Fourier, wavelet and feature-based methods at equal budgets, including unknown shape families and held-out reconstruction. Q11 first pass complete; real performance, broader factor classes, minimal conflict explanation, independent standalone execution and live website deployment remain unverified.

## Reproduction

4,252 exact repeated assertions passed in-session. Counts: {"planted consistency outcome":540,"rank-derived count equals exhaustive count":540,"tabular factor elimination equals exhaustive count":540,"every factor permits both states of every incident variable":540,"query count agrees with exhaustive":540,"query count agrees with factor inference":540,"forced query certificate valid":407,"conflict certificate XORs to zero equals one":270,"nonforced affine parity balanced under uniform law":133,"weighted factor partition sum equals exhaustive":100,"weighted event numerator equals exhaustive":100,"three-edge example contradiction":1,"explicit nonuniform example":1}. Test topology, constraints, planted contradictions, query policy, sizes and elimination heuristic were provisional design choices; no empirical or physical validation. Full executed source:

```js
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
```
