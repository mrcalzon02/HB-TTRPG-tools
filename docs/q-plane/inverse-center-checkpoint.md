# N01b — paired central referential, inverse scaling and checkpoint

Base 129c586580fa1a0ba7d9114f014ca78a42025b13. User requested checkpoint, mathematical assertions, assumptions and recurring verification; investigate an inverted universal dimensional coordinate as center. Interpretation is provisional: a dual-chart compactification, not a claim that the universe has an absolute physical center or negative ordinary dimensionality.

## Assertion ledger
- A01 (established): ordinary point dimension 0, antipodal radial inversion J_a(x)=-a²x/||x||² preserves ordinary dimension on its nonsingular domain; positive scale a.
- A02 (established): r/a=b^t, b>1; inverse magnitude r'/a=b^-t. Positive/negative dilation weights ±n for volume under corresponding source scaling, not actual axes or negative mass.
- A03 (proposed Q interpretation): paired reference poles O+ (x=0) and O- (x=infinity). Both are ordinary points of the compactification, not a physical cosmological identification. A pole is not an ordinary finite coordinate in both charts.
- A04 (established construction): one-point compactification R^n union {infinity} is S^n. Embed with u(x)=(2ax/(a²+||x||²),(||x||²-a²)/(a²+||x||²)). u(0)=(0,-1); u(infinity)=(0,+1). u(J_a x)=-u(x); inversion is extended to swap poles. Inverse x=a u_spatial/(1-u_last) away from north pole. No extra independent spatial dimension is introduced. An oriented radial direction is lost at the compactified point itself; retain approach direction/tangent as separate data if needed.
- A05 (established): chordal squared distance ||u(x)-u(y)||²=4a²||x-y||²/[(a²+||x||²)(a²+||y||²)]. Round sphere metric ds²=4a²||dx||²/(a²+||x||²)². Antipodal map is isometry of round metric; Euclidean inversion is conformal, not Euclidean isometry. Metric choice changes distances and coherence. Pullback of original Euclidean metric to inverse chart is a^4/||y||^4 I; distinct from round metric, singular at inverse zero.
- A06 (established): absolute squared cross ratio C=d(x,z)^2 d(y,w)^2/[d(x,w)^2 d(y,z)^2] invariant for four distinct finite nonzero points under inversion and compact chordal representation. Not a distance; denominator nonzero. Can compare relational ratios across charts.
- A07 (conditional Q rule): for inherited plane through center, inverse Euclidean normal Delta'=-a² Delta/||r||². Spherical normal coordinates transform by sign reversal in a fixed embedding basis, but not equal Euclidean Delta. Off-center affine plane of dimension k maps to a k-sphere through inversion center (excluding the center in finite chart); in n dimensions a hyperplane n·x=d nonzero maps to sphere centered -a²n/(2d), radius a²/(2|d|), unit n. Do not reset origin plane to arbitrary coordinate zero.
- A08 (counterexample): r(q)=(1+q,0,4q(1-q)), a=1. At q=1/2 original normal maximum is 1, derivative 0; inverse signed normal -4/13 and derivative +48/169. Original max does not transfer to inverse max. Original source and terminal both in inherited plane. Local tangent angles preserved if both directions transported at same point, not arbitrary endpoint-referenced B. Recompute B, Strange Entry, length coherence and curvature in specified metric.
- A09 (proposed engineering rule): record origin pole, chart, a, metric, actual attachment IDs, reference plane/surface, progression kind and exponent, transformation lineage; preserve original evidence and do not combine charts without explicit bridges. Prime progression exponent reversal exact, but prime-gap widths, physical densities and ordinary linear addition not invariant. At poles Euclidean Delta, heading and finite vector arithmetic may be undefined; compact coordinates do not supply a universal direction.

## Assumptions and unresolved hypotheses
Euclidean homogeneous coordinate units; no mixing momentum/time/position without a metric; one-point rather than directional compactification; antipodal reciprocal rather than componentwise inversion; fixed a and common origin, no preferred physical frame. Negative scaling exponent is not negative manifold dimension. No physical law or evidence for negative mass, dark matter alternatives or universal central reference. Generalize only after metric, probability pushforward, spline pole exclusion and source/terminal semantics checked. N02 virtual algebra remains open. S04 and E08 remain open. N03 pole-safe inverse spline, N04 chart/metric transport, N05 measure, N06 comparison staged.

## Repeatable test regimen
Existing E01–E07 suite plus S01–S03 and N01 prior scripts and N01b new exact test in the shared runner. Deterministic seeds and exact rational arithmetic; every push touching Q library/tests/research scripts triggers CI, manual workflow dispatch, weekly scheduled regression (Monday 16:00 UTC). GitHub schedules may be delayed or disabled by platform policy; no guarantee of execution between runs. Report exact commit, run ID, status, assertion counts, timings and peak RSS. Do not substitute passing samples for proofs; maintain negative cases (pole exclusion in finite chart, mismatched scope, noninvariant peak, off-center plane). Future changes: add rotated/translated references, directional compactification comparison, positive/negative sign and unit tests, interval and probability conservation, random seed families with recorded provenance, independent held-out conventional baselines. Benchmark equal information and serialization cost; physical hypotheses require independent observations. No physical claim validated by synthetic checks. Failures block claims of mathematical verification; incomplete/unsupported cases explicitly marked. Preserve historical scripts and results.

N01b executed in-session 2822 exact assertions over 280 fixtures n=1,2,3,4,8,16,32; seed 0x514e3162. Groups {"pole swap":7,"compact poles antipodal":7,"pole chart roundtrip":7,"unit sphere":280,"antipodal inversion":280,"chart roundtrip":280,"pole exchange twice":280,"compact chordal distance":280,"compact metric antipodal invariance":280,"absolute squared cross ratio invariant":280,"prime exponent reversal":280,"paired radial volume scale":280,"spherical normal sign reversal":200,"original maximum inverse not stationary":1,"off-center line maps to circle":80}. Independent standalone Node result pending at creation. The exact counterexample and circle identity are additional controls. No measured physical or real-data results.

Public mathematical background: https://ncatlab.org/nlab/show/one-point+compactification ; https://ncatlab.org/nlab/show/stereographic+projection ; https://www.maths.dur.ac.uk/users/anna.felikson/Geometry/Geometry14-15/outline.pdf (cross ratio).

## Independent Node verification receipt

Code commit fd04270e261c813bd803d0a39acddbfc133ec953; [GitHub Actions run 48223331290](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48223331290), job 148028739423, conclusion success. Node v22.23.5, linux/x64. 58,072 assertions across 10 suites. Summed subprocess elapsed 6579 ms; maximum individual peak RSS 102336 KiB. Single hosted run, includes startup/test overhead, not controlled benchmarking.

| Suite | Assertions | Elapsed ms | Peak RSS KiB |
|---|---:|---:|---:|
| core | 7264 | 674 | 57284 |
| transforms | 7021 | 1050 | 66384 |
| constraints | 4574 | 338 | 63952 |
| geometry | 11696 | 1565 | 102336 |
| succession | 2416 | 199 | 70596 |
| integration | 24 | 66 | 56612 |
| kernel | 13233 | 162 | 57824 |
| spline-research | 4102 | 1603 | 101420 |
| inverse-n01 | 4920 | 453 | 64436 |
| inverse-center | 2822 | 469 | 63352 |

Synthetic exact checks and software regression only; no physical validation. Weekly schedule configured, scheduled-run completion not yet established.
