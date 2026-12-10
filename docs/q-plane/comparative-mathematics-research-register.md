# Q-Plane — comparative mathematics research register and Q01

December 6, 2026 (Alaska). Base revision c81dd028335b22e7d9a0f4a84a1b2c326f7f4dd5. Owner direction: chart comparative usefulness against existing mathematics and investigate in turn. [Foundations](../q-plane-math-theory.md) · [Cross-domain experiments](cross-domain-application-experiments.md) · [Referential holonomy](referential-holonomy-and-prime-reciprocity.md) · [Coupled distributed referentials](coupled-distributed-referentials-and-shared-information.md).

Status: proposed comparison program, exact abstract arithmetic identities and executed discrete encoding exercises. No claim of novelty or general superiority. Original Q geometry, attachment identity, signed Delta, prime probability ranges and metric distances remain distinct. No physical interaction model or physical validation.

## 1. Comparative research register

| ID | Q development | Conventional comparator | Evaluation | Status |
|---|---|---|---|---|
| Q01 | Prime structural identity | Integer encoding, tuples, count vectors, Gödel numbering | Exact identity, collisions, algebra, bit cost, actual runtime | First pass executed |
| Q02 | Self-referential Delta | Hermite, B-splines, parametric curves | Equal observations; held-out shape error, uncertainty, compactness | [First pass executed](comparative-q02-delta-reconstruction.md) |
| Q03 | Fractional progression reconciliation | Rational arithmetic, interval intersections, resampling | Mass conservation, exactness, round-trip loss, cost | [First pass executed](comparative-q03-fractional-reconciliation.md) |
| Q04 | Prime-product holonomy | Spherical geometry and parallel transport | Nonprime controls, inverse ambiguity, conditioning | [First pass executed](comparative-q04-holonomy-identifiability.md) |
| Q05 | Referential succession | Change-point and state-space methods | False alarms, delay, uncertainty, regime shift | [First pass executed](comparative-q05-referential-succession.md) |
| Q06 | Strange Entry and directional arithmetic | Vector calculus, spherical geometry, SLERP | Covariance, angular error, degeneracy, cost | [First pass executed](comparative-q06-directional-arithmetic.md) |
| Q07 | Moving referential transforms | Lie groups and standard frame transforms | Round-trip invariance, uncertainty, conditioning, cost | [First pass executed](comparative-q07-moving-referentials.md) |
| Q08 | Prime probability and exclusion | Quantization, belief/plausibility, imprecise probability | Equal bits/evidence, coverage, width, matched irregular controls | [First pass executed](comparative-q08-prime-probability-exclusion.md) |
| Q09 | Distributed referentials | Multivariate statistics, random fields | Joint uncertainty, higher-order ambiguity, calibration | [First pass executed](comparative-q09-distributed-referentials.md) |
| Q10 | Mutual influence and coherence | Jacobians, sensitivity, canonical correlation | Matched predictive information, identifiability, uncertainty | [First pass executed](comparative-q10-temporal-influence-and-coherence.md) |
| Q11 | Compound relational networks | Factor graphs, typed relations, constraint solving | Feasibility, witnesses, storage, runtime | [First pass executed](comparative-q11-compound-relational-networks.md) |
| Q12 | Integrated Delta and signals | Fourier, wavelets, feature extraction | Equal bit/compute budget, unseen classes, reconstruction | [First pass executed](comparative-q12-integrated-delta-signals.md) |

For each track record assumptions, information retained, strong conventional comparators, equal observation and storage budgets where appropriate, known-answer checks, counterexamples, measured errors, complexity, actual runtime and memory when benchmarked, and reproducible code. Distinguish proof from synthetic evidence and empirical validation. Equivalence and negative results count as findings.

Prior comparisons: restricted Q-Delta versus Hermite on synthetic sinusoidal-family hidden-mode curves gave normalized RMSE 0.092757 versus 0.143752; the generator favored the Q family. Three descriptors matched full-template classification on five selected waveform families; no actual memory or runtime benchmark. Equal eight-bin prime ranges beat uniform boundaries in a concentrated-query example and lost on three other regimes; no evidence primality itself caused the result. See cross-domain experiments for protocols and limitations.

## 2. Q01: prime structural identity

Can prime attachment labels carry identity, directed roles and ordered history as efficiently or usefully as existing encodings? Established comparator: prime-power sequence encoding is used in [Gödel numbering](https://plato.stanford.edu/Entries/goedel-incompleteness/sup1.html). Unique factorization identifies a multiset of primes, not their order.

### Pair identity

Assign distinct prime labels p_i to N referentials, with a known dictionary. U(i,j)=p_i*p_j is injective on unordered pairs with repetitions, but not directed pairs. O(i,j)=p_i*p_j^2 is injective on directed pairs: exponents 1 and 2 identify source and target, or exponent 3 identifies a repeated label. R(i,j)=p_j/p_i in lowest terms preserves ordered distinct endpoints, but all self-references map to 1. R(i,j)R(j,k)=R(i,k); all intermediate identities cancel. A closed chain gives 1. Ratio equality therefore cannot substitute for structural equality.

Conventional ordered code i*N+j is equally injective, with fixed width ceil(log2(N^2)). Unordered combinations with repetitions number N(N+1)/2 and can be ranked in ceil(log2(N(N+1)/2)) bits. Enumerated every ordered pair for N=16,64,256; prime decoding checked exhaustively at 16 and 64 and every 17th deterministic case at 256. Exact BigInt codes compared by exact equality. Payload bit lengths exclude shared dictionary, framing, provenance and geometry; they are not measured RAM usage. Ordered and unordered encodings compared separately.

| Labels | Ordered pairs | Unordered product codes | Ordered role codes | Ratio codes | Packed ordered bits | Role-tagged mean bits | Role-tagged maximum bits |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | 256 | 136 | 256 | 241 | 8 | 12.66 | 18 |
| 64 | 4096 | 2080 | 4096 | 4033 | 12 | 20.01 | 25 |
| 256 | 65536 | 32896 | 65536 | 65281 | 16 | 27.33 | 32 |

| Labels | Fixed unordered-rank bits | Mean unordered product bits | Max unordered product bits |
|---:|---:|---:|---:|
| 16 | 8 | 8.61 | 12 |
| 64 | 12 | 13.51 | 17 |
| 256 | 16 | 18.39 | 22 |

### Path history

Enumerated all 8^5 = 32,768 ordered sequences of five labels, with repetitions. Compare reduced endpoint ratio; product of node primes; product of distinct directed-edge primes (one prime per ordered edge); positional prime encoding product_j p_{i_j}^{2^j}; and base-8 packed sequence. Position exponents encode each position as a unique binary bit in the corresponding prime's exponent, even if a label repeats. Decoding needs the fixed dictionary and length.

| Encoding | Distinct codes | Preserves full ordered history |
|---|---:|---|
| endpointRatio | 57 | No |
| nodeProduct | 792 | No |
| edgeProduct | 28596 | No |
| positionTagged | 32768 | Yes |
| packed | 32768 | Yes |

Paths A→B→A→C→A and A→C→A→B→A have identical endpoints, node multiplicities and directed edge multiplicities but distinct histories. Both edge products coincide. Commutative accumulation alone cannot preserve chronology.

Five-node sequences use 15 bits with conventional packed encoding versus mean 90.44 bits and worst 132 bits with this position-tagged prime encoding. Node and edge products are lossy summaries, not equivalent full-sequence encodings. Fixed dictionary of eight primes; worst positional integer p_max^(2^k-1), so its bit length grows exponentially in path length, unlike packed indices. This result applies to this simple positional construction, not every possible prime encoding.

| Path length | Packed bits | Position-tagged prime worst bits |
|---:|---:|---:|
| 2 | 6 | 13 |
| 4 | 12 | 64 |
| 8 | 24 | 1084 |
| 12 | 36 | 17396 |
| 16 | 48 | 278388 |

### Useful exact multiset operations

For nonnegative integer count vectors a,b on a fixed prime dictionary, M(a)=product p_i^a_i. Then multiplication M(a)M(b)=M(a+b); M(a) divides M(b) iff every a_i<=b_i; gcd encodes componentwise minimum; lcm encodes componentwise maximum. Union means max multiplicity, not addition. This is an isomorphism with count-vector addition and coordinatewise order, not new arithmetic. Verified four identities on 2,000 seeded count-vector pairs (8 labels, counts 0..4). No assertion that BigInt operations outperform vector operations.

## 3. Q01 conclusions and next experiment

Role tagging can preserve direction, but the tested encodings are larger than conventional packed alternatives. Prime products may be useful auxiliary signatures for multiset operations; an ordered sequence or equivalent lossless representation is necessary when chronology matters. Retain separately directed ratio (net endpoint relation), multiset accumulation and ordered composition. Numeric encoding cannot recover branch, geometry, phase, uncertainty or provenance that was never encoded. Prime labels used as geometric coordinates are not the same as these optional discrete codes. No prime-specific efficiency advantage demonstrated.

Q02 is next: compare self-referential eccentric Delta against strong conventional curve models under equal boundary observations and equal model complexity where possible, using both in-family and out-of-family shapes. Include identifiability counterexamples and uncertainty calibration. Q03–Q12 remain staged. No measurements of RAM or wall-clock time were performed in Q01.

## 4. Reproduction

120,805 exact repeated assertions passed in-session. Counts: {"ordered prime decoding":8208,"packed pair decoding":69888,"unordered cardinality":3,"ordered cardinality":3,"ratio cardinality":3,"ratio telescoping":32768,"prime path decoding":1928,"path role uniqueness":1,"packed uniqueness":1,"multiset count":1,"same edge multiset different history":1,"multiplication adds counts":2000,"divisibility is containment":2000,"gcd is multiset intersection":2000,"lcm is max-multiplicity union":2000}. No independent standalone execution, website deployment, or physical validation. Dictionary sizes, encoding choices and order of investigations are proposed research conventions.

```js
function exercise(){
 const P=[];for(let n=2;P.length<256;n++){if(P.every(p=>p*p>n||n%p!==0))P.push(n)}
 const bits=n=>n===0n?0:n.toString(2).length,clog=n=>bits(n-1n),sum=a=>a.reduce((s,v)=>s+v,0),gcd=(a,b)=>{while(b){const t=a%b;a=b;b=t}return a},counts={};
 function check(k,v){if(!v)throw Error(k);counts[k]=(counts[k]||0)+1}
 function decode(x,p){let a=-1,b=-1;for(let i=0;i<p.length;i++){let e=0;while(x%p[i]===0n){x/=p[i];e++}if(e===1){if(a>=0)return null;a=i}else if(e===2){if(b>=0)return null;b=i}else if(e===3){if(a>=0||b>=0)return null;a=b=i}else if(e!==0)return null;if(x===1n)break}return x===1n&&a>=0&&b>=0?[a,b]:null}
 const pairs=[];
 for(const n of [16,64,256]){
  const p=P.slice(0,n).map(BigInt),U=new Set(),O=new Set(),R=new Set();let bu=0,bo=0,mu=0,mo=0;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
   const a=p[i],b=p[j],u=a*b,o=a*b*b,g=gcd(a,b);U.add(String(u));O.add(String(o));R.add(String(b/g)+"/"+String(a/g));
   const x=bits(u),y=bits(o);bu+=x;bo+=y;mu=Math.max(mu,x);mo=Math.max(mo,y);
   if(n<256||(i*257+j)%17===0){const d=decode(o,p);check("ordered prime decoding",d&&d[0]===i&&d[1]===j)}
   check("packed pair decoding",Math.floor((i*n+j)/n)===i&&(i*n+j)%n===j)
  }
  check("unordered cardinality",U.size===n*(n+1)/2);check("ordered cardinality",O.size===n*n);check("ratio cardinality",R.size===n*(n-1)+1);
  pairs.push({labels:n,largestPrime:P[n-1],pairs:n*n,unordered:U.size,ordered:O.size,ratios:R.size,packedOrderedBits:clog(BigInt(n*n)),packedUnorderedBits:clog(BigInt(n*(n+1)/2)),productMeanBits:bu/(n*n),productMaxBits:mu,roleMeanBits:bo/(n*n),roleMaxBits:mo})
 }
 const n=8,k=5,p=P.slice(0,n).map(BigInt),ep=P.slice(0,n*n).map(BigInt),sets={endpointRatio:new Set(),nodeProduct:new Set(),edgeProduct:new Set(),positionTagged:new Set(),packed:new Set()};let roleBits=0,roleMax=0,nodeBits=0,edgeBits=0;
 for(let t=0;t<n**k;t++){
  let x=t;const a=Array(k);for(let j=k-1;j>=0;j--){a[j]=x%n;x=Math.floor(x/n)}
  let m=1n,e=1n,o=1n,b=0n,num=1n,den=1n;
  for(let j=0;j<k;j++){m*=p[a[j]];o*=p[a[j]]**(1n<<BigInt(j));b=b*BigInt(n)+BigInt(a[j]);if(j){e*=ep[a[j-1]*n+a[j]];num*=p[a[j]];den*=p[a[j-1]]}}
  const f=p[a[0]],l=p[a[k-1]],g=gcd(f,l);
  sets.endpointRatio.add(String(l/g)+"/"+String(f/g));sets.nodeProduct.add(String(m));sets.edgeProduct.add(String(e));sets.positionTagged.add(String(o));sets.packed.add(String(b));
  roleBits+=bits(o);nodeBits+=bits(m);edgeBits+=bits(e);roleMax=Math.max(roleMax,bits(o));check("ratio telescoping",num*f===den*l);
  if(t%17===0){let z=o;const d=Array(k).fill(-1);for(let i=0;i<n;i++){let h=0;while(z%p[i]===0n){z/=p[i];h++}for(let j=0;j<k;j++)if((h>>j)&1){if(d[j]>=0)throw Error("invalid position");d[j]=i}}check("prime path decoding",z===1n&&d.every((v,i)=>v===a[i]))}
 }
 const cardinality=Object.fromEntries(Object.entries(sets).map(([a,b])=>[a,b.size]));
 check("path role uniqueness",cardinality.positionTagged===n**k);check("packed uniqueness",cardinality.packed===n**k);check("multiset count",cardinality.nodeProduct===792);
 const A=[0,1,0,2,0],B=[0,2,0,1,0],edge=a=>a.slice(1).reduce((s,j,i)=>s*ep[a[i]*n+j],1n);
 check("same edge multiset different history",edge(A)===edge(B)&&A.join()!==B.join());
 let seed=0x51535452;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const code=a=>a.reduce((s,e,i)=>s*p[i]**BigInt(e),1n);
 for(let t=0;t<2000;t++){const a=p.map(()=>Math.floor(rand()*5)),b=p.map(()=>Math.floor(rand()*5)),u=code(a),v=code(b),g=gcd(u,v);
 check("multiplication adds counts",u*v===code(a.map((x,i)=>x+b[i])));check("divisibility is containment",(v%u===0n)===a.every((x,i)=>x<=b[i]));check("gcd is multiset intersection",g===code(a.map((x,i)=>Math.min(x,b[i]))));check("lcm is max-multiplicity union",u/g*v===code(a.map((x,i)=>Math.max(x,b[i]))))}
 const growth=[2,4,8,12,16].map(k=>({length:k,packedBits:3*k,primeWorstBits:bits(p[n-1]**((1n<<BigInt(k))-1n))}));
 return {pairs,path:{labels:n,length:k,total:n**k,cardinality,packedBits:3*k,roleMeanBits:roleBits/n**k,roleMaxBits:roleMax,nodeMeanBits:nodeBits/n**k,edgeMeanBits:edgeBits/n**k,collision:[A,B]},growth,counts,assertions:sum(Object.values(counts))};
}
console.log(JSON.stringify(exercise(),null,2));
```

## 5. Q02 — reconstruction and uncertainty comparison

[Full Q02 investigation](comparative-q02-delta-reconstruction.md) · [Executable benchmark](../../scripts/q-plane-comparative-q02.mjs). Six synthetic scalar normal-profile families; 1,800 calibration and 3,000 held-out curves. Boundary-only Q RMSE 29.533% versus Hermite 31.489% in the chosen equal-family mixture. At matched interior data, Q plus residual correction 23.364% versus conventional clamped spline 23.371%: effectively equivalent. Q boundary-only sine-family calibration covered just 16.67% across the six test families, versus 93.07% with separately matched calibration. An exact positive hidden-mode family preserves all stated finite observations while allowing unbounded Maximum Delta unless additional restrictions are supplied. No universal interpolation advantage or physical validation established. Q02 first pass executed; Q03 next. The original signed Delta and full 3D peak heading B are preserved and were not replaced by this scalar exercise.

## 6. Q03 — fractional progression reconciliation

[Full Q03 investigation](comparative-q03-fractional-reconciliation.md) · [Executable benchmark](../../scripts/q-plane-comparative-q03.mjs). Tested 2,000 rational coordinate fixtures and 1,800 probability distributions. Exact fractional coordinate maps compose and invert when they share an underlying coordinate and domain; ordinary piecewise linear interpolation is equivalent. Range transfers under a piecewise constant density are equivalent to conventional conservative remapping and cumulative-distribution interpolation. Exact arithmetic preserves total mass but repeated rebinning discards subcell information; retaining original cells and masses prevents further distortion of the declared source representation. Equal-width grids had lower average direct-remapping error than the selected prime-scaled grids in the smooth and sparse-peak fixtures (independent draws with matching rules, not paired significance tests). All 39,203 repeated assertions passed. Unknown within-cell allocation requires bounds and provenance, not invented precision. Q04 is next: prime-product holonomy, conventional spherical geometry, inverse conditioning and matched nonprime controls. No full signed arithmetic, prime-specific advantage, physical validation or runtime/storage benchmark is established.

## 7. Q04 — holonomy conditioning and attachment identifiability

[Full Q04 investigation](comparative-q04-holonomy-identifiability.md) · [Executable benchmark](../../scripts/q-plane-comparative-q04.mjs). Verified the established spherical holonomy formula and its product and azimuth derivatives. All 136 unordered prime-pair signatures are exactly distinct, but scaled composite labels give identical normalized geometry, so primality itself is not required. A heuristic nonprime separation-designed progression with the same radial span and label count increased the minimum log-product gap by about 3.49 times. Across 12,000 paired synthetic observation scenarios and five dictionaries, all true pairs remained within bounded-error admissible sets. At +/-0.1 degree holonomy error and exact azimuth, prime unique recovery was 57.87%, equal radial spacing 46.13%, and designed progression 65.10%; with +/-1 degree azimuth error these fell to 13.60%, 12.07% and 18.60%. Preserve ambiguous candidate sets rather than factor noisy observations as exact integers. The 96,012 repeated assertions passed. No physical interpretation, general prime advantage, actual runtime/storage measurement or independent standalone validation is claimed. Q05 next: referential succession versus standard changepoint methods, with held-out false-alarm, delay and drift tests.

## 8. Q05 — referential succession and bounded uncertainty

[Full Q05 investigation](comparative-q05-referential-succession.md) · [Executable benchmark](../../scripts/q-plane-comparative-q05.mjs). Six first-alarm detectors compared on 2,700 calibration and 6,400 held-out synthetic sequences. A bounded-uncertainty multiscale scan is exactly equivalent to a conventional interval-distance scan. At roughly matched pooled null alarm rates (5.46% Q scan, 4.83% aligned scan, 4.92% bounded CUSUM), the respective post-change detection rates were 98.00%, 70.00%, 97.75% for a clean step; 88.88%, 23.13%, 90.00% for a transient; and 25.50%, 53.50%, 29.25% for a step with bounded frame uncertainty. Incorporating declared uncertainty improves some tasks but can conceal real changes. The Q scan had 6.38% stable-null alarms and 3.62% bounded-frame-null alarms; pooled calibration does not imply identical per-family error rates. An unreported frame shift and a latent state shift can yield identical observations, so no first-alarm detector can distinguish their causes from these data alone. All 8,484,200 repeated numerical checks passed. This is an initial synthetic detection benchmark, not full state-space estimation, post-succession adaptation, a physical Critical Delta law or an exclusive Q advantage. Q06 is next: directional arithmetic, covariance and degeneracy versus standard spherical geometry and SLERP.

## 9. Q06 — directional arithmetic and oriented referentials

[Full Q06 investigation](comparative-q06-directional-arithmetic.md) · [Executable benchmark](../../scripts/q-plane-comparative-q06.mjs). Compared abstract directional operations on S² with standard SO(3) oriented frame composition. A proposed local tangent-step operator is exactly conventional spherical exponential-map motion with minimal-rotation transport; its composition is associative for full rotations and not generally commutative. The same initial heading with a different roll produced a 75.522488-degree difference after the same local 60-degree step in the explicit counterexample. Across 3,000 paired local-step fixtures, naive tangent-coordinate addition diverged from sequential transport, with RMS deviations 0.009823, 0.264823, 2.044884, 14.207453 and 37.013182 degrees at step sizes 5, 15, 30, 60 and 90 degrees. Stable standard atan2 and half-angle formulas preserved angular precision near coincident and opposite endpoints better than acos; they do not resolve the missing rotation axis at exact antipodes. The SLERP comparison uses its own constant-angular-rate geodesic as the target, not independent physical truth. All 52,006 numerical assertions passed. The oriented tangent frame is separate from the actual inherited traversal plane; preserve attachment, branch, progression, Delta, B and operation history. Full signed branch closure, runtime/storage comparison, standalone execution and empirical validation are unestablished. Q07 next: moving referential transformations against standard rigid/affine transformations, uncertainty and conditioning, in abstract coordinates.

## 10. Q07 — moving referentials, precision and shared uncertainty

[Full Q07 investigation](comparative-q07-moving-referentials.md) · [Executable benchmark](../../scripts/q-plane-comparative-q07.mjs). Verified ordinary rigid composition, inverse, separation and inherited-plane invariance on 1,500 abstract fixtures. Across 12,000 local-coordinate fixtures, forming rounded global positions before differencing lost small relationships as external origin magnitude increased; all 2,000 cases at dimensionless origin scale 10^18 collapsed to zero. Preserving exactly representable local differences matched the defined algebraic reference, as does conventional local-first coordinate arithmetic. A 160,000-pair Gaussian exercise showed that accounting for known common additive reference error preserves approximately 95% coverage with substantially narrower relative-error intervals than incorrectly assuming independent marginals. A separate 400,000-draw Gaussian rotation exercise checked exact nonlinear moment predictions against sample moments and illustrated limitations of first-order uncertainty propagation. All 603,500 repeated numerical checks passed. No unique Q algorithm or prime-specific advantage; actual performance benchmarking, standalone execution and physical validation remain outstanding. Retain original coordinates, reference lineage, shared covariance and orientation uncertainty rather than overwriting observed relationships. Q08 next: prime probability and exclusion versus matched conventional and irregular nonprime controls.

## 11. Q08 — prime probability, matched spacing and exclusion

[Full Q08 investigation](comparative-q08-prime-probability-exclusion.md) · [Executable benchmark](../../scripts/q-plane-comparative-q08.mjs). On a fixed 256-point abstract scalar support with exact 4096-count masses, compared eight-cell prime, equal solid angle, equal polar angle, 32 shuffled prime-gap, task-designed and robust-designed partitions. All share a theoretical 147-bit boundary/count payload before metadata. Five test regimes, 1,000 common held-out fixtures each. Sharp lower/upper probability bounds covered every event; 540 small allocation fixtures independently verified sharpness. Uniform mass and cut queries give expected width sum w_i(w_i-1)/(L(L-1)); balanced widths minimize it, and permutations of widths are exactly equivalent. Scaled composite labels reproduce the prime grid exactly. Task-designed partitions substantially improve matched objectives but low-to-high distribution shift increased tail ambiguity to 91.740%, versus prime 24.395%, uniform 33.371%, and broadly trained robust 19.838%. Twenty of 32 shuffled orders beat prime on the low regime, but only one beat prime on the high regime. Primality itself offers no demonstrated exclusive advantage. The 745,918 repeated assertions passed. The proposed objective-based partition design is conventional dynamic programming, not a new physical or quantum probability law. No actual runtime/storage benchmark, independent standalone execution, or physical validation. Q09 next: distributed referentials, higher-order dependence and calibration against standard multivariate methods.

## 12. Q09 — distributed referentials and higher-order dependence

[Full Q09 investigation](comparative-q09-distributed-referentials.md) · [Executable benchmark](../../scripts/q-plane-comparative-q09.mjs). Exact four-binary-variable parity family has uniform independent proper-subset marginals for every collective parameter lambda in [-1,1]; the full parity event probability spans [0,1]. At |lambda|=.8, 0.531004 bits of conditional predictive information are invisible to all proper-subset marginals. A Walsh moment record and nested maximum-entropy fits reproduce established statistical dependence mathematics. Across 1,000 synthetic replicated tasks and 512,000 independent held-out observations, six models were compared at training sizes 96 and 768. At 96 samples in the four-way family, prescribed one-moment parity model held-out log loss was 0.47997 bits, pairwise 1.02845, third-order 1.08151, full joint 0.51297. In the mixed family the full joint was better (0.81980 vs parity-only 0.96002). Sparse models benefit from correct structural assumptions, not a unique Q algorithm. The same one-moment result is conventional maximum entropy. All 35,194 repeated checks passed; maximum IPF sweeps 309. Preserve supported higher-order constraints, not just covariance. Complete arbitrary binary moment records scale exponentially, and unknown-subset selection, continuous random fields, actual computation/storage, standalone execution and physical validation remain outstanding. Q10 next: mutual influence and coherence, temporal predictive relationships and observational nonidentifiability, using generic abstract observations only.

## 13. Q10 — temporal influence and predictive coherence

[Full Q10 investigation](comparative-q10-temporal-influence-and-coherence.md) · [Executable benchmark](../../scripts/q-plane-comparative-q10.mjs). Six conventional one-step predictive models on seven abstract time-series families, 560 independent training/test tasks and 286,720 held-out time points. A declared directional score is half the log2 restricted/expanded MSE ratio, equal to conditional mutual information only for the appropriate population Gaussian models. Delayed X-to-Y linear gain 0.39061 bits; reciprocal gains 0.24136 and 0.12598; apparent shared-driver gain 0.25673 disappeared after observing the driver (-0.00637); shared contemporaneous noise had peak correlation 0.78910 with no added linear predictive gain. Nonlinear squared-history model gained 0.56349 bits while the linear model failed; sign-reversed held-out relationships gave negative gain (-0.75235) despite strong absolute lag correlation. A direct lagged Gaussian dependency and latent common-driver construction have exactly the same observable joint time-series law, proving attribution ambiguity; 50,000 simulated pairs per model illustrate that equivalence. All 18,481 repeated numerical checks passed. No exclusive Q/prime advantage or physical/causal inference. Preserve conditioning set, direction, lag, observation epoch, uncertainty and validation score separately from intrinsic Delta coherence. Standalone execution, actual runtime/storage, independent replication and physical validation remain outstanding. Q11 next: compound relational networks, factor graphs, typed constraints, exact feasibility and conflict witnesses, using abstract generic mathematics.

## 14. Q11 — compound relational networks and conflict provenance

[Full Q11 investigation](comparative-q11-compound-relational-networks.md) · [Executable benchmark](../../scripts/q-plane-comparative-q11.mjs). Compared 540 abstract affine binary networks (270 consistent, 270 deliberately contradictory) with conventional exact tabular factor elimination and exhaustive enumeration. All exact counts agreed. Unary local checks missed all planted contradictions; certificate-preserving ordinary GF(2) elimination identified a valid original-row witness for each. Of 540 parity queries, 407 were forced and 133 ambiguous under the declared hard constraints, with exact agreement across solvers; half the queries were deliberately constructed as derived relations. For 14-variable dense cases the mean elimination row-XOR count was 46.25 and generic tabular union assignments visited 2817.93, different operation units, not a measured speedup. Weighted factor inference agreed with exhaustive weighted inference in 100 extra cases; 83 weighted event probabilities differed from uniform-feasible rank results. Typed constraints and provenance are useful, but standard specialized XOR solvers provide the same capabilities, and general weighted/nonlinear constraints need different inference. The 4,252 repeated exact assertions passed. No general-purpose Q network solver, empirical/physical validation, standalone execution or actual RAM/runtime benchmark established. Q12 next: integrated Delta and signal representation with matched representation budgets, Fourier/wavelet comparators and held-out unseen shapes.

## 15. Q12 — integrated Delta and fixed-payload signal coding

[Full Q12 investigation](comparative-q12-integrated-delta-signals.md) · [Executable benchmark](../../scripts/q-plane-comparative-q12.mjs). Six codecs compared on 840 synthetic signals from seven families, each clean and noisy (1,680 conditions), with 64-, 128-, and 256-bit actual encoded payloads. 30,240 byte packets encoded and decoded; all 311,211 repeated numerical assertions passed; no emitted transform-word clipping in 262,080 words. Equal payload includes quantized parameters and sparse coefficient indices, but excludes shared method identifier, schema, geometry/provenance, and container overhead; computational budget not matched. At 128 bits without noise, Q-residual pooled NRMSE 32.029%, polynomial-residual 31.371%, sparse DCT 26.831%, sparse Fourier 25.322%, Haar 35.987%; with additive noise SD .08, corresponding 32.660%, 32.042%, 27.549%, 26.184%, 36.508%. The Q model is outstanding on the matching eccentric-arc family (0.003769% clean NRMSE using 32-bit baseline-only payload, 1.6804% under noise), but not a general codec. At 128 bits clean, Q-residual reconstruction of arc-plus-residual signals gave 2.056% NRMSE versus polynomial-residual 2.485% and sparse Fourier 4.117%; ordinary polynomial, periodic and dyadic signals favor their own models/bases. Under noise, encoding extra residual coefficients may preserve noise, so more bits need not improve clean reconstruction. No new general-purpose compression advantage, actual runtime/RAM benchmark, independent standalone execution, or physical validation. All twelve tracks now have initial comparative results.

## 16. First-pass synthesis and next phase

| Track | Established comparison | Retain / investigate |
|---|---|---|
| Q01 | Prime role codes preserve identity but cost more bits; ordinary products lose order | Separate exact identity, arithmetic multiset and ordered history |
| Q02 | Restricted arc interpolation useful; hybrid spline broadly equivalent; hidden shape modes unresolved | Preserve admissible shape families, independent bounds and uncertainty |
| Q03 | Exact coordinate charts reversible; coarsened probability representations generally irreversible | Preserve original ranges and allocation constraints |
| Q04 | Prime holonomy equivalent to spherical geometry; distinguishability-designed nonprime grids improve separation | Retain azimuth, candidate sets and path orientation |
| Q05 | Uncertainty-aware detection useful; conventional matched methods comparable | Separate first alarm, model change and causal attribution |
| Q06 | Full directional composition equivalent to standard rotations | Preserve orientation and attachment admissibility |
| Q07 | Local coordinates and joint covariance preserve small relationships | Retain source precision and shared-error provenance |
| Q08 | Exact exclusion bounds; no universal prime advantage | Compare query-objective-designed progressions without removing owner-defined prime options |
| Q09 | Higher-order dependence invisible to lower-order marginals | Retain supported collective constraints; use standard probability inference |
| Q10 | Directional conditional prediction useful but does not identify cause | Preserve history, conditioning variables and validation scope |
| Q11 | Exact specialized constraint solving and conflict witnesses equivalent to conventional algebra | Typed solver dispatch, proof/provenance records, weighted-model separation |
| Q12 | Compact matching-family model; general transform coding superior in chosen mixture | Treat Delta as a specialized representation, validate method selection |

The first comparative pass is complete, not a release or proof of a new mathematical system. No unique general Q or prime advantage established. Recommended second phase: derive an explicit typed Q record and partial composition semantics (incompatible operations must fail or remain set-valued), then benchmark integrated workflows with original observations, equivalent conventional representations, intentionally lossy ablations and equal information budgets. Candidate tasks: reconstruct abstract local paths with uncertain references, detect globally inconsistent observations with checkable certificates, and perform repeated range/frame re-expression without discarding source information. Measure end-to-end correctness, uncertainty width/coverage, actual stored bytes including provenance, runtime, memory and model-selection costs. Prefer independent data and proofs where possible; no physical application inferred from these generic synthetic comparisons. This is a proposed research direction, not an already implemented integrated engine.

## 17. Integrated research phase — I01

[Integrated I01 specification and investigation](integrated-i01-typed-relational-composition.md) · [Executable benchmark](../../scripts/q-plane-integrated-i01.mjs). Phase II proposes a typed Q record (source, terminal, frame, progression, geometry, uncertainty, constraints, history) and partial composition semantics. In 1,920 finite abstract networks and 30,720 endpoint queries, context-preserving Boolean composition agreed exactly with conventional exhaustive natural joins. Premature existential projection admitted 7,305 impossible endpoint pairs in 1,261 networks; all had checkable exclusion certificates. All 482 truly empty networks were accepted by the lossy baseline, including 480 deliberately conflicting fixtures. Context-independent controls were exact after projection. All 30,204 repeated assertions passed. The full input relation used an actual 8-byte packet versus a theoretical 2-byte projected mask, retaining additional information, so no equal-storage superiority is claimed. Shared-context composition is conventional relational algebra; the original Q geometric admissibility rules are separate and remain unchanged. No complete Q engine, physical interpretation, actual memory/runtime benchmark, or standalone execution verified. Integrated program: I01 first pass executed; I02 next (source-preserving frame and range transformations with joint uncertainty); I03 compound uncertain constraints; I04 hybrid Delta reconstruction; I05 temporal adequacy and succession; I06 integrated workflow comparison. See I01 for the complete staged register and assumptions.

## 18. Integrated research phase — I02

[Integrated I02 investigation](integrated-i02-source-preserving-transformations.md) · [Executable benchmark](../../scripts/q-plane-integrated-i02.mjs). Composed context-dependent cyclic coordinate maps on a 32-tick abstract support, retaining joint source masses across four contexts and eight ranges. All 9,000 event queries across 1,000 fixtures agreed with conventional exhaustive support inference; relaxed context bounds also covered truth but widened substantially when shared context mattered. Correlated-regime mean exact ambiguity 25.245%, versus 71.403% when source-context association was discarded and 71.063% with independently selected second-leg context. All 8,000 inverse original-range queries were point-determined when shared context was preserved. Under a declared uniform-within-cell model, sequential rebinning caused mean round-trip TV 14.443% after 20 cycles in the correlated regime, versus zero to numerical tolerance for an anchored view. Sequential point estimates fell outside original admissible intervals in 195 of 8,000 target-bin queries, despite conserved total mass; direct estimates never did. Context-independent controls isolate rebinning loss from shared-context loss. Actual count payloads 64 bytes joint versus 16 bytes marginal, excluding metadata; additional information accounts for the advantage, not exclusive Q arithmetic. All 114,650 repeated checks passed; a report-generation scope error was corrected and the exercise rerun. The circular support, prime boundaries, transformations and generators are provisional abstract conventions. No complete integrated engine, physical validation, actual runtime/RAM measurements or independent standalone execution. I02 first pass executed; I03 next: compound uncertain constraints, joint feasibility and conflict certificates; I04 hybrid Delta, I05 succession, I06 integrated comparisons remain staged.

## 19. Integrated research phase — I03

[Integrated I03 investigation](integrated-i03-compound-uncertainty-networks.md) · [Executable benchmark](../../scripts/q-plane-integrated-i03.mjs). Exact integer count constraints on a shared eight-observation population of three binary variables; 6,435 possible histograms. Across 600 synthetic networks, pruned search and exhaustive enumeration agreed on feasibility/count and all 7,200 feasible event-query extrema. Joint mean query width for exact pair-statistics fixtures was 0.9375%, versus 15.5573% from intersected pair-of-constraint bounds; 2,330/2,400 queries were point-determined. This is a small integer-population result, not general identifiability from pairwise marginals. All 120 planted collective triangle contradictions passed every pair-of-constraint feasibility test, while exact inference detected all 240 planted contradictions (including 120 direct contradictions). All 240 inclusion-minimal conflict subsets and their one-constraint-deletion feasibility witnesses were verified against exhaustive enumeration. The triangle inequality on binary disagreements also supplies an analytic contradiction valid for real probability masses. All 24,001 repeated checks passed. Conventional integer constraint search and exact finite-support inference provide equivalent mathematics. No arbitrary continuous probability solver, unique Q advantage, actual runtime/RAM measurement, independent standalone execution or physical validation. I03 first pass executed; I04 next: hybrid Delta reconstruction with independently justified geometric bounds, observations and model-family uncertainty; I05 succession and I06 integrated benchmark remain staged.

## 20. Integrated research phase — I04

[Integrated I04 investigation](integrated-i04-hybrid-delta-reconstruction.md) · [Executable benchmark](../../scripts/q-plane-integrated-i04.mjs). Tested 640 abstract graph curves r(q)=(q,y,z) in four families with deterministic bounded observation errors and analytically supplied progression-derivative bounds M,My. Intersected standard interpolation and endpoint Taylor envelopes; bounded the continuous maximum using grid cell upper bounds plus M/(8N²), then bounded in-plane peak heading B through lateral secants across all candidate peak cells. These are outer bounds, not globally sharp curve feasibility; progression second derivatives are not spatial curvature without a justified conversion. Across nested 0,3,7 interior observations, mean peak interval width relative to sampled maximum decreased 535.622%,34.671%,9.080%; candidate progression fraction 80.471%,44.391%,23.325%; mean B width 59.135°,31.282°,25.585°. Pooled Q residual NRMSE 16.313%,9.472%,2.204%; conventional Hermite residual 22.300%,9.838%,2.294%; pointwise clipping Q with extra bound information 15.954%,9.452%,2.171%. All 1,985,280 repeated checks passed, predominantly 1,968,000 fine-sampled coverage checks. Continuous envelope validity follows from analytic assumptions, not sampled extrema; the supplied derivative bounds are generator-derived side information, not learned from incomplete data. Pointwise clipping does not certify a globally admissible smooth curve. No exclusive Q advantage, full spatial/Strange Entry inversion, actual runtime/RAM measurements, independent standalone execution or physical validation. I04 first pass executed; I05 next: temporal referential succession, model adequacy, accumulating observations and regime changes; I06 integrated comparative benchmark remains staged.

## 21. Integrated research phase — I05

[Integrated I05 investigation](integrated-i05-temporal-referential-succession.md) · [Executable benchmark](../../scripts/q-plane-integrated-i05.mjs). Compared five filtered finite-state methods on 960 synthetic sequences and 115,200 time points in eight regimes, retaining a shared context and known frame offsets. Conventional min-sum dynamic programming with a state-change cost of 3 and observation-bound violation cost of 1 exactly matched full transition enumeration; one best retrospective history was retained and verified, not all tied histories. Robust DP mean filtered absolute state error was 0.03859 in isolated-outlier sequences versus greedy resets 0.35469, and 0.14236 in step-plus-outlier sequences versus greedy 0.35919 and rolling 0.34165. Hard DP performed better for clean steps (0.04975 versus robust 0.11737), but had 785 invalid points in the step-plus-outlier regime. Robust retrospective histories averaged zero changes and three violated bounds in outlier-only sequences, and one change and three violations in step-plus-outlier sequences. These are model-dependent labels, not factual causal events. Known frame changes produced no succession; unreported frame shifts were observationally indistinguishable from state shifts and caused large state error. All 1,035,175 repeated numerical checks passed, including 120 short exhaustive path optima. Minimum-cost endpoint hulls are not calibrated uncertainty intervals. Costs, discrete states, generators and noise bounds were provisional. No exclusive Q advantage, actual runtime/RAM benchmark, independent standalone execution or physical validation. I05 first pass executed; I06 next: integrated comparative benchmark with matched information, provenance, actual stored bytes and computation costs.

## 22. Integrated research phase — I06

[Integrated I06 workflow comparison](integrated-i06-workflow-comparison.md) · [Executable prototype and benchmark](../../scripts/q-plane-integrated-i06.mjs). Across 700 synthetic sequences, 33,600 epochs and 100,800 observation intervals, a typed source-preserving curve-catalog workflow with shared context and penalized succession agreed with conventional dense min-sum optimization at every state cost. Compared with a deliberately relaxed representation (wider intervals and independently chosen per-epoch context), normalized reconstruction RMSE improved in five of seven regimes: stable 2.58% vs 4.42%; known frame 2.10% vs 4.96%; shape change 7.36% vs 12.57%; outliers 1.87% vs 4.55%; change plus outliers 8.65% vs 15.48%. Hidden frame and off-family truth were counterexamples; exact-model errors 36.60% and 22.11%, respectively, worse than relaxation. Off-family sampled peak hull coverage was just 2.19%; optimal-model hulls are not calibrated or guaranteed uncertainty intervals. Actual ASCII JSON records retained identical fields and IDs: compact positional arrays 2,141,555 bytes total versus named-object JSON 8,290,355 bytes (74.17% reduction); external schema/catalog, derived history and memory overhead excluded. Five in-session timed batches of 140 decoded records gave median 497 ms optimized, 781 ms dense, 596 ms reduced; checksums of exact optima matched. Timing excludes trace construction, serialization and I/O; no process RAM measured. All 136,507 repeated checks passed. Both serialization and optimized recurrence are conventional methods, not exclusive Q advantages. This is a restricted sampled scalar prototype, not the complete geometry/probability engine; no prime comparison, physical validation or independent standalone execution.

## 23. Phase II synthesis and proposed engineering register

All six integrated first-pass investigations are now executed. Phase I (Q01–Q12) and Phase II (I01–I06) supply reproducible research exercises, not a complete released library or new mathematical field. The common architectural result is to preserve typed source identity, scoped joint context, original evidence, explicit uncertainty and predecessor history, while separating mathematical admissibility from preferred fits. Independent conventional implementations with identical information remain the primary controls.

| Track | Engineering objective | Status |
|---|---|---|
| E01 | Reusable typed library, validation and explicit unsupported/undefined outcomes | [Core v0.1 implemented](engineering-e01-core-library.md) |
| E02 | Exact arithmetic and source-preserving transformations, progression bridges | [Implemented restricted bridges](engineering-e02-transformations.md) |
| E03 | Joint feasible-set backends and independently checkable certificates | [Finite count backend implemented](engineering-e03-constraints.md) |
| E04 | Continuous geometry envelopes and preferred-model separation | [Exact graph envelopes implemented](engineering-e04-geometry.md) |
| E05 | Succession alternatives, observation models and calibration | [Finite history engine implemented; calibration pending](engineering-e05-succession.md) |
| E06 | Independent engineering and suitable real-data comparison, full serialized metadata, runtime and peak RAM | [Integration and Node CI verified; broader benchmarks pending](engineering-e06-integration.md) |

Prefer a small modular library with automated tests, explicit assumptions, stable public contracts, and negative tests before building a general engine. Preserve the original four branches, prime progression conventions, nonzero Delta requirement for restricted self-reference, originating plane, Strange Entry and B; do not silently replace these concepts with statistical labels. Prioritize generic abstract examples and established mathematical controls. No physical law or universal performance advantage inferred. The Phase III sequence is a proposed engineering direction, not completed development.

## 24. Engineering E01 — core library v0.1

[Public API and verification](engineering-e01-core-library.md) · [Core ES module](../../tools/q-plane/core.mjs) · [Tests](../../tests/q-plane-core.test.mjs). Implemented immutable typed finite relations, canonical tuples, explicit statuses, shared-context composition, neutral identity, converse, queries and separate restricted geometric-link gate. 7,264 in-session assertions passed across 600 randomized networks and negative tests. Conventional exact relational algebra; no full geometry, authenticated provenance, probability engine, independent Node/CI execution, physical validation or exclusive mathematical advantage. E02 next: exact progression bridges and source-preserving transformations.

## 25. Engineering E02 — exact transformations

[API and tests](engineering-e02-transformations.md) · [Module](../../tools/q-plane/transforms.mjs) · [Regression tests](../../tests/q-plane-transforms.test.mjs). Implemented exact BigInt rational progression interpolation and conversion, explicitly scoped proper signed-permutation 3D frame bridges and immutable source/plane replay with shared context. 7021 in-session assertions passed across 1000 fixtures. Original E01 module unchanged. No general rotations, physical model, probability inference, authenticated lineage, standalone Node/CI or runtime/RAM validation. E03 next.

## 26. Engineering E03 — compound count constraints

[API and verification](engineering-e03-constraints.md) · [Module](../../tools/q-plane/constraints.mjs) · [Regression tests](../../tests/q-plane-constraints.test.mjs). Implemented immutable scoped finite count networks, exact pruned feasibility/count and event bounds, rational proportions, attaining witnesses, inclusion-minimal conflict cores and independent unpruned replay with bounded search. 4574 in-session assertions passed across 360 fixtures, 960 query extrema and 120 planted random contradictions. Budget exhaustion explicit, not contradiction. Conventional finite integer constraint mathematics; no continuous solver, full module integration, physical validation, standalone Node/CI or actual RAM/runtime measurement. E04 next.

## 27. Engineering E04 — exact graph geometry

[API and verification](engineering-e04-geometry.md) · [Module](../../tools/q-plane/geometry.mjs) · [Regression tests](../../tests/q-plane-geometry.test.mjs). Implemented exact rational signed normal/lateral interpolation envelopes, continuous maximum bounds with grid correction, linked candidate peak cells and exact tangent-ratio intervals for B=atan(y'/L), immutable source evidence and separate approximate eccentric model evaluator. 11696 in-session assertions passed across 160 polynomial fixtures including 10560 exact coverage checks. Necessary outer bounds under supplied progression derivative constraints; not globally sufficient smooth feasibility or general spatial inversion. No physical validation, independent Node/CI, full module integration or runtime/RAM measurement. E05 next.

## 28. Engineering E05 — temporal succession

[API and verification](engineering-e05-succession.md) · [Module](../../tools/q-plane/succession.mjs) · [Tests](../../tests/q-plane-succession.test.mjs). Implemented immutable scoped temporal records, separate state/frame changes and observation violation costs, fixed context, hard/robust inference, all tied optimal predecessors, arbitrary-precision path counts, retrospective alternative nodes, rank-based optimal path extraction and direct audit. 2416 in-session assertions across 240 randomized short sequences and 846 exhaustively enumerated optimal paths. Cost assumptions provisional, no causal attribution, calibrated probability, full integration, independent Node/CI or physical validation. E06 next.

## 29. Engineering E06 — unified entry and explicit adapters

[API and verification](engineering-e06-integration.md) · [Public entry](../../tools/q-plane/index.mjs) · [Integration module](../../tools/q-plane/integration.mjs) · [Regression runner](../../scripts/q-plane-verify.mjs). Exact committed E01–E05 module/test bodies re-executed (32,971 assertions); 24 new integration assertions passed on abstract frame-to-graph-to-integer-peak-to-succession and relation-to-count support adapters. No automatic physical calibration or probability over optimal histories. Local GitHub DNS blocked. Added Node runner and scoped CI workflow; independent execution, actual Node memory/time results, suitable real-data comparisons and broad integration pending. E06 partial. See doc for follow-on work.

### E06 independent verification receipt

[Run 47914139395](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/47914139395) completed successfully for code commit dde806086346a39c671922d1034953a6fb73de05: Node v22.23.5, Linux x64, 32,995 assertions across six standalone ES-module subprocesses, summed elapsed 2,358 ms, maximum per-process RSS 103,756 KiB. See [E06 measured results](engineering-e06-integration.md#independent-node-verification--december-7-2026). This verifies the restricted library and its integration suite, not general geometric closure or novel mathematics. E06 broader real-data, full-record serialization and matched end-to-end performance comparisons remain open. Next engineering work: shared exact arithmetic and validation, cross-module provenance integrity and expanded adapters; then suitable representative benchmarks and release gates.

## 30. Engineering E07 — shared mathematical kernel

[Implementation and contract](engineering-e07-kernel.md) · [Internal kernel](../../tools/q-plane/kernel.mjs) · [Regression suite](../../tests/q-plane-kernel.test.mjs). Consolidated rational arithmetic and validation across all six mathematical modules, preserving public contracts and existing limits. 13233 new assertions passed in-session; seven-suite independent Node verification pending. No new mathematical law or verified speed advantage. Next E08 strengthen provenance, identity and adapter contracts; E09 expanded inference backends; E10 calibration; E11 representative matched benchmarks; E12 packaging and acceptance tests.

### E07 independent verification receipt

[Run 47915247847](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/47915247847) passed for 5dc0715f70796fb0b856255ca50ff3dcb6c5a421: 46,228 assertions across seven Node v22.23.5 Linux x64 subprocesses. Summed elapsed 2,743 ms; maximum per-process RSS 106,836 KiB. Original six suites still pass, with 2,640 ms total versus 2,358 ms in the prior hosted run. No controlled performance advantage established. [Full receipt](engineering-e07-kernel.md#independent-node-verification--december-7-2026). E07 kernel consolidation verified; E08 provenance and adapter integrity next. Remaining representative data, complete serialization/resource benchmarking and calibration gates are open.

## 31. Splined n-dimensional extension and gravitational research

[Research specification and staged register](splined-n-dimensional-research.md) · [Exact benchmark](../../scripts/q-plane-spline-s01-s03.mjs). S01–S03 first passes: normal-space vectors with metric contracts, C1 piecewise rational cubics, stationary normal magnitude distinct from zero normal velocity; S06 declared-spline bound pilot. 4102 exact in-session checks across 200 fixtures, ambient n=3,4,6,12,32. G01–G03 preliminary literature and scope: mixed baryonic/nonbaryonic components, residual inference and collisionless phase-space streams. Exact oscillator control distinguishes spatial crossing from full-state coincidence. No gravitational simulation, dark matter alternative established, prime-knot comparison or standalone test verified. S04 next; E08 provenance remains open.

## 32. Inverse-dimensional referentials — N01

[Proposed definitions and research sequence](inverse-dimensional-referentials.md) · [Exact benchmark](../../scripts/q-plane-inverse-n01.mjs). Distinguish ordinary dimensionality, virtual dimension and negative dilation weight. Antipodal spherical inversion J_a(x)=-a²x/||x||² yields inverse n-volume scaling under source dilation, preserving ordinary ambient dimension away from origin. 4920 exact in-session checks across 420 fixtures, n=1,2,3,4,8,16,32. Separate chart type and metric required; origin singular, no physical negative space or gravitational consequence established. N02 virtual algebra, N03 rational inverse splines and singularities, N04 metric transport, N05 measure transport, N06 comparison staged. S04 and E08 remain open.

## 33. N01b — paired inverse center and recurring checkpoint

[Assertion/assumption ledger and regimen](inverse-center-checkpoint.md) · [Exact tests](../../tests/q-plane-inverse-center.test.mjs). Two-pole compactification, inverse exponential progression, metric distinctions, cross-ratio invariant, origin-plane Delta and off-center plane transport, counterexample to peak invariance. 2822 exact checks across 280 fixtures. Spline, N01 and N01b suites added to CI; weekly schedule and manual/push verification. Independent Node result pending. No absolute physical center or new gravitational law established. N02/N03/N04/N05, S04 and E08 open.

## 34. N02 — signed dimensional algebra

[Assertion ledger A10–A12 and proofs](inverse-n02-signed-dimensional-algebra.md) · [Exact regression](../../tests/q-plane-inverse-n02.test.mjs). Distinct two-sector signature, signed quotient, integer Laurent scaling grades and actual linear constraint rank. 13004 exact in-session assertions across 1700 fixtures; positive/negative index cancellation does not remove degrees of freedom; exponent reflection is not parity reversal; consistent nullity differs from signed index. Existing recurring runner includes N02; independent run pending. N03 next, no physical validation or exclusive new algebra. S04 and E08 remain open.

### Independent verification receipts — inverse-center and signed algebra

[Run 48223331290](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48223331290) passed at fd04270e261c813bd803d0a39acddbfc133ec953: 58,072 assertions, 10 suites, 6579 ms summed subprocess elapsed, 102336 KiB peak individual RSS.

N02 independent run [48223821569](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48223821569) in progress at this checkpoint; 71,076 expected assertions, not yet a verified independent result.

## 35. N03 — inverse rational spline poles and clearance

[Assertions A13–A15 and API](inverse-n03-spline-poles.md) · [Experimental module](../../tools/q-plane/inverse-spline.mjs) · [Exact tests](../../tests/q-plane-inverse-n03.test.mjs). Exact polynomial gcd/square-free Sturm distinct root counts on closed progression interval; compact pole continuation, rational inverse evaluation and exact Bernstein subdivision clearance bounds. 7398 in-session assertions, 180 planted fixtures plus analytic counterexamples. Coarse unresolved clearance is not pole intersection. Added recurring suite; independent Node pending. No uncertain control solver, general spatial/physical model or root isolation. N04 next; S04 and E08 remain open.

### N02 independent verification receipt

[Run 48223821569](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48223821569) passed for bdaa771bf39d853cfb2b7ee4ed4fcd5e4cc14987: 71,076 assertions, 11 suites, 5076 ms summed elapsed, 104520 KiB maximum individual peak RSS. N03 independent verification [48224354512](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48224354512) initiated; 78474 expected assertions, not yet a confirmed result.

## 36. N04 — dual-center metrics and transported arithmetic

[Assertions A16–A18](inverse-n04-dual-metrics.md) · [Experimental module](../../tools/q-plane/dual-metrics.mjs) · [Exact regression](../../tests/q-plane-inverse-n04.test.mjs). Three distinct metrics; pullback distance and speed invariance; inverse-chart conjugated vector arithmetic including infinity identity; second-order derivative transport and Euclidean curvature/remote-heading counterexamples. 5282 exact in-session assertions across 350 fixtures, seven dimensions. Conventional algebra and conformal calculus, no new physical law. Recurring regression extended; Node pending. N05 measure transport next, N06/N07, S04/E08 open.

### N03 independent verification receipt

[Run 48224354512](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48224354512) passed for e84a992bcef17cbc951132a196fc080f9e6870c5: 78,474 assertions, 12 suites, 5548 ms summed elapsed, 104376 KiB maximum individual peak RSS. N04 independent verification [48224816706](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48224816706) initiated; 83756 expected assertions, not yet a confirmed result.

## 37. N05 — reciprocal probability and measure

[Assertions A19–A21](inverse-n05-probability-measure.md) · [Experimental module](../../tools/q-plane/inverse-measure.mjs) · [Exact regression](../../tests/q-plane-inverse-n05.test.mjs). Source-preserving reciprocal open shells and boundary atoms (including poles), sharp CDF bounds with attaining witnesses, strict/inclusive tail identity, local density Jacobian, round measure control. 19748 exact in-session assertions across 750 fixtures. Information preserved only under full bijection; coarse ranges remain uncertain. Recurring regression extended; Node pending. N06 integration, N07 pole direction, S04/E08 open. No new physical law or prime advantage.

### N04 independent verification receipt

[Run 48224816706](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48224816706) passed for 575136a1068c07eb1dfcaef31e87384543c204de: 83,756 assertions, 13 suites, 6679 ms summed elapsed, 103140 KiB maximum individual peak RSS. N05 independent verification [48225366466](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48225366466) initiated; 103504 expected assertions, not yet a confirmed result.


### N05 independent verification receipt

[Run 48225366466](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48225366466), job 148035614493: success, Node v22.23.5, 103,504 assertions across 14 suites. Maximum individual RSS 100092 KiB; summed subprocess time 8500 ms. N05 suite 19,748 assertions, 520 ms, 78788 KiB. No physical validation or controlled performance comparison.

## 38. N06 — inverse phase-space cotangent lift (first pass)

[Assertions A22–A24](inverse-n06-phase-space.md) · [Module](../../tools/q-plane/inverse-phase.mjs) · [Regression](../../tests/q-plane-inverse-n06.test.mjs). Tangent/covector reciprocity, canonical pairing, symplectic form and exact phase-volume invariance, full position-dependent momentum variation, metric-preserving norms. 3897 exact in-session assertions, 350 fixtures, 40 full Jacobian determinant controls. Existing recurring runner expanded; standalone CI pending. N06 partial; spline/measure integration, N07, S04 and E08 open. No physical validation or new fundamental law.


### N06 independent verification receipt

[Run 48226173240](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48226173240), job 148038302528, code commit baa99bc554a755854a3b2fee838a01e8b6fae673: success. Node v22.23.5, 107,401 assertions across 15 suites, 9641 ms summed elapsed, maximum individual RSS 105332 KiB. N06: 3897 assertions, 451 ms, 60172 KiB. No physical validation.

## 39. N06b — autonomous Hamiltonian transport

[Assertions A25–A27](inverse-n06b-hamiltonian.md) · [Module](../../tools/q-plane/inverse-hamiltonian.mjs) · [Regression](../../tests/q-plane-inverse-n06b.test.mjs). Exact force/coordinate decomposition, kinetic and potential invariance, canonical rate comparison against N06 and acceleration against N04. 3948 in-session assertions, 280 fixtures and 41 analytic free-trajectory samples. No physical experiment or numerical integrator; recurring runner extended, independent CI pending. N06c spline integration next; N07/S04/E08 open.


### N06b independent verification receipt

[Run 48226927761](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48226927761), job 148040854425, code commit f95caa1a6ebe5faee53e88ea405750140214766d: success. Node v22.23.5, 111,349 assertions across 16 suites; 6449 ms summed elapsed, peak individual RSS 98480 KiB. N06b: 3948 assertions, 462 ms, 71072 KiB. No physical validation.

## 40. N06c — spline force-residual audit

[Assertions A28–A30](inverse-n06c-spline-audit.md) · [Module](../../tools/q-plane/inverse-spline-audit.mjs) · [Regression](../../tests/q-plane-inverse-n06c.test.mjs). Exact time scaling, complete residual polynomial, coefficient work-energy identity, chart-covariant acceleration and canonical rate residuals, local/global pole distinction. 4379 exact in-session assertions across 140 fixtures and 420 sample states; analytic controls disprove endpoint-only and energy-only validation. Recurring runner extended; independent CI pending. No physical validation or general dynamics solver. N06d/N07/S04/E08 open.


### N06c independent verification receipt

[Run 48229509700](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48229509700), job 148049475025, code commit 218ef4e48abc8ea633bd9b894d9a4fcfb3abc6c6: success. Node v22.23.5, 115728 assertions across 17 suites, 6699 ms summed elapsed, 99036 KiB peak individual RSS. N06c: 4379 assertions, 848 ms, 89696 KiB. No physical validation.

## 41. N06d — moving inversion center and scale

[Assertions A31–A33](inverse-n06d-moving-referential.md) · [Module](../../tools/q-plane/inverse-moving.mjs) · [Regression](../../tests/q-plane-inverse-n06d.test.mjs). Exact second-order time-dependent chart jets, canonical drift correction, physical versus coordinate work, fixed-center controls. 2108 exact in-session assertions across 210 fixtures plus analytic counterexamples. Recurring runner extended; independent hosted CI pending. Local fixed-axis nonrelativistic model only. N06e/N07/S04/E08 open.

## 42. N06e — piecewise continuity and impulse audit

[Assertions A34–A36](inverse-n06e-spline-joins.md) · [Module](../../tools/q-plane/inverse-joins.mjs) · [Regression](../../tests/q-plane-inverse-n06e.test.mjs). Physical time-normalized junction jets, implied vs declared impulses, common-chart comparison, exact kinetic jump and connected momentum budget; position gaps and poles explicitly differentiated. 2531 exact in-session assertions across 210 fixtures and analytic controls. Recurring runner extended; hosted CI pending. N06d hosted result not yet available at initial check. No collision identification, continuous force validation, total energy or physical law. N06f/N07/S04/E08 open.


### N06d independent verification receipt

[Run 48231102295](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48231102295), job 148054841290: success, Node v22.23.5, 117836 assertions across 18 suites, 9023 ms summed elapsed, peak individual RSS 99616 KiB. N06d 2108 assertions, 517 ms, 75512 KiB.


### N06e independent verification receipt

[Run 48231483796](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48231483796), job 148056140562, code commit 994aef2dab073c666b505f8d049e76b986367a1f: success, Node v22.23.5, 120367 assertions across 19 suites, 10218 ms summed elapsed, peak individual RSS 101276 KiB. N06e 2531 assertions, 340 ms, 72856 KiB. No physical validation or controlled performance comparison.

## 43. N06f — rotating reciprocal referentials

[Assertions A37–A39](inverse-n06f-rotating-referential.md) · [Module](../../tools/q-plane/inverse-rotating.mjs) · [Regression](../../tests/q-plane-inverse-n06f.test.mjs). Orthogonal body axes, Coriolis/Euler/centrifugal coordinate terms, canonical drift and residual covariance, rotation-before/after-inversion controls. 1408 exact in-session assertions across 140 fixtures and analytic cases; recurring CI extended, independent result pending. Local jet only, no new physical law. N07 next; S04/E08 open.


### N06f independent verification receipt

[Run 48259685132](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48259685132), job 148150112685, code commit c2d616c67e7e359e96416ad5d9af52f06f11a0dd: success, Node v22.23.5, 121775 assertions across 20 suites, 15128 ms summed subprocess elapsed, 110708 KiB maximum individual RSS. N06f 1408 assertions, 1888 ms, 110708 KiB. No controlled performance comparison or physical validation.

## 44. N07 — compact pole directional germs

[Assertions A40–A42](inverse-n07-compact-poles.md) · [Module](../../tools/q-plane/inverse-compact.mjs) · [Regression](../../tests/q-plane-inverse-n07.test.mjs). Exact compact physical-time third jets, source recovery, odd/even radial contact, explicit endpoint and stationary diagnostics, N03 global pole classification. 4374 exact in-session assertions across 168 fixtures and 336 regular samples. No physical validation; independent CI pending. N07b algebraic root isolation/batch event diagnostics, N08, S04/E08 open.


### N07 independent verification receipt

[Run 48400098460](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48400098460), job 148647119734, code commit 8a9572c96a868a10033532bce14f1fe3226df2c2: success. Node v22.23.5, 126149 assertions across 21 suites, 8995 ms summed subprocess elapsed, 108384 KiB maximum individual RSS. N07 4374 assertions, 386 ms, 74704 KiB. No controlled performance comparison or physical validation.

## 45. N07b — automatic pole-event isolation

[Assertions A43–A45](inverse-n07b-pole-events.md) · [Module](../../tools/q-plane/inverse-pole-events.mjs) · [Regression](../../tests/q-plane-inverse-n07b.test.mjs). Exact open-interval Sturm bisection, multiplicity via gcd ladder, ordered physical-time brackets, exact N07 diagnostics, explicit unresolved clusters. 1287 in-session assertions across 126 fixtures and analytic controls; recurring runner extended, independent CI pending. No algebraic directional evaluation or physical validation. N07c/N07d/N08/S04/E08 open.


### N07b independent verification receipt

[Run 48401231254](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48401231254), job 148651194438, commit 1efb801e8f169a2ccf8f5a5ca2f077bd53f98fd1: success. Node v22.23.5, 127436 assertions across 22 suites, 11919 ms summed subprocess elapsed, 116744 KiB maximum individual RSS. N07b 1287 assertions, 149 ms, 65984 KiB. No controlled performance comparison or physical validation.

## 46. N07c — dynamic compact reciprocal referentials

[Assertions A46–A48](inverse-n07c-dynamic-compact.md) · [Module](../../tools/q-plane/inverse-compact-dynamic.mjs) · [Regression](../../tests/q-plane-inverse-n07c.test.mjs). Local second-order dynamic compact jets, source recovery, physical velocity/drift split, exact residual differential through moving poles, explicit higher-order uncertainty. 1653 in-session assertions across 140 fixtures, 35 moving-pole controls; recurring CI extended, independent result pending. No global moving event search or physical validation. N07d/N07e/N08/S04/E08 open.


### N07c hosted verification interruption

[Run 48404223766](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48404223766), job 148661926957, commit cf9fafb664a87999bcf25dda3ed03cd055b84cad: cancelled at checkout; regression skipped. Retry request accepted. Not a pass or a mathematical failure. Independent baseline remains 127436 assertions across 22 suites until a completed successful run is read back.

## 47. N07d — multi-segment singularity orchestration

[Assertions A49–A51](inverse-n07d-chain-events.md) · [Module](../../tools/q-plane/inverse-chain-events.mjs) · [Regression](../../tests/q-plane-inverse-n07d.test.mjs). Exact elapsed time indexing, shared junction deduplication with local provenance, disconnected and one-sided diagnostics, residence and unresolved clusters. 917 in-session exact checks on 84 generated chains and analytic controls. Recurring runner extended; independent CI pending. N07c run cancelled before tests; retry requested. N07e/N07f/N08/S04/E08 open.


### N07c independent verification retry receipt

[Run 48404223766](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48404223766), successful retry job 148696768829, commit cf9fafb664a87999bcf25dda3ed03cd055b84cad: Node v22.23.5, 129089 assertions across 23 suites, 17950 ms summed subprocess elapsed, 120864 KiB maximum individual RSS. N07c 1653 assertions, 1983 ms, 120864 KiB. Earlier cancelled attempt retained.


### N07d independent verification receipt

[Run 48414292805](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48414292805), job 148698000276, commit 58da2b38096cf6c18f95d637222b00577bd3a598: success. Node v22.23.5, 130006 assertions across 24 suites, 14600 ms summed subprocess elapsed, 132012 KiB maximum individual RSS. N07d 917 assertions, 328 ms, 79708 KiB. No controlled performance comparison or physical validation.

## 48. N07e — algebraic directional descriptors and certified bounds

[Assertions A52–A54](inverse-n07e-algebraic-directions.md) · [Module](../../tools/q-plane/inverse-algebraic-directions.mjs) · [Regression](../../tests/q-plane-inverse-n07e.test.mjs). Exact symbolic leading polynomial at isolated real root, rational component/norm/compact bounds, nonzero witnesses, separate refinement statuses. 1602 exact in-session checks on 126 fixtures plus analytic controls. Recurring CI extended, independent pending. No normalized angular or physical claims. N07f/N08/S04/E08 open.


### N07e independent verification receipt

[Run 48427722919](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48427722919), job 148745734098, commit 2f35454457a28ccf9410aef502b485fe5f971b0a: success. Node v22.23.5, 131608 assertions across 25 suites, 18836 ms summed subprocess elapsed, 124512 KiB maximum individual RSS. N07e 1602 assertions, 370 ms, 69832 KiB. No controlled performance comparison or physical validation.

## 49. N07f — compact canonical phase transport

[Assertions A55–A57](inverse-n07f-compact-phase.md) · [Module](../../tools/q-plane/inverse-compact-phase.mjs) · [Regression](../../tests/q-plane-inverse-n07f.test.mjs). Exact compact tangent/cotangent lift, recovery, one-form and symplectic pairing, physical kinetic invariance and pole variation; 2652 exact in-session assertions across 168 fixtures (42 poles). Recurring CI extended; independent pending. Fixed chart, source infinity excluded, no physical validation. N07g/N07h/N08/S04/E08 open.


### N07f independent verification receipt

[Run 48428907465](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48428907465), job 148749868400, commit cad5363e5ba3ad265501673e556dc3ce8c9d04cc: success. Node v22.23.5, 134260 assertions across 26 suites, 17609 ms summed subprocess elapsed, 118284 KiB maximum individual RSS. N07f 2652 assertions, 232 ms, 60720 KiB. No controlled performance comparison or physical validation.

## 50. N07g — certified angular reconstruction

[Assertions A58–A60](inverse-n07g-pole-angles.md) · [Module](../../tools/q-plane/inverse-pole-angles.mjs) · [Regression](../../tests/q-plane-inverse-n07g.test.mjs). Reference-relative radial heading and plane inclination, exact symbolic signed radicals and conservative bounds, algebraic dot cancellation, side/refinement diagnostics. 1017 exact in-session checks on 126 fixtures and controls; recurring CI extended, independent pending. No universal Strange Entry definition or physical validation. N07h/N08/S04/E08 open.


### N07g hosted verification status

[Run 48434311526](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48434311526), commit dfc42577013df4b76db4fe27d6e8f3c3f57c250a: in_progress, conclusion not yet available at N07h checkpoint. No independent assertion total claimed without logs.

## 51. N07h — dynamic compact canonical phase

[Assertions A61–A63](inverse-n07h-dynamic-phase.md) · [Module](../../tools/q-plane/inverse-compact-dynamic-phase.mjs) · [Regression](../../tests/q-plane-inverse-n07h.test.mjs). Exact dynamic compact momentum and rates, inverse source recovery, kinetic and drift, residual power, N07c/f compatibility through poles. 2281 exact in-session checks across 140 fixtures, 35 poles. Recurring CI extended; independent pending. No potential integration or physical validation. N08/N09/S04/E08 open.


### N07g independent verification receipt

[Run 48434311526](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48434311526), job 148768888801, commit dfc42577013df4b76db4fe27d6e8f3c3f57c250a: success, Node v22.23.5, 135277 assertions across 27 suites, 19336 ms summed subprocess elapsed, 122312 KiB maximum individual RSS. N07g 1017 assertions, 460 ms, 79344 KiB.


### N07h independent verification receipt

[Run 48434742845](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48434742845), job 148770415523, commit bc8846bd61c874d82eb42e86105bec107e8cdd3d: success, Node v22.23.5, 137558 assertions across 28 suites, 21926 ms summed subprocess elapsed, 126808 KiB maximum individual RSS. N07h 2281 assertions, 1873 ms, 121556 KiB. No controlled performance comparison or physical validation.

## 52. N08 — joint compact phase covariance

[Assertions A64–A66](inverse-n08-phase-uncertainty.md) · [Module](../../tools/q-plane/inverse-phase-uncertainty.mjs) · [Regression](../../tests/q-plane-inverse-n08.test.mjs). Exact rational PSD/rank validation, correlated first-order covariance pushforward, tangent constraints and symplectic left-inverse recovery including poles. 459 in-session assertions across 56 fixtures and analytic controls. Recurring CI extended, independent pending. Linearized only; no nonlinear mean/covariance or quantum/physical validation. N08b/N08c/N09/S04/E08 open.


### N08 independent verification receipt

[Run 48437960140](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48437960140), job 148781694316, commit 31cc8947759682815339e016edee6b4348fadc52: success. Node v22.23.5, 138017 assertions across 29 suites, 17300 ms summed subprocess elapsed, 123976 KiB maximum individual RSS. N08 459 assertions, 1217 ms, 96296 KiB. No controlled performance comparison or physical validation.

## 53. N08b — certified directional uncertainty

[Assertions A67–A69](inverse-n08b-direction-uncertainty.md) · [Module](../../tools/q-plane/direction-uncertainty.mjs) · [Regression](../../tests/q-plane-inverse-n08b.test.mjs). Exact ellipsoid origin membership and PSD rank, rational projection/norm bounds and conditional nominal coherence cone, explicit conditional Markov bound. 1775 in-session checks across 84 fixtures and controls. Recurring CI extended, independent pending. No empirical Q-coherence or physical validation. N08c/N08d/N09/S04/E08 open.


### N08b independent verification receipt

[Run 48439092976](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48439092976), job 148785664695, commit 1ed7fa60762a22c44a661873477b2a26eb3f7329: success. Node v22.23.5, 139792 assertions across 30 suites, 23332 ms summed subprocess elapsed, 121676 KiB maximum individual RSS. N08b 1775 assertions, 154 ms, 66084 KiB. No controlled performance comparison or physical validation.

## 54. N08c — exact finite nonlinear phase ensemble comparison

[Assertions A70–A72](inverse-n08c-phase-ensemble.md) · [Module](../../tools/q-plane/inverse-phase-ensemble.mjs) · [Regression](../../tests/q-plane-inverse-n08c.test.mjs). Exact weighted atom transport, joint moments, pole probability, nonlinear moment constraints, blockwise linear approximation diagnostics and caller tolerances. 457 in-session checks across 44 generated ensembles plus controls. Recurring CI extended; independent pending. No population inference, automated switch or physical validation. N08d/N08e/N09/S04/E08 open.


### N08c independent verification receipt

[Run 48441952806](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48441952806), job 148795674410, commit bc9ee9cebd2eefc811eee8dbe5a827a252733299: success. Node v22.23.5, 140249 assertions across 31 suites, 17828 ms summed subprocess elapsed, 127724 KiB maximum individual RSS. N08c 457 assertions, 4476 ms, 122912 KiB. No controlled performance comparison or physical validation.

## 55. N08d — joint observer and source phase covariance

[Assertions A73–A75](inverse-n08d-frame-uncertainty.md) · [Module](../../tools/q-plane/inverse-frame-uncertainty.mjs) · [Regression](../../tests/q-plane-inverse-n08d.test.mjs). Correlated observer/source perturbations, local orientation modes, exact PSD/rank and compact tangent constraints, explicit input order and Jacobians. 282 in-session checks across 34 fixtures and controls. Recurring CI extended, independent pending. No full joint recovery, finite-frame inference or empirical validation. N08e/N08f/N09/S04/E08 open.


### N08d independent verification receipt

[Run 48444006451](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48444006451), job 148802757961, commit 83e949c5f10883d6c5787696b2ad688db97510c1: success. Node v22.23.5, 140531 assertions across 32 suites, 22519 ms summed subprocess elapsed, 128696 KiB maximum individual RSS. N08d 282 assertions, 825 ms, 105184 KiB. No controlled performance comparison or physical validation.

## 56. N08e — signed normal Delta and directional adherence horizon

[Assertions A76–A78](inverse-n08e-delta-adherence.md) · [Module](../../tools/q-plane/delta-adherence.mjs) · [Regression](../../tests/q-plane-inverse-n08e.test.mjs). Exact continuous Bernstein enclosures under declared deterministic pointwise errors; signed maximum and absolute maximum squared; candidate peak cells and bounded first nonadherence, explicit unresolved/right-censored cases. 8030 in-session checks across 48 fixtures and controls. Recurring CI extended, independent pending. No universal Q Delta replacement or physical threshold law. N08f/N09/S04/E08 open.


### N08e hosted status

[Run 48452957836](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48452957836), commit 0809ab291c0da9ab169cdace04510dea45270981: in_progress, conclusion unavailable. No independent assertion total claimed without logs.

## 57. N08f — evidence-aware uncertainty evaluation

[Assertions A79–A81](inverse-n08f-uncertainty-evaluation.md) · [Module](../../tools/q-plane/uncertainty-evaluation.mjs) · [Regression](../../tests/q-plane-inverse-n08f.test.mjs). Tagged evidence, explicit accuracy policy, exact/validated linear selection on supplied ensemble, conditional ellipsoid precision refinement, hard-bounded Delta routing, unsupported conversions rejected. 39 exact in-session integration checks; recurring CI extended, independent pending. No performance or physical prediction claim. N08g/N09/S04/E08 open.


### N08e independent verification receipt

[Run 48452957836](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48452957836), job 148833574526, commit 0809ab291c0da9ab169cdace04510dea45270981: success, Node v22.23.5, 148561 assertions across 33 suites, 31679 ms summed subprocess elapsed, 132228 KiB maximum individual RSS. N08e 8030 assertions, 323 ms, 83228 KiB.


### N08f independent verification receipt

[Run 48453355576](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48453355576), job 148834904599, commit 93470228dce087f16daeab5600614fb76bd13e7f: success, Node v22.23.5, 148600 assertions across 34 suites, 23576 ms summed subprocess elapsed, 125136 KiB maximum individual RSS. N08f 39 assertions, 47 ms, 57584 KiB. No controlled performance comparison or physical validation.

## 58. N08g — budgeted adaptive Delta refinement

[Assertions A82–A84](inverse-n08g-adaptive-delta.md) · [Module](../../tools/q-plane/delta-adherence.mjs) · [Regression](../../tests/q-plane-inverse-n08g.test.mjs). Exact dyadic goal-directed refinement, independent peak/horizon width targets, bounded work, explicit exhaustion, N08f routing. 2028 new exact in-session checks on 48 generated fixtures and controls; prior N08e 8030 rerun passed. Analytic 9 versus 256 uniform leaves, no wall-clock or universal speed claim. Recurring CI extended; independent pending. N09/N10/S04/E08 open.


### N08g independent verification receipt

[Run 48456878347](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48456878347), job 148847106618, commit daee2339b0d4b97af82d03e7a38c73181f070e47: success. Node v22.23.5, 150628 assertions across 35 suites, 24813 ms summed subprocess elapsed, 123204 KiB maximum individual RSS. N08g 2028 assertions, 638 ms, 99980 KiB. No controlled performance comparison or physical validation.

## 59. N09 — conventional Newtonian gravity and compact transport

[Assertions A85–A87](inverse-n09-gravity.md) · [Module](../../tools/q-plane/inverse-gravity.mjs) · [Regression](../../tests/q-plane-inverse-n09.test.mjs). Fixed-center Newtonian control with rational-radius domain, separate physical collision/coordinate pole, energy/angular momentum/eccentricity and residual rates, N07h dynamic compact comparison. 665 exact in-session checks across 72 fixtures and controls; recurring CI extended, independent pending. No finite integration or new gravitational law. N09b/N09c/N10/S04/E08 open.


### N09 independent verification receipt

[Run 48458128132](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48458128132), job 148851351344, commit 6832cf1fe17b8559b330a3981d90abb3ccfebacf: success. Node v22.23.5, 151293 assertions across 36 suites, 34433 ms summed subprocess elapsed, 121044 KiB maximum individual RSS. N09 665 assertions, 763 ms, 98864 KiB. No controlled performance comparison or physical validation.

## 60. N09b — finite gravitational trajectory convergence

[Assertions A88–A90](inverse-n09b-gravity-trajectory.md) · [Module](../../tools/q-plane/gravity-trajectory.mjs) · [Regression](../../tests/q-plane-inverse-n09b.test.mjs). Matched binary64 RK4 source/direct compact evolution, circular analytic convergence, distinct guards and invariant/constraint defects. 512 numerical checks across 54 fixtures and controls; recurring CI extended, independent pending. No certified error, continuous collision clearance, symplectic integration, measured speed or physical validation. N09c/N09d/N09e/N10/S04/E08 open.


### N09b independent verification receipt

[Run 48459194359](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48459194359), job 148854941034, commit adc8ef17263aded30e848a73a037b47f2427cd9f: success. Node v22.23.5, 151805 assertions across 37 suites, 24462 ms summed subprocess elapsed, 130832 KiB maximum individual RSS. N09b 512 assertions, 235 ms, 65084 KiB. Numerical convergence controls only; no physical validation.

## 61. N09c — certified irrational radius gravity

[Assertions A91–A93](inverse-n09c-gravity-bounds.md) · [Module](../../tools/q-plane/inverse-gravity-bounds.mjs) · [Regression](../../tests/q-plane-inverse-n09c.test.mjs). Shared inverse-radius radical, exact affine force/energy/residual/compact transport enclosures, rational parity and precision controls. 612 exact in-session checks across 48 fixtures and controls. Recurring CI extended; independent pending. No finite trajectory certification or physical validation. N09d–g/N10/S04/E08 open.


### N09c independent verification receipt

[Run 48460811704](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48460811704), job 148860424843, commit ddf080dfa980a2d52cff6d2dd7a99131d3d27fa1: success. Node v22.23.5, 152417 assertions across 38 suites, 34674 ms summed subprocess elapsed, 127920 KiB maximum individual RSS. N09c 612 assertions, 781 ms, 100056 KiB.

## 62. N09d — correlated gravitational uncertainty

[Assertions A94–A96](inverse-n09d-gravity-uncertainty.md) · [Module](../../tools/q-plane/gravity-uncertainty.mjs) · [Regression](../../tests/q-plane-inverse-n09d.test.mjs). Exact local gradient coefficients, rational linearized joint acceleration/potential covariance even at irrational radii, correlated center/strength effects, optional scaled N08b directional adapter. 304 in-session checks across 36 fixtures and controls; recurring CI extended, independent pending. No nonlinear bound or physical validation. N09e–g/N10/S04/E08 open.


### N09d independent verification receipt

[Run 48461476589](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48461476589), job 148862646268, commit 35cfa1e37d2d7e4a768a63eeea734de75c64c25f: success. Node v22.23.5, 152721 assertions across 39 suites, 37333 ms summed subprocess elapsed, 128012 KiB maximum individual RSS. N09d 304 assertions, 1832 ms, 97028 KiB. No controlled performance comparison or physical validation.

## 63. N09e — gravitational Delta and adherence reconstruction

[Assertions A97–A99](inverse-n09e-gravity-delta.md) · [Module](../../tools/q-plane/gravity-delta.mjs) · [Regression](../../tests/q-plane-inverse-n09e.test.mjs). Exact binary64 checkpoint Hermite reconstruction, N08e continuous interpolant certificates, global maxima and adherence horizon, distinct partial routes. 438 in-session checks across 18 fixtures and controls. Recurring CI extended, independent pending. No physical orbit bound or empirical validation. N09f–h/N10/S04/E08 open.


### N09e independent verification receipt

[Run 48462800427](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48462800427), job 148867140988, commit 8d54dabf517d6dd6565c6190856c9e89b1d3b9aa: success. Node v22.23.5, 153159 assertions across 40 suites, 51494 ms summed subprocess elapsed, 127912 KiB maximum individual RSS. N09e 438 assertions, 17026 ms, 127828 KiB. No physical orbit certification.

## 64. N09f — endpoint geometric projection

[Assertions A100–A102](inverse-n09f-gravity-projection.md) · [Module](../../tools/q-plane/gravity-trajectory.mjs) · [Regression](../../tests/q-plane-inverse-n09f.test.mjs). Optional tangent-lift radial normalization at initial/accepted RK4 endpoints, three-route matched comparison, geometric/physical drift diagnostics, legacy compatibility. 716 new checks across 54 circular and 9 eccentric fixtures, prior 512 rerun passed. Circular physical error improved 36, worsened 18, equal 0. No symplectic or universal accuracy claim. Recurring CI extended; independent pending. N09g/N09h/N10/S04/E08 open.


### N09f independent verification receipt

[Run 48466211277](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48466211277), job 148878775668, commit 15b29f06d350ab797bfd4af6cccea6d86c156855: success. Node v22.23.5, 153875 assertions across 41 suites, 58470 ms summed subprocess elapsed, 126800 KiB maximum individual RSS. N09f 716 assertions, 1544 ms, 76128 KiB. No controlled performance comparison or physical validation.

## 65. N09g — bounded referential selection

[Assertions A103–A105](inverse-n09g-referential-selection.md) · [Module](../../tools/q-plane/gravity-referential-selection.mjs) · [Regression](../../tests/q-plane-inverse-n09g.test.mjs). Coarse/fine numerical comparison, explicit tolerances and eligibility, bounded RHS count, deterministic ranking and no silent source fallback. 120 in-session checks across 12 fixtures and controls. Recurring CI extended; independent pending. No certified error, global optimum, dynamic switching or performance claim. N09h/N09i/N10/S04/E08 open.


### N09g independent verification receipt

[Run 48467620488](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48467620488), job 148883549561, commit 1a6c294b1121a28ee5de994058a785290397165a: success. Node v22.23.5, 153995 assertions across 42 suites, 44698 ms summed subprocess elapsed, 128172 KiB maximum individual RSS. N09g 120 assertions, 1779 ms, 93832 KiB. No certified physical error or performance advantage.

## 66. N09h — certified nonlinear gravitational uncertainty

[Assertions A106–A108](inverse-n09h-gravity-nonlinear-bounds.md) · [Module](../../tools/q-plane/gravity-nonlinear-bounds.mjs) · [Regression](../../tests/q-plane-inverse-n09h.test.mjs). Shared bounded affine parameter regions, exact correlated relative modes, adaptive clearance refinement, conditional nonlinear force/potential/direction certificates, collision witness versus unresolved distinction. 2141 in-session checks across 36 generated regions and controls. Recurring CI extended; independent pending. No complete collision feasibility, finite trajectory certificate or physical validation. N09i–k/N10/S04/E08 open.


### N09h independent verification receipt

[Run 48468397743](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48468397743), job 148886165881, commit 45153d3a2b50db69fd821ee1d9ce0ea93c0ea799: success. Node v22.23.5, 156136 assertions across 43 suites, 33800 ms summed subprocess elapsed, 124736 KiB maximum individual RSS. N09h 2141 assertions, 220 ms, 79972 KiB. No finite trajectory certificate or physical validation.

## 67. N09i — structure-preserving gravitational comparison

[Assertions A109–A111](inverse-n09i-gravity-structure-integration.md) · [Module](../../tools/q-plane/gravity-structure-integration.mjs) · [Regression](../../tests/q-plane-inverse-n09i.test.mjs). Conventional RK4 vs velocity-Verlet and compact canonical conjugacy, equal-step and near-equal force count, eight-period analytic orbit controls, invariant drift and independent guards. 222 in-session checks across 24 fixtures and controls. Recurring CI extended; independent pending. No certified numerical/physical error or universal advantage. N09j–m/N10/S04/E08 open.


### N09i independent verification receipt

[Run 48469078025](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48469078025), job 148888426914, commit 454f09abf65512887e3ab7aeabd16234e728b29b: success. Node v22.23.5, 156358 assertions across 44 suites, 65480 ms summed subprocess elapsed, 129616 KiB maximum individual RSS. N09i 222 assertions, 3740 ms, 73460 KiB. No certified physical error or measured speed advantage.

## 68. N09j — dynamic referential switching

[Assertions A112–A114](inverse-n09j-gravity-chart-switching.md) · [Module](../../tools/q-plane/gravity-chart-switching.mjs) · [Regression](../../tests/q-plane-inverse-n09j.test.mjs). Direct compact RK4 with bounded accepted-boundary chart changes, conditioning trigger/hysteresis, physical state roundtrip and canonical covector diagnostics, explicit guards and fixed-path parity. 151 in-session checks across 12 fixtures and controls. Recurring CI extended; independent pending. No intermediate-stage switching, uncertainty transport, certified accuracy or physical validation. N09k–m/N10/S04/E08 open.


### N09j independent verification receipt

[Run 48472004056](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48472004056), job 148898285666, commit 35808a737712e8472f07ca5b1b083925e13ae97b: success. Node v22.23.5, 156509 assertions across 45 suites, 36927 ms summed subprocess elapsed, 124128 KiB maximum individual RSS. N09j 151 assertions, 570 ms, 63500 KiB. No uncertainty transport or certified physical error.

## 69. N09k — dependency-aware source trajectory reuse

[Assertions A115–A117](inverse-n09k-source-reuse.md) · [Module](../../tools/q-plane/gravity-referential-selection.mjs) · [Regression](../../tests/q-plane-inverse-n09k.test.mjs). Source integrations once per resolution, compact-only backend, reduced RHS budget 12N(1+2K), original route/ranking parity and partial guards. 223 in-session checks across 18 fixtures and controls; prior 120 rerun. No wall-clock speed or new physics claim. Independent pending. N09l–n/N10/S04/E08 open.


### N09k independent verification receipt

[Run 48473083150](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48473083150), job 148901900321, commit d8f44425d17b2670b359588bf4494cba458e8dde: success. Node v22.23.5, 156732 assertions across 46 suites, 49436 ms summed subprocess elapsed, 124812 KiB maximum individual RSS. N09k 223 assertions, 2470 ms, 102596 KiB. No wall-clock performance claim.

## 70. N09l — exact collision feasibility and radial extrema

[Assertions A118–A120](inverse-n09l-gravity-collision-feasibility.md) · [Module](../../tools/q-plane/gravity-nonlinear-bounds.mjs) · [Regression](../../tests/q-plane-inverse-n09l.test.mjs). Exact convex box KKT minimum, vertex maximum, complete instantaneous collision feasibility, radial bound integration via inspectExact. 805 new checks across 36 regions and controls; 2141 prior rerun. No finite trajectory certificate or runtime advantage. Independent pending. N09m–n/N10/S04/E08 open.


### N09l independent verification receipt

[Run 48475826808](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48475826808), job 148911017658, commit d6b72f0c33028c12bed095254a22eedf7249cbd6: success. Node v22.23.5, 157537 assertions across 47 suites, 51257 ms summed subprocess elapsed, 126000 KiB maximum individual RSS. N09l 805 assertions, 125 ms, 66812 KiB. No finite-time trajectory certificate in N09l.

## 71. N09m — validated finite-time gravity evolution

[Assertions A121–A123](inverse-n09m-gravity-validated-evolution.md) · [Module](../../tools/q-plane/gravity-validated-evolution.mjs) · [Regression](../../tests/q-plane-inverse-n09m.test.mjs). Strict interval Picard tube inclusion, continuous conditional clearance, integral endpoint enclosure, dyadic outward rounding, bounded step-halving, explicit certified prefixes. 516 in-session checks across 18 analytical fixtures and controls. Recurring CI extended; independent pending. No sharpness, long-term, or empirical validation claim. N09n–p/N10/S04/E08 open.


### N09m independent verification receipt

[Run 48476591634](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48476591634), job 148913540540, commit f127ad496e2c56ae47b9f8f6b664e83197c0e179: success. Node v22.23.5, 158053 assertions across 48 suites, 51474 ms summed subprocess elapsed, 127104 KiB maximum individual RSS. N09m 516 assertions, 465 ms, 95336 KiB. Conditional mathematical certificates, no empirical validation.

## 72. N09n — evidence-separated integrator selection

[Assertions A124–A126](inverse-n09n-integrator-selection.md) · [Module](../../tools/q-plane/gravity-integrator-selection.mjs) · [Regression](../../tests/q-plane-inverse-n09n.test.mjs). Explicit certified versus numerical policy, complete/prefix and endpoint-width gates, coarse/fine accuracy/conservation/work ranking, representation and structure requirements, separate logical budgets, no silent fallback. 138 in-session checks across 12 numerical fixtures and certified controls. Recurring CI extended; independent pending. No physical validation or global optimum. N09o–q/N10/S04/E08 open.


### N09n independent verification receipt

[Run 48477722531](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48477722531), job 148917301761, commit c090352827a028792e020d00db211cc18b61cc19: success. Node v22.23.5, 158191 assertions across 49 suites, 48297 ms summed subprocess elapsed, 128324 KiB maximum individual RSS. N09n 138 assertions, 570 ms, 76276 KiB. No runtime or global optimum claim.

## 73. N09o — exact uncertainty transport across chart transitions

[Assertions A127–A129](inverse-n09o-chart-uncertainty-transport.md) · [Module](../../tools/q-plane/phase-chart-transport.mjs) · [Regression](../../tests/q-plane-inverse-n09o.test.mjs). Exact local tangent covariance transport with PSD/tangent validation and physical roundtrip, exact finite weighted atom transport, chart provenance. 176 in-session checks across 14 configurations and controls. Independent pending. No moving frame uncertainty, hard region or in-flight integration claim. N09p–q/N10/S04/E08 open.

## 74. P01 — multi-particle Q measurement benchmark

[Particle benchmark](particle-p01-measurement-benchmark.md) · [Module](../../tools/q-plane/particle-measurement-benchmark.mjs) · [Regression](../../tests/q-plane-particle-p01.test.mjs). Six species, relativistic vacuum magnetic trajectories, operational Delta/heading adherence, transit time, signed rotation and alias diagnostics, matched-rigidity/neutral ambiguity controls. 1773 in-session checks across 216 tracks. No detector, material or physical validation. P02–P04 and N09p–q/N10/S04/E08 open. N09o hosted verification pending at base read.

## 75. P02a — interchangeable atomic and particle references

[Pair mechanics](particle-p02a-pair-interactions.md) · [Module](../../tools/q-plane/particle-pair-interaction.mjs) · [Regression](../../tests/q-plane-particle-p02a.test.mjs). 1038 checks across 144 ordered pairs, copper isotope controls, reciprocal kinematics, explicit central force models. No full atom interaction or detector validation. Independent pending.


### P02a hosted verification receipt

[Run 48481076727](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48481076727), job 148928547221, commit 4bb0738b03a768fc792f9093ffb831bb7ee30916: success. Node v22.23.5, 161178 assertions across 52 suites, 70786 ms summed subprocess elapsed, 126904 KiB maximum individual RSS. P02a 1038 assertions, 46 ms, 55116 KiB. Synthetic model only.

## 76. P02b — reciprocal two-body trajectory evolution

[Pair evolution](particle-p02b-pair-evolution.md) · [Module](../../tools/q-plane/particle-pair-evolution.mjs) · [Regression](../../tests/q-plane-particle-p02b.test.mjs). Direct pair versus reduced-mass kick-drift-kick, moving copper reference and transit, role exchange, recoil, relative Delta and heading diagnostics, conservation and guards. 108 in-session checks across 9 copper fixtures and controls. Shared force law, no continuous clearance or physical validation. Independent pending.


### P02b hosted verification receipt

[Run 48482671034](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48482671034), job 148933848058, commit da58f02ceca51a59ccb67198e4a7f330b5cf6b0c: success. Node v22.23.5, 161286 assertions across 53 suites, 39552 ms summed subprocess elapsed, 128688 KiB maximum individual RSS. P02b 108 assertions, 347 ms, 68776 KiB. Synthetic classical controls only.

## 77. P02c — joint reciprocal interaction uncertainty

[Ensemble mechanics](particle-p02c-pair-uncertainty.md) · [Module](../../tools/q-plane/particle-pair-ensemble.mjs) · [Regression](../../tests/q-plane-particle-p02c.test.mjs). Joint weighted initial/endpoint covariance and relative position, common-mode cancellation, both-route eligibility, explicit failed mass and conditional policy. 57 in-session checks across 6 fixtures and controls. No continuous physical uncertainty certificate. Independent pending.


### P02c hosted verification receipt

[Run 48483867560](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48483867560), job 148937832108, commit f824ce67b88bd22dbe617c215e2c07786002cfed: success. Node v22.23.5, 161343 assertions across 54 suites, 72741 ms summed subprocess elapsed, 129240 KiB maximum individual RSS. P02c 57 assertions, 694 ms, 66844 KiB. Finite synthetic ensemble only.

## 78. P02d — reciprocal spherical Strange Entry

[Entry geometry](particle-p02d-strange-entry.md) · [Module](../../tools/q-plane/particle-strange-entry.mjs) · [Regression](../../tests/q-plane-particle-p02d.test.mjs). Declared 3D orientation, full sphere encoding/decoding, antipodal role exchange, radial approach, linear closest approach geometry, explicit pole and resolution guards. 1451 in-session checks across 160 fixtures and controls. Lab-relative geometry only, no force prediction or physical validation. Independent pending.


### P02d hosted verification receipt

[Run 48484741606](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48484741606), job 148940714838, commit f8e51a9dd6bcc475b7b467f8f38f3010cc3cb6b9: success. Node v22.23.5, 162794 assertions across 55 suites, 51128 ms summed subprocess elapsed, 128372 KiB maximum individual RSS. P02d 1451 assertions, 42 ms, 55240 KiB.

## 79. P02e — comparative interaction geometry

[Geometry comparison](particle-p02e-geometry-comparison.md) · [Module](../../tools/q-plane/particle-geometry-comparison.mjs) · [Regression](../../tests/q-plane-particle-p02e.test.mjs). Linear impact, observed accepted endpoint minimum and numerical effective-potential turning bracket; reciprocal copper controls. 246 in-session checks across 24 fixtures and controls. Shared synthetic force; no certified continuum or empirical prediction. Independent pending.


### P02e hosted verification receipt

[Run 48486861061](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48486861061), job 148947796604, commit 0333236960e0e9d03e530cf56e14a4ba12a9c5ab: success. Node v22.23.5, 163040 assertions across 56 suites, 74057 ms summed subprocess elapsed, 129344 KiB maximum individual RSS. P02e 246 assertions, 1613 ms, 80608 KiB. Synthetic central force only.

## 80. P02f — reciprocal incoming/outgoing directional transition

[Transition diagnostics](particle-p02f-entry-transition.md) · [Module](../../tools/q-plane/particle-entry-transition.mjs) · [Regression](../../tests/q-plane-particle-p02f.test.mjs). Incident basis, longitudinal and transverse displacement/ballistic residual, reciprocal spherical direction, antipodal axis guard, impulses and energy. 251 in-session checks across 24 fixtures and controls. Checkpoint-only synthetic evidence, no empirical validation. Independent pending.


### P02f hosted verification receipt

[Run 48552825953](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48552825953), job 149174059516, commit add5ff97922a1e0153761d38d847c2af1962757f: success. Node v22.23.5, 163291 assertions across 57 suites, 44390 ms summed subprocess elapsed, 133320 KiB maximum individual RSS. P02f 251 assertions, 582 ms, 106248 KiB. Synthetic classical interaction only.

## 81. P02g — multidimensional transition uncertainty

[Directional ensemble](particle-p02g-directional-ensemble.md) · [Module](../../tools/q-plane/particle-directional-ensemble.mjs) · [Regression](../../tests/q-plane-particle-p02g.test.mjs). Joint residual/impulse/energy moments, unit-vector directional statistics, second moments, explicit undefined and failed weight, conditional gates, reciprocal copper controls. 61 in-session checks across 6 fixtures and controls. No continuous certification or physical validation. Independent pending.


### P02g hosted verification receipt

[Run 48620839662](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48620839662), job 149418351867, commit 67b768116487fdcdd0cfa1e261a9a93b31021846: success. Node v22.23.5, 163352 assertions across 58 suites, 41320 ms summed subprocess elapsed, 128024 KiB maximum individual RSS. P02g 61 assertions, 446 ms, 84752 KiB.

## 82. P03a — atomic electronic reference data and internal energy ledger

[Atomic state data](particle-p03a-atomic-internal-energy.md) · [Module](../../tools/q-plane/atomic-internal-energy.mjs) · [Regression](../../tests/q-plane-particle-p03a.test.mjs). Source-backed thresholds, selected Cu levels and charge states, reciprocal nominal energy accounting, decimal/fraction adapter, charge/electron accounting. 880 in-session checks across 144 paired controls and guards. No transition probabilities or full density model. Independent pending.


### P03a hosted verification receipt

[Run 48622681156](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48622681156), job 149424942986, commit 3e241bd7e8ce3dc3e71c69a526e4fc1717cf8a46: success. Node v22.23.5, 164232 assertions across 59 suites, 73604 ms summed subprocess elapsed, 129488 KiB maximum individual RSS. P03a 880 assertions, 96 ms, 58536 KiB.

## 83. P03b — neutral particle interaction channel registry

[Neutral channels](particle-p03b-neutral-channels.md) · [Module](../../tools/q-plane/neutral-particle-channels.mjs) · [Regression](../../tests/q-plane-particle-p03b.test.mjs). Explicit physical projectile role, isolated elastic/Compton kinematic controls, data-required atomic/nuclear channels, no probabilities. 407 in-session checks across 81 fixtures and controls. Independent pending.


### P03b hosted verification receipt

[Run 48623888878](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48623888878), job 149429230252, commit b7fc9a133c3539bd84bdb3f2189bd518114e606f: success. Node v22.23.5, 164639 assertions across 60 suites, 68315 ms summed subprocess elapsed, 127700 KiB maximum individual RSS. P03b 407 assertions, 41 ms, 54728 KiB.

## 84. P03c — invariant electronic threshold kinematics

[Electronic kinematics](particle-p03c-electronic-kinematics.md) · [Module](../../tools/q-plane/atomic-channel-kinematics.mjs) · [Regression](../../tests/q-plane-particle-p03c.test.mjs). Ionic/excited rest energy accounting, stable COM available energy, nominal channel margin, two-body final kinetic magnitudes, explicit multi-body allocation gap. 392 in-session checks across 72 fixtures and controls. No transition dynamics or probabilities. Independent pending.


### P03c hosted verification receipt

[Run 48633828694](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48633828694), job 149464641341, commit ac63e47e07821c34129947ae08f0c5e03fe0c20e: success. Node v22.23.5, 165031 assertions across 61 suites, 77850 ms summed subprocess elapsed, 126352 KiB maximum individual RSS. P03c 392 assertions, 143 ms, 59280 KiB.

## 85. P03d — interaction capability registry

[Registry](particle-p03d-interaction-registry.md) · [Module](../../tools/q-plane/particle-interaction-registry.mjs) · [Regression](../../tests/q-plane-particle-p03d.test.mjs). Twelve explicit operations, initial-state preflight, conditional parameter requirements, unsupported/data-required status, no fallback and selected-only backend dispatch. 881 in-session checks across 144 ordered pair fixtures and controls. No new physics or physical validation. Independent pending.


### P03d hosted verification receipt

[Run 48636580361](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48636580361), job 149474485229, commit 6d8dd61bc85e3b4aa54ff10d88b7c91594626ad9: success. Node v22.23.5, 165912 assertions across 62 suites, 58407 ms summed subprocess elapsed, 127752 KiB maximum individual RSS. P03d 881 assertions, 71 ms, 57632 KiB.

## 86. P03e — analytic hydrogen spatial electronic control

[Spatial density](particle-p03e-spatial-density.md) · [Module](../../tools/q-plane/atomic-spatial-density.mjs) · [Regression](../../tests/q-plane-particle-p03e.test.mjs). Normalized 1s, 2s, 2p0 density and radial probability, quantiles, declared axis, independent quadrature, explicit nonhydrogen guard. 185 in-session checks across 33 point fixtures and controls. No multi-electron or interaction probability claim. Independent pending.


### P03e hosted verification receipt

[Run 48648097610](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48648097610), job 149515696432, commit 43a3b6884f226be42d205cd30d752e20ce59ba0b: success. Node v22.23.5, 166097 assertions across 63 suites, 75057 ms summed subprocess elapsed, 128420 KiB maximum individual RSS. P03e 185 assertions, 66 ms, 58096 KiB.

## 87. P03f — screened spherical multi-electron density

[Screened density](particle-p03f-screened-density.md) · [Module](../../tools/q-plane/atomic-screened-density.mjs) · [Regression](../../tests/q-plane-particle-p03f.test.mjs). H and Cu ground-state group density, ionization occupancy, normalized radial distributions, reciprocal point sampling. 564 checks across 80 point fixtures and controls. Integer-n spherical approximation, not external radial density validation. Independent pending.


### P03f hosted verification receipt — shelving baseline

[Run 48649595627](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48649595627), job 149521058009, commit 5f069dc92ba87a928f7405a3c5b690589ecc1914: success. Node v22.23.5; 166661 assertions across 64 suites; 77306 ms summed subprocess elapsed; 129536 KiB maximum individual peak RSS; P03f 564 assertions, 89 ms, 58920 KiB. Computational regression evidence only.

## 88. Research shelving and autonomous-local handoff

Owner-directed suspension on 2026-12-10 at verified experimental commit 5f069dc92ba87a928f7405a3c5b690589ecc1914. [Handoff](autonomous-research-handoff.md) · [Machine-readable backlog](autonomous-research-backlog.json). 26 initial work packages / 64 relative complexity units, not time estimates or completion percentages. R00–R02 local readiness and owner authorization precede research resumption; P03g scientific next. No code, scheduling, or live infrastructure changes. Existing CI retained.
