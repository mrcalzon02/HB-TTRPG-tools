# N04 — dual-center metrics, transported arithmetic and differential structure

Base cadd3bd1b60ff8cd98cd2fc06838b6dd9dc24aca. Continuation of N01–N03. Abstract conventional mathematics applied to the proposed Q referentials. No physical inverse universe, novel gravitational law, or negative manifold dimensionality established.

## A16 — three metrics must remain distinct

For center-relative nonzero x in R^n, A=a²>0, r=x·x, J(x)=-Ax/r. Use explicit compact infinity pole; J swaps 0 and infinity. Coordinates have homogeneous units; a has same units; scope declares frame, unit, dimension, scale and id. Original Euclidean metric and inverse chart Euclidean metric are distinct. The original metric in inverse chart y is g_orig(y)=A²/||y||^4 I, derived from J's conformal derivative. It represents the same original flat geometry, not a curved physical space. Exact finite distance d_orig(y,z)=||J(y)-J(z)||, extending to inverse infinity as the original zero. Inverse zero excluded because it represents original infinity. Round unit sphere metric in ordinary or inverse coordinates is g_round=4A/(A+||x||²)^2 I, dimensionless. The compact embedding U(x) from N01b has exact chord distance, distinct from intrinsic round geodesic distance 2 asin(chord/2). Antipodal exchange preserves both spherical distances. Do not equate chord distances, arc lengths, or Euclidean distance.

Q length coherence C=endpoint distance/path length must use the same metric for both. Transporting original metric preserves it; changing to inverse Euclidean or round metric need not. The triangle inequality bounds C in [0,1] for positive finite path length. Curves with zero length have undefined ratio. No continuous arc-length integration or full coherence API implemented. Q Delta remains source/plane-dependent; metric and origin plane must travel with the evidence. Coordinate inversion is not a universal metric replacement.

## A17 — transported arithmetic is conjugation, not new arithmetic

Let D=(R^n plus infinity) minus {inverse zero}; J maps original finite vectors bijectively to D. Define y ⊕ z=J(J(y)+J(z)), y ⊖ z analogously, t ⊙ y=J(t J(y)). The inverse infinity pole is additive zero in D. Cancellation returns the pole, not a numeric infinite vector or a failure. Inverse zero is excluded from the operations. Since J is involutive, all real vector-space identities follow by applying J to each side; no novel field or dimension follows. For n=1, a=1, finite nonzero inputs y,z with y+z≠0, y⊕z=yz/(y+z), and y+z=0 returns infinity. Scalar t≠0 gives t⊙y=y/t; t=0 gives infinity. For dimensionless scalar arithmetic only, transport ordinary multiplication similarly: y⊗z=-yz (a=1), with inverse infinity as zero, -1 as multiplicative identity, ordinary field laws inherited. No transported multiplication implemented. Do not use componentwise product as universal vector multiplication or silently apply it to dimensional quantities. Distinguish transported addition from ordinary coordinate addition and earlier formal graded dimension addition. In ordinary inverse-chart Euclidean geometry these algebra operations are not translations or linear scalings.

## A18 — differential transport and Q headings

For a twice differentiable source x(q), v=x', w=x'', b=x·v, b'=v·v+x·w, r=x·x>0:
J'=-A(v/r-2xb/r²)
J''=-A(w/r-4vb/r²-2xb'/r²+8xb²/r³).
At a point DJ=-A/r(I-2uu^T) with u=x/||x||; inner products of local transported tangents scale by (A/r)². Thus local angles between nonzero tangent vectors survive (conformality); comparing vectors attached to different points by untransported coordinate components need not. Q Strange Entry and B need tangent and reference transport at the same location; no universal preservation of endpoint-referenced angle. Inverse-map jet evaluated twice recovers x,v,w exactly. Squared Euclidean curvature k²=(||v||²||w||²-(v·w)²)/||v||^6 for nonzero v. It is not invariant under inversion when the Euclidean metric is imposed anew. Example x(q)=(q,1), a=1, at q=0, y=(0,-1), y'=(-1,0), y''=(0,2), k² changes 0 to 4. Line maps to circle; original pullback metric remains flat, covariant curvature remains original. This is not new physical bending. A remote heading counterexample: equal source tangents (1,0) at x=(1,0) and x=(0,1) map to opposite vectors. A local conformal angle is not a global transported heading. At pole Euclidean jet undefined; compact derivative is a separate regular representation (N07). No Christoffel or Riemann curvature solver implemented.

## API and assumptions

Experimental tools/q-plane/dual-metrics.mjs: exchange(scope,p), distances(scope,p,q,chart), combine(scope,op,p,q), curveJet(scope,p,v,w). Scope exactly {id,frame,unit,dimension,scale}, dimension 1..32, rational strings <=96 input characters, positive scale, common Euclidean coordinate units, implicit declared origin in frame; explicit null point denotes infinity. All outputs exact reduced rational strings or null for undefined distances/curvature; statuses distinguish invalid, undefined, unsupported. compactChordSquared is exact, round geodesic supplied as a formula not rounded angle. Output rational strings may exceed input limit; unrestricted closure under serialized calls not guaranteed. No authentication, origin/plane identity registry, cross-frame automatic conversion, general curvilinear calculus, continuous integration, physical model or global resource guarantee. Existing APIs and stable index unchanged.

## Verification

5282 exact in-session assertions across 350 seeded randomized fixtures, dimensions 1,2,3,4,8,16,32 and explicit analytic controls. Seed 0x514e3034; {"pole pair":7,"inverse zero is excluded from addition":7,"pole metric distinction":7,"original metric preserved exactly":350,"dual Euclidean distances exchanged":350,"compact distance invariant":350,"transported addition homomorphism":350,"transported addition associative":350,"transported additive identity":350,"transported cancellation at infinity":350,"transported scaling":350,"transported distributivity":350,"second order chain rule involution":350,"inverse speed conformal factor":350,"pullback speed invariant":350,"local tangent inner product covariant":350,"round speed invariant":350,"curvature recovered":350,"line to circle jet":1,"curvature not invariant in Euclidean chart":1,"pole jet undefined":1,"stationary curvature undefined":1,"remote equal headings can reverse":1,"scalar harmonic addition":1,"zero scalar maps to identity":1,"invalid dimension":1,"bad scale":1,"unsupported chart":1,"quadratic source acceleration":1}. Checks paired distances, original-metric preservation, spherical invariance, additive identity/cancellation/associativity, scalar distributivity, exact second-order roundtrip, conformal inner products, pullback and round speed, curvature noninvariance and analytic line/curve jet. Roundtrip tests are consistency checks, not independent proof of every derivative; analytic controls and displayed differentiation give separate evidence. No standalone Node result yet; added to weekly/manual/push suite. Next N05: change of variables, probability conservation and singular measures. N06 integration, N07 pole direction; E08 and S04 remain open. No new foundational theorem exclusive to Q demonstrated.

## Independent Node verification receipt

[Run 48224816706](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48224816706), job 148033767312, code commit 575136a1068c07eb1dfcaef31e87384543c204de, conclusion success. Node v22.23.5, linux/x64. 83,756 assertions across 13 standalone suites; summed subprocess elapsed 6679 ms, maximum individual RSS 103140 KiB.

| Suite | Assertions | Elapsed ms | Peak RSS KiB |
|---|---:|---:|---:|
| core | 7264 | 501 | 59184 |
| transforms | 7021 | 761 | 69356 |
| constraints | 4574 | 256 | 60696 |
| geometry | 11696 | 1220 | 96956 |
| succession | 2416 | 142 | 70588 |
| integration | 24 | 51 | 56564 |
| kernel | 13233 | 115 | 57448 |
| spline-research | 4102 | 1247 | 103140 |
| inverse-n01 | 4920 | 336 | 63952 |
| inverse-center | 2822 | 343 | 63268 |
| inverse-n02 | 13004 | 122 | 58364 |
| inverse-n03 | 7398 | 453 | 73700 |
| inverse-n04 | 5282 | 1132 | 75040 |

Single hosted run including startup and test overhead, no controlled performance or physical validation. N05 introduced separately.
