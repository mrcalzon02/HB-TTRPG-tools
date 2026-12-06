# Q-Plane v0.3 — Numerical exercise and inverse Maximum Delta hypothesis

Research session: 2026-12-05 Alaska. Executed JavaScript mathematical exercises, not a physical particle model. Prior specification: [v0.3](research-continuation-v0.3.md). The following is the executed aggregate-results record; the complete original exercise script and per-trial results were not archived because the multi-file GitHub operation failed. The inverse exercise below is independently reproducible from its included code.

## 1. Spatial geometry and identifiability

180 fixtures, 39,858 individual assertions across the geometry, inference and probability-grid exercises. These are repeated mathematical checks, not independent physical experiments.

Geometry: x=Lq, y=lambda*f(q)+k*g(q), z=s*A*sin(pi*q), q in [0,1], where f=q²(1−q)²(2q−1), g=q²(1−q)²(q−1/2)². L in {0.5,1,2}; A in {0.1,0.3,1}; lambda in {-4,-1,0,1,4}; k in {0,3}; s=±1. Maximum B error 3.9999992207384594e-10 rad; maximum scaled torsion error 9.115280929444998e-6 (tolerance 5e-4). The checks exercise only a restricted curve family.

Inference: 4000 synthetic cases, seed 0x5130e202 (Mulberry32). Add cubic lateral baseline m0(q³−2q²+q)+m1(q³−q²), slopes independently uniform [-1,1], lambda and k uniform [-4,4], two interior lateral measurements at 0.4 and 0.6 with uniform error ±0.003. Peak heading B=atan(-(m0+m1)/4+lambda/8). Hidden-mode stress adds mu*j(q), mu uniform [-0.5,0.5], j=1600q²(1−q)²(q−1/2)((q−1/2)²−0.01), invisible at the observations but with j'(1/2)=-1.

| Method | In-family RMSE degrees | Coverage | Mean interval width degrees | Hidden-mode RMSE degrees | Hidden-mode coverage |
|---|---:|---:|---:|---:|---:|
| Entry only | 17.2197 | 100% | 72.9856 | 21.7127 | 91.375% |
| Both tangents | 15.3795 | 100% | 51.6383 | 20.5464 | 74.975% |
| Both tangents + two samples | 0.6862 | 100% | 3.2991 | 14.5853 | 6.2% |
| Centered secant (two samples only) | 1.2985 | — | — | 14.5451 | — |

The constrained estimator receives additional endpoint information; this is not an equal-information superiority result. Hidden modes show why narrow intervals do not imply general identifiability.

## 2. Prime-indexed probability-grid exercise

16 bins on [0,1], prime boundaries 0 and first 16 primes divided by 53; compare uniform, mean of eight shuffled-gap controls, adaptive empirical quantile boundaries. 12 replicates per distribution, 2048 design, 2048 training and 4096 independent test samples. Seed 0x51300300 + 100*distribution index + replicate (Mulberry32). Fixed grids do not use design observations; adaptive does. One total smoothing pseudocount distributed by bin width. Report held-out mean negative log density (lower better; may be negative for continuous density).

| Distribution | Prime | Uniform | Shuffled | Adaptive | Prime wins vs uniform |
|---|---:|---:|---:|---:|---:|
| Uniform | 0.003113 | 0.003225 | 0.003219 | 0.003111 | 5/12 |
| Truncated exponential rate 5 | -0.646425 | -0.645740 | -0.643082 | -0.636418 | 7/12 |
| Mean of 4 independent uniforms | -0.500071 | -0.505981 | -0.498627 | -0.431168 | 1/12 |
| Equal mixture U[0.1,0.3], U[0.7,0.9] | -0.779406 | -0.742016 | -0.718219 | -0.527457 | 12/12 |

Prime wins 25/48 paired replicates; no general advantage established. Favorable alignment of boundaries may explain the two-region result. These are illustrative synthetic distributions, not a preregistered physical comparison.

## 3. Owner's inverse-coherence hypothesis

Rather than only deriving coherence from Maximum Delta A, an independently supplied intrinsic geometric coherence estimate C_Delta may constrain A. Keep proximity, directional, environmental, phase and prime-gap descriptors separate. Inverting a score computed from the same assumed curve adds no independent information.

Illustrative uncalibrated monotone candidate: C=1/(1+(A/L)^2), L>0, A>=0. Inverse A=L sqrt((1-C)/C) for 0<C<=1. C=1 is a zero-amplitude limit, not an admissible nonzero same-family Delta. C=0 has no finite inverse. A second candidate C=exp(-(A/L)^2) yields A=L sqrt(-ln(C)). These laws are mathematical choices, not consequences of prime progression or empirical laws.

| C | Rational A/L | Exponential A/L |
|---:|---:|---:|
| 0.95 | 0.229416 | 0.226480 |
| 0.8 | 0.5 | 0.472381 |
| 0.5 | 1 | 0.832555 |
| 0.2 | 2 | 1.268636 |
| 0.05 | 4.358899 | 1.730818 |

For C in [0.75,0.85], the rational candidate gives A/L in [0.420084,0.577350]. Lower C uncertainty can produce broader or unbounded amplitude ranges. Other unknowns may render an inverse multivalued. Retain B, eccentricity, attachment identity and full geometry; A alone does not identify the curve.

Executed 2104 additional checks, max round-trip error 2.220446049250313e-16. Reproduction:

```js
const forward=(A,L)=>1/(1+(A/L)**2);
const inverse=(C,L)=>C>0&&C<=1&&L>0?L*Math.sqrt((1-C)/C):null;
let count=0, previous=Infinity, maxError=0;
function check(ok){if(!ok)throw Error("failed");count++;}
for(let i=1;i<1000;i++){
  const C=i/1000,L=1+(i%7)/4,A=inverse(C,L);
  const err=Math.abs(forward(A,L)-C);
  maxError=Math.max(maxError,err);
  check(err<1e-14);
  check(A/L<previous);previous=A/L;
}
for(const C of [-1,0,1.1,NaN])check(inverse(C,1)===null);
check(inverse(1,1)===0);
const lo=inverse(.85,1),hi=inverse(.75,1);
for(let i=0;i<=100;i++){
  const A=inverse(.75+(.85-.75)*i/100,1);
  check(A>=lo-1e-12&&A<=hi+1e-12);
}
console.log({count,maxError,lo,hi});
```

## 4. Next test criteria

1. Define intrinsic coherence independently of the unknown A, including its scale and uncertainty.
2. Compare alternative invertible and non-invertible laws using unseen abstract curves and matched conventional geometric controls.
3. Evaluate interval coverage under omitted shape modes and conflicting independent constraints; do not count circular round trips as predictive evidence.
4. Determine whether inverse coherence narrows admissible B/eccentricity/curve families without eliminating the true synthetic candidate.
5. Preserve the distinction between Maximum Delta and Critical Delta. The inverse equation supplies a geometric amplitude constraint, not a transition criterion.

All general criteria remain pending. No empirical validation, physical transition law, or general prime advantage is established. Trial functions, fixture choices, and numerical thresholds are editorial research conventions.
