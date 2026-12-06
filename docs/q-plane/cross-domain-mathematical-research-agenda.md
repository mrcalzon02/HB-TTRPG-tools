# Q-Plane — cross-domain mathematical research agenda

Research continuation, December 2026 Alaska. Base repository revision c350998ec77f38bdac79f9ded020d3e8bb8e7897. Owner direction: investigate what the mathematics could describe beyond neutron observation and sine-wave allocation. [Foundations](../q-plane-math-theory.md) · [Referential consistency](referential-consistency-and-joint-transport.md) · [Population covariance and information](population-coherence-and-information-exclusion.md) · [Originating traversal plane](origin-traversal-plane-correction.md).

Status: proposed applications and mathematical extensions, with one executed elementary graph-closure check. Not a claim of novelty, general superiority, validated engineering performance or a physical theory. Preserve the original Q-Plane model; generalized definitions are optional extensions, not a replacement. No particle or material-design simulation is developed.

## 1. What should be generalized?

Q-Plane research already has anchored source/return identities, signed tangential/receding branches, prime progression and fractional reconciliation, eccentric Delta arcs, full spherical Strange Entry, peak heading B, typed coherence, geometric admissibility, reference transformations, probability ranges, and joint consistency/information bookkeeping. These ingredients may apply to abstract states rather than only spatial points.

Separate (a) the underlying state space and metric; (b) a declared reference, attachment and progression; (c) the relation or admissible family; (d) its uncertainty and measurement model; (e) a chosen prime or nonprime encoding; and (f) domain-specific interpretation. Not every domain supports angular vectors, smooth arcs, a plane, or even a meaningful signed displacement. Do not import those assumptions where unjustified.

For a Euclidean feature space with a declared affine reference x0+V and orthogonal projector P0 onto V, a candidate generalized displacement is Delta_perp=(I-P0)(x-x0), with magnitude ||Delta_perp||. In codimension one, an inherited oriented normal yields a signed scalar. In higher codimension retain the normal vector; an arbitrary sign is not meaningful. For curved references use a declared metric and closest-point or other correspondence, with explicit ambiguity where projections are not unique. Feature scales/units must be declared. This extension is not a redefinition of the original signed spatial Delta.

## 2. Candidate application questions and controls

| Track | Questions Q mathematics might address | Conventional comparators / validation |
|---|---|---|
| Geometry and inverse reconstruction | Can independent tangents, coherence bounds and anchors restrict the family of spatial curves? Can a compact descriptor retain eccentricity, peak location and heading? | Hermite/B-spline interpolation, curvature-bounded geometry; held-out point/tangent error, coverage, shape ambiguity |
| Signal analysis | Can excursion asymmetry, peak location, phase and coherence distinguish signals with identical extrema? Can missing intervals be bounded? | Fourier/wavelet representations, conventional interpolation; reconstruction and phase errors, uncertainty coverage |
| Robotics and multi-view estimation | Can attachment-relative observations and frame transformations expose incompatible loops without assigning a false absolute reference? | Factor graphs, pose-graph optimization, interval/set-membership estimation; pose error and calibration |
| System diagnostics | Can deviation from an explicitly learned normal reference reveal gradual drift versus a genuine model change? | PCA/residual models, change-point detection; false alarms, latency, held-out regime identification |
| Directional populations/material characterization | Can first/second/higher moments distinguish alignment, opposed populations, planar bands and multimodal distributions? | Directional statistics and orientation tensors; angular error, multimodality, tensor/eigenstructure accuracy |
| AI and semantic relations | Can source-conditioned relational graphs retain distinct contexts, conflicting associations and directional neighborhoods at compact size? | Cosine similarity, embedding and graph models; held-out retrieval, calibration, memory and runtime. Semantic directions are model-dependent, not physical angles |
| Network and decision constraints | Can individually feasible relations be composed, checked jointly, and narrowed without losing alternatives? | Constraint satisfaction, difference constraints, graph optimization; exact feasibility, conflict witnesses, cost |
| Information representation | When is a range partition too coarse for a downstream query or transformation? Can fractional refinement recover needed distinctions at a matched budget? | Uniform/equal-area/adaptive bins, quantization and information theory; proper scores, bound tightness, bit/storage cost |
| Dynamical systems and path dependence | Can peak, integrated excursion, recovery asymmetry and loop orientation distinguish equal-endpoint processes? | State-space models, hysteresis descriptors, dynamical-systems analysis; regime prediction, stability and generalization |
| Numerical arithmetic and structural identities | What composition laws, inverse relations, partial orders or noncommuting operators follow from explicit Q rules? | Relational algebra, group/graph mathematics; associativity/domain tests and counterexamples; do not assert novelty without comparison |

Starting references for established comparators: [GTSAM factor graphs and loop closure](https://gtsam.org/tutorials/intro.html); [Reliable Robot Localization, set-membership state estimation](https://www.oreilly.com/library/view/reliable-robot-localization/9781848219700/c01.xhtml); [SciPy cubic Hermite interpolation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.CubicHermiteSpline.html); [SciPy PCHIP](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.PchipInterpolator.html); [scikit-learn cosine similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html). These references describe existing techniques, not validations of Q-Plane. Other comparator families above are proposed next literature-review targets.

## 3. A concrete non-particle derivation: relational closure

For relations R_AB subset A×B and R_BC subset B×C, define R_BC o R_AB={(a,c): exists b with (a,b) in R_AB and (b,c) in R_BC}. This standard relational composition is associative when types match; reversing a relation transposes it rather than automatically producing an inverse function. To reconcile two paths, intersect their compatible sets while preserving shared-variable constraints and provenance. Pairwise consistency need not imply global consistency.

Elementary scalar example: for real quantities in a common unit, B-A in [a,b], C-B in [c,d], then C-A in [a+c,b+d]. If the directly measured C-A lies in [e,f], the gap between the implied and observed intervals is

    g=max(0,e-(b+d),(a+c)-f).

For this isolated three-variable unconstrained scalar triangle, g=0 iff all three constraints can be satisfied together; g>0 is the minimum adjustment of the direct difference to recover feasibility with the other two fixed. Shared constraints elsewhere can restrict the feasible set further. Example B-A in [2,3], C-B in [4,5], C-A in [1,4]: chain implies [6,8], so minimum discrepancy is 2 units. Do not mix units or apply scalar sums to wrapped angles or noncommuting 3D transformations.

For exact frame transformations on a common consistent graph, a closed loop must compose to the identity, using correctly ordered transformations. Nonzero residual can indicate inconsistency, drift, wrong convention or model error; uncertain transforms need joint feasibility and appropriate metric. This is standard loop closure, not a novel physical law. A different example: three binary variables with A=B, B=C, A!=C. Every two constraints are jointly feasible (two assignments each), but all three have zero feasible assignments. Therefore independently plausible links cannot establish global coherence.

Executed 3375 exhaustive integer-endpoint interval triangle fixtures (interval endpoints from -2 through 2, low<=high; all triples), verifying the analytic interval gap against exhaustive integer choices. 2487 compatible and 888 incompatible. The integer check exercises a restricted finite domain; the real-interval result follows from the interval sum proof. Also enumerated all eight binary triples for the parity counterexample. No practical benchmark yet.

## 4. Other mathematical factors worth deriving

- Integrated excursion: area under a signed Delta profile in a declared progression, distinct from maximum height. Example A sin(pi q) and A sin²(pi q) on [0,1] have equal maximum A and endpoints, but signed integrals 2A/pi and A/2. These are different shapes; their endpoint slopes differ. For temporal data integrate with respect to physical time if duration matters.
- Deviation centroid and recovery asymmetry: where the excursion is concentrated, not just its peak; define the measure and nonzero denominator explicitly. Compare with existing eccentricity and independent progression.
- Relational closure residual: inconsistency between direct and composed measurements; identify the subset of constraints responsible, rather than relabeling all incompatibility as a physical transition.
- Reference-subspace change: compare old and new fitted subspaces with principal angles and uncertainty, while retaining the original reference. Use independent data to avoid confusing fitting error or adaptive normalization with a real state change.
- Path dependence: signed oriented loop integral in a declared feature space, where cycles with the same endpoints can differ; physical units and orientation are domain-specific. Not every closed curve is a physical hysteresis law.
- Directional relationship graph: distinguish local alignment, global cycle compatibility, shared provenance, and genuinely dependent observations. Test contextual relations without equating a similarity value with probability.
- Adaptive measurement refinement: use the previously derived sharp probability intervals or information-loss criterion to decide where a partition needs refinement. Compare prime, regular and adaptive alternatives with equal storage and evidence.

## 5. Development sequence and evaluation criteria

First build a cross-domain abstract relation interface (state type, frame, metric, units, admissible sets, provenance, transformations, optional probability). Then implement isolated geometry, signal and graph/diagnostic demonstrators with known synthetic answers. Preserve common operators and explicitly identify domain-specific assumptions. Compare against strong conventional baselines using equal information, storage and compute budgets; report failure cases and uncertainty. Separately test prime-specific effects with matched nonprime partitions and controlled alignment; prior Q experiments have not established a general prime advantage. Keep exact identities, proposed definitions and observed improvements distinguished. Later select domains based on actual utility, not on a presumed neutron interpretation.

The present priority recommendation is relational closure and constrained reconstruction, then reusable diagnostics and information-budget experiments; AI/semantic applications are exploratory. No external application has yet been validated.

## Reproduction of the executed elementary check

```js
function exercise(){
 const intervals=[];for(let lo=-2;lo<=2;lo++)for(let hi=lo;hi<=2;hi++)intervals.push([lo,hi]);
 let tested=0,compatible=0,incompatible=0,maxGap=0;
 for(const a of intervals)for(const b of intervals)for(const c of intervals){
   const low=a[0]+b[0],high=a[1]+b[1];
   const gap=Math.max(0,c[0]-high,low-c[1]);
   let exhaustive=Infinity;
   for(let x=a[0];x<=a[1];x++)for(let y=b[0];y<=b[1];y++)for(let z=c[0];z<=c[1];z++)exhaustive=Math.min(exhaustive,Math.abs(x+y-z));
   if(gap!==exhaustive)throw Error("triangle gap mismatch");
   tested++;compatible+=+(gap===0);incompatible+=+(gap>0);maxGap=Math.max(maxGap,gap);
 }
 const assignments=[];for(let a=0;a<=1;a++)for(let b=0;b<=1;b++)for(let c=0;c<=1;c++)assignments.push([a,b,c]);
 const rules=[([a,b])=>a===b,([a,b,c])=>b===c,([a,b,c])=>a!==c];
 const pairwise=rules.map((_,i)=>assignments.filter(s=>rules.every((r,j)=>j===i||r(s))).length);
 const global=assignments.filter(s=>rules.every(r=>r(s))).length;
 if(global!==0||pairwise.some(n=>n===0))throw Error("joint closure example failed");
 return {tested,compatible,incompatible,maxGap,parity:{pairwise,global},example:{AB:[2,3],BC:[4,5],AC:[1,4],implied:[6,8],minimumGap:2}};
}
console.log(JSON.stringify(exercise(),null,2));
```
