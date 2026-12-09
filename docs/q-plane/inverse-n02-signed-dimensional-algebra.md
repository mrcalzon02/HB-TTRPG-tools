# N02 — signed dimensional algebra, exponent grading and constraint rank

Base fd04270e261c813bd803d0a39acddbfc133ec953. Continuation of [N01](inverse-dimensional-referentials.md) and [paired center](inverse-center-checkpoint.md). Abstract mathematical research, no physical negative dimensions or gravitational law. This checkpoint distinguishes three different meanings of negative contributions; they must not be combined implicitly.

## A10: two-sector bookkeeping (established algebra; proposed Q application)

Represent a dimension signature D=(p,q), p,q nonnegative integers; total t=p+q and signed index s=p-q. The signed projection is not injective: (p+k,q+k) has the same s for every k>=0. Its zero fiber contains every (k,k), not merely (0,0). Retain the pair and actual state/provenance. The formal reduction (max(s,0),max(-s,0)) discards 2 min(p,q) dimensions of bookkeeping; it is not a reversible physical or geometric transformation. Sector swap exchanges p and q, negates s and preserves t.

Direct sum D+E=(p+r,q+s) (here s denotes second count of E). Parity-graded tensor D*E=(pr+qs,ps+qr). Signed index of direct sum adds, signed index of tensor multiplies; total tensor multiplies. Both follow by expansion. Associative, distributive, units (0,0) for addition and (1,0) for tensor. This is the dimension-pair semiring of Z/2-graded vector spaces, not a claim that negative Q coordinates are Grassmann variables or that parity implies negative scaling. Opposite sectors do not annihilate their underlying state.

## A11: exponential grading is a different algebra

For integer weights w with finite nonnegative multiplicities c_w, define Laurent polynomial F(t)=sum_w c_w t^w, t>0 dimensionless. This encodes a finite list of scaling weights, not physical dimensions or probabilities. Direct sum adds coefficients, tensor product convolves them because weights add. Reciprocal chart weight reversal is F(t)->F(1/t). F(1)=total multiplicity; derivative at 1 = sum w c_w is a signed first moment of weights (not general superdimension). Under reflection this moment negates. F(-1)=sum (-1)^w c_w is parity index (formal evaluation valid for finite Laurent polynomial); invariant under reflection, not the same as sign of weight. Tensor obeys product rule for weight moment. Example t*t^-1=1 has grade zero and multiplicity one, whereas t+t^-1 has two independent labeled contributions and total 2 at t=1. This makes cancellation under multiplication distinct from direct sum. Pair p,q can describe weights +/-1 as a restricted case; actual Z/2 parity of +1 and -1 is odd for both. Do not identify the two-sector signed label with weight parity. Scale weights are assigned only after a transformation law is justified (N01 volume response under source dilation, not arbitrary coordinate axes). Duality of vector spaces also does not imply negative ordinary dimension.

## A12: constraints do not equal formal subtraction

For linear equality Cx=b with n=p+q unknowns over rationals, consistency iff rank C=rank [C|b]. If consistent, affine solution dimension n-rank C; if inconsistent no solution, not a negative dimension. A surplus of equations is not negative dimensionality. In paired constraint x_i=y_i for k independently matched positive/negative coordinates, rank k and solution dimension p+q-k. Full pairing leaves max(p,q), not |p-q|. Example (3,3) signed index zero, six free variables with no constraints, three with equality pairing, zero with six independent consistent constraints. Same signed index, different actual freedom. For nonlinear constraints rank is at best local under regularity assumptions, and inequality sets/discrete states need separate treatment. No cancellation of actual information unless an explicit quotient or projection is chosen; quotient must identify which information was removed.

## Verification and assumptions

13004 exact in-session assertions, 1700 randomized fixtures: 1000 pair algebra, 400 integer Laurent grading, 300 planted-rank rectangular matrices with invertible row/column operations and independent rational elimination, plus explicit negative cases. Seed 0x514e3032. {"signed direct sum":1000,"signed tensor":1000,"total tensor":1000,"tensor associativity":1000,"tensor distributivity":1000,"swap involution":1000,"signed cancellation retains raw total":1000,"formal quotient preserves index only":1000,"Laurent reflection":400,"Laurent tensor evaluation":400,"graded tensor reflection":400,"grading multiplicity":400,"grading first moment product rule":400,"grading first moment reflection":400,"parity reflection unchanged":400,"parity product":400,"rank matches planted independent oracle":300,"consistent augmented rank":300,"inconsistent augmented rank":300,"rank nullity identity":300,"paired equality rank":300,"full pairing retains larger sector":300,"zero index not zero space":1,"negative exponent not odd cancellation":1,"reciprocal weights multiply to grade zero":1,"opposite weights direct sum retain two states":1}. Of 300 matrices, 283 had signed index different from nullity; all 300 consistent examples and all 300 planted inconsistent augmented systems were checked. These are synthetic cases, not prevalence estimates. Rank-nullity theorem is the justification; test checks rank against planted oracle and numerical bounds, not a general proof. Arithmetic uses existing shared BigInt rational kernel. No floating tolerance. Provisional sector and integer weight conventions, finite domains, rational linear constraints. Do not apply to physical mass, dark matter, energy or metric signature. No empirical validation, runtime advantage or novel algebra established.

The N02 test joins the same push/manual/weekly verification runner. Keep N01 and spline tests unchanged. Independent Node result pending. Future N03: inverse rational splines, exact exclusion of denominator zeros and failure at poles. N04: metrics and chart transport, N05 probability measure pushforward, N06 integrated comparisons, N07 directional pole limits. S04 and E08 remain open.

Background: Encyclopedia of Mathematics, Super-space https://encyclopediaofmath.org/wiki/Super-space ; nLab, super vector space https://ncatlab.org/nlab/show/super+vector+space ; graded generating-function and rank-nullity formulas derived explicitly above.

## Independent Node verification receipt

[Run 48223821569](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48223821569), job 148030427297, code commit bdaa771bf39d853cfb2b7ee4ed4fcd5e4cc14987, conclusion success. Node v22.23.5, linux/x64. 71,076 assertions across 11 standalone suites; summed subprocess elapsed 5076 ms, maximum individual RSS 104520 KiB.

| Suite | Assertions | Elapsed ms | Peak RSS KiB |
|---|---:|---:|---:|
| core | 7264 | 498 | 57452 |
| transforms | 7021 | 774 | 64636 |
| constraints | 4574 | 264 | 63060 |
| geometry | 11696 | 1235 | 104520 |
| succession | 2416 | 158 | 65648 |
| integration | 24 | 53 | 56724 |
| kernel | 13233 | 124 | 58208 |
| spline-research | 4102 | 1095 | 103716 |
| inverse-n01 | 4920 | 382 | 65612 |
| inverse-center | 2822 | 369 | 64796 |
| inverse-n02 | 13004 | 124 | 58928 |

One hosted run, includes startup/test overhead, no controlled performance or physical validation. N03 introduced separately.
