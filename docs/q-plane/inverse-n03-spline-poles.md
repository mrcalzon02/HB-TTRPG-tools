# N03 — inverse rational spline geometry and exact pole detection

Base bd768bd3f0f35d25fdcaeca6770917796fed9044. Continuation of N01, N01b, N02 and S01–S03. Abstract finite rational spline segments; no physical negative dimensions, new gravity law or empirical validation.

## A13: pole condition and exact common-polynomial classification

A declared polynomial segment r(q), q in [0,1], degree <=3 per coordinate, in R^n with center c and a>0. Write x=r-c. Reciprocal chart coordinate y=-a²x/(x dot x). The denominator is zero iff every coordinate polynomial x_i(q) vanishes. Over Q, common roots over R are exactly the real roots of their polynomial gcd (Bezout identity and divisibility); ignore identically zero components, and if all are zero classify entire segment as pole. Rational gcd via Euclidean division; normalize monic. Distinct root counts: square-free part g/gcd(g,g'), remove roots at 0 and 1, Sturm chain p,p', negative remainders, sign variations ignoring zero entries. Difference of variations at 0 and 1 counts distinct interior roots; endpoints recorded separately. No reliance on sign changes of the norm or sampled values. Handles even multiplicity and irrational common roots. Counts only; isolation intervals and algebraic root locations not implemented. Exact for declared rational polynomial, not inferred uncertain controls. No ambiguous classifier outcome for valid input in restricted domain; resource usage not formally bounded.

## A14: compact continuation and rational spline image

u(x)=(2ax/(a²+||x||²),(||x||²-a²)/(a²+||x||²)). Denominator positive everywhere; u inverse=-u, so compact continuation is defined even at x=0. At pole, ordinary inverse coordinates undefined, compact inverse north pole. Inverse coordinates are rational functions with denominator degree <=6; not generally polynomial cubics. Compactification preserves a continuous curve through a pole, but loses radial direction at the pole; no finite Euclidean tangent/Delta assigned to inverse point there. A declared smooth source maps smoothly to compact sphere; neither physical continuity nor a collision event is implied. For a source path with a zero of order m, x=(q-q0)^m v(q), v(q0) nonzero, y=-a² (q-q0)^(-m) v(q)/||v(q)||². Thus approach sides reverse for odd m, coincide for even m. At an irrational pole this is a local mathematical statement, not an implemented direction extractor; N07 remains open.

## A15: certified clearance and independent root check

Convert each polynomial of degree <=3 to cubic Bernstein controls; repeated exact midpoint de Casteljau splitting. Each coordinate lies within min/max of its four controls, so squared distance of the coordinate box to zero is a lower bound on source squared radius. Convexity bounds squared norm above by largest squared norm of its controls. Union over subsegments: min of lower, max of upper. Child boxes and convex hulls lie inside parents; refinement cannot widen bounds. If lower>0, inverse squared radius in [a^4/upper,a^4/lower]. If lower=0, do not divide; clearance-not-certified is distinct from pole-intersecting. Exact gcd/Sturm can establish pole-free even when coarse bounds fail. On a compact pole-free polynomial segment the true minimum radius is positive; uniform subdivision converges and sufficiently fine subdivision certifies clearance (fixed depth limit may be insufficient). For uncertain controls need separate quantification, not implemented.

## API and assumptions

Experimental module tools/q-plane/inverse-spline.mjs, not added to stable index. record {id,frame,center,scale,coefficients}, 1..32 coordinates, each 1..4 rational strings of length <=96; coefficient order ascending powers of normalized local q; common Euclidean units. center and scale same units. classify returns normalized source and exact distinct root flags/count. evaluate returns source-relative coordinates, inverse-relative coordinates (null at pole), compact and compactInverse coordinates. bounds returns squared rational radius bounds, optional reciprocal radius bounds, depth 0..8. No parameter beyond [0,1], unknown control solver, multi-segment continuity validator, full Q branch/B/Strange Entry transport, physical metric, arbitrary rational source curve, or global resource guarantees. Explicit center and frame retained; no automatic universal physical frame. Compact coordinates dimensionless, not original Euclidean metric. Existing core untouched.

## Executed verification

7398 in-session assertions across 180 planted fixtures with n=1,2,3,8,16,32, plus explicit cases. Seed 0x514e3033. {"analytic classification":9,"pole finite compact":1,"inverse compact at pole":1,"dyadic sampling misses tangential pole":1,"translated center":1,"invalid scale":1,"outside progression":1,"unresolved bound is not pole":1,"coarse box cannot exclude zero":1,"refined box eventually positive":1,"planted common root oracle":180,"nested clearance bounds":180,"pole not falsely certified":120,"continuous enclosure sample control":1620,"compact unit sphere":1620,"compact antipodal relation":1620,"inverse radius identity":1500,"inverse radius bounds":540}. 60 safe and 120 pole-intersecting randomized fixtures; safe clearance certificates at depths 0 and 4: 60, 60. This generator intentionally includes simple safe polynomials, not representative performance evidence. Explicit two-coordinate near-pole case distinguishes root proof from box certification; double root at 1/3 missed by every dyadic sample j/32; irrational root sqrt(1/2); endpoints, zero segment, distinct roots, translated center, and input rejection. Analytic identities justify continuous bounds, not dense sampling alone. In-session tests execute actual factory and shared fetched kernel; standalone Node CI pending. Repeat via node tests/q-plane-inverse-n03.test.mjs, integrated into push/manual/weekly runner. Provisional rational input and degree/depth limits. No empirical or physical validation. N04 metric and chart transport next; S04 and E08 open.

## Independent Node verification receipt

[Run 48224354512](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48224354512), job 148032197818, code commit e84a992bcef17cbc951132a196fc080f9e6870c5, conclusion success. Node v22.23.5, linux/x64. 78,474 assertions across 12 standalone suites; summed subprocess elapsed 5548 ms, maximum individual RSS 104376 KiB.

| Suite | Assertions | Elapsed ms | Peak RSS KiB |
|---|---:|---:|---:|
| core | 7264 | 491 | 59720 |
| transforms | 7021 | 756 | 63668 |
| constraints | 4574 | 259 | 63768 |
| geometry | 11696 | 1194 | 104376 |
| succession | 2416 | 124 | 67672 |
| integration | 24 | 50 | 53952 |
| kernel | 13233 | 135 | 54120 |
| spline-research | 4102 | 1329 | 96596 |
| inverse-n01 | 4920 | 339 | 60868 |
| inverse-center | 2822 | 344 | 61352 |
| inverse-n02 | 13004 | 124 | 56712 |
| inverse-n03 | 7398 | 403 | 75180 |

Single hosted run including startup and test overhead, no controlled performance or physical validation. N04 introduced separately.
