# N07 — compact inverse spline jets and directional pole diagnostics

Base c2d616c67e7e359e96416ad5d9af52f06f11a0dd. Fixed center and scale, one declared rational cubic in dimensions 1–32. Conventional one-point compactification, not negative physical dimensionality or a new interaction law.

## A40 — regular compact jet

Let x(q) be center-relative source and q=(t−t0)/T, T>0. A=a², r=x·x. Compact inverse U=(-2ax/(A+r),(A−r)/(A+r)). Denominator positive at all finite x, including x=0. U·U=1; at the pole U=(0,+1). The source can be recovered by x=−a U_spatial/(1+U_last), valid everywhere on this finite-source image. Exact Taylor division through degree three gives physical-time derivatives without evaluating singular Euclidean inverse. Source jet and inverse compact jet each list orders 0,1,2,3 (derivatives, not raw Taylor coefficients). Sphere derivative constraints and source round-speed equality checked. Round metric is not original Euclidean metric. Ordinary inverse y remains undefined at pole.

## A41 — directional germs

At a specified pole time t*, write x(t*+h)=L h^m+O(h^(m+1)), L nonzero, m in {1,2,3} for nonconstant cubic. The source radial approach ray is represented by (−1)^m L on the before side, L after; inverse radial rays have opposite signs. These are nonnormalized oriented rational representatives, not unit vectors or velocity directions. Odd m yields opposite radial sides, even m same radial side; in n>1 this is radial parity, not a topological separation or universal crossing definition. At endpoints only the in-domain side is returned. Identically pole has no leading direction. Compact inverse first nonzero spatial coefficient is −2L/a, last component zero at that order. For m=1 compact tangent is regular, for m≥2 it is stationary; higher-order germ can retain radial information without claiming a velocity heading. The pole coordinate alone cannot determine direction. For Strange Entry or B, retain separately a reference plane/heading, metric, orientation, side and parameterization; this API does not assign universal Q angles.

## A42 — caller diagnostics and limits

inspect(input,q,duration) accepts N03 segment record {id,frame,center,scale,coefficients}, absolute ascending polynomial powers, rational q in [0,1], positive duration, rational strings ≤96 characters. N03 global pole classification and root counts retained; no automatic algebraic root isolation or irrational root evaluation. Source record, elapsed physical time, exact third-order jets, source recovery, separate ordinary-inverse status, regular/stationary heading status and pole germ returned immutably. No infinities, guessed direction, silent rounding or claims of pole-free path based on local sample. Source recovery retains center-relative jet with original center metadata. Fixed center/scale only, not N06d/f dynamic compact jets, uncertain spline inference, full directional blow-up topology, physical pole collision or empirical validation. No stable index changes.

## Verification

4374 exact in-session assertions, 168 seeded planted-root fixtures and 336 regular samples, seed 0x514e3037, dimensions 1,2,3,4,8,16,32. Tests parity, time scaling, compact third derivative, N03 comparison, source recovery, sphere identities, round speed, endpoints and stationary degeneracy. Counts {"pole inspect valid":168,"exact planted pole classification":168,"contact order":168,"radial parity":168,"side rays":168,"physical time leading coefficient":168,"compact leading coefficient":168,"compact pole coordinate":168,"compact tangent stationary iff higher order":168,"pole jet recovered":168,"regular sample":336,"N03 compact agreement":336,"regular jet recovered":336,"sphere norm":336,"sphere first derivative constraint":336,"sphere second derivative constraint":336,"sphere third derivative constraint":336,"round speed invariance":336,"one-sided start contact":1,"analytic compact third jet":1,"one-sided end contact":1,"identically pole no invented direction":1,"invalid duration":1,"out of range progression":1}. Independent hosted run pending; recurring runner extended. Next N07b exact root isolation and batch/event diagnostics, N08 joint uncertainty, S04/E08 open.


### N07 independent verification receipt

[Run 48400098460](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48400098460), job 148647119734, code commit 8a9572c96a868a10033532bce14f1fe3226df2c2: success. Node v22.23.5, 126149 assertions across 21 suites, 8995 ms summed subprocess elapsed, 108384 KiB maximum individual RSS. N07 4374 assertions, 386 ms, 74704 KiB. No controlled performance comparison or physical validation.
