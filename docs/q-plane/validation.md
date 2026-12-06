# Q-Plane Math Theory — validation v0.1
Run date: 2026-12-05 Alaska. Base theory: d92b20f09e9f72facd94023beb01f307b6c5087e.

The function in scripts/q-plane-research.mjs was executed in the research session: **22143 individual numeric assertions passed**. These are checks of a chosen mathematical model, not independent proofs. Reproduce with `node scripts/q-plane-research.mjs`; [raw results](results.json).

- endpoints: 162
- peak and amplitude: 162
- noncrossing and derivative sign: 16038
- reverse junction C1: 162
- retained amplitude C1: 162
- retained length C1: 162
- reflected profile: 486
- prime normalized slopes: 1024
- inferred gap identity: 1024
- variable progression junction: 30
- spherical unit norm: 2664
- polar azimuth degeneracy: 1
- coherence bounds: 28
- probability normalization: 28
- undefined zero mass: 1
- undefined nonpositive gap: 1
- repeated gap ambiguity: 1
- fractional reconciliation: 1
- length and reciprocal symmetry: 3
- zero amplitude length: 3

## Directional reconstruction benchmark

32 nodes, fixed interval [0,1], same endpoints, piecewise-linear scalar angle reconstruction, 4096 interior midpoint evaluation samples, four analytic signals, 64 shuffled-gap controls preserving the prime gap multiset. Seed 0x517ab123. Lower RMSE (radians) is better.

| Signal | Prime | Uniform | Shuffled mean | Shuffled range |
|---|---:|---:|---:|---:|
| smooth | 0.005343 | 0.002645 | 0.008717 | 0.003979–0.019330 |
| chirp | 0.348777 | 0.077523 | 0.167770 | 0.086989–0.335655 |
| localized | 0.232152 | 0.106925 | 0.136387 | 0.054457–0.284976 |
| multiscale | 0.124523 | 0.052519 | 0.096318 | 0.049557–0.129474 |

Prime loses to uniform in 4/4 cases and beats mean shuffled in 1/4. No general advantage shown. Retain uniform and irregular baselines. This is a synthetic benchmark with selected signals, not a representative statistical sample or physical experiment.

## Probability exercise

Fixed illustrative categorical truth [0.08,0.17,0.31,0.29,0.15], 20,000 seeded pseudorandom outcomes, candidate gaps [2,4,6,8,14], effective gap 7.4 and selectivity 2. Lower scores better.

| Model | Multiclass Brier | Log loss |
|---|---:|---:|
| Coherence | 0.764319 | 1.514581 |
| Uniform | 0.800000 | 1.609438 |
| Generating distribution (oracle) | 0.761951 | 1.509254 |

The synthetic truth is chosen for illustration, not independent empirical calibration. Heuristic scores are not the Born rule. Repeated prime gaps cannot uniquely identify attachment positions. Zero total mass and nonpositive gaps are undefined. The stable prime coherence form is 2 min(g*,g)/(g*+g).

## Limits and next experiments

Assertions check endpoint/peak identities, sampled non-crossing, scalar junction continuity, prime-gap normalization, spherical unit directions, fractional interpolation, arc length, and probability bounds. They do not establish arbitrary spatial boundary curves, torsion, closure of Q-arithmetic, uniqueness, or mathematical novelty. No nuclear reaction simulation or particle trajectory experiment was conducted. Next: preregister broader synthetic signal families; compare adaptive and uniform grids, alternative weighting and interpolation, independent probability calibration and spatial geometry. Do not assume prime spacing is beneficial.
