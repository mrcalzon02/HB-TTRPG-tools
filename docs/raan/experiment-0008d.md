# RAAN-0008D — Rotation × reversible coupling

Date: 2026-12-06 (Alaska). Executed staged factorial after [RAAN-0008C](experiment-0008c.md), parent experiment commit `61f5783b2934ab9e0f28e367c1f5887b15de191e`. Prior interventions [0007B](experiment-0007b.md) and [0007C](experiment-0007c.md). Mainline research files only; no LCI runtime changes.

## 1. Design

Reuse the 0008C 49-concept 7×7 torus, four relations, five seeds [103,211,307,419,523], disjoint 140/28/28 training/validation/test source-relation pairs with identical LCG split generator, 112 path probes beginning on a withheld edge, independently sampled 16-relation sequences, A/B/A task schedule and 300 full-batch Adam steps per phase (0.015 learning rate). Evaluate local independent shifts and the coupled bijective teacher whose shift amount depends on the other coordinate. Free-running paths use no intermediate snapping. Known coordinate codebook is only for endpoint decoding and target construction.

Train conventional 11-hidden tanh MLP (147 weights, 132 dense products/hop) and four independent reversible additive coupling stages (152 weights, 128 dense products/hop, 16 hidden activations versus 11). Cross each with identity, relation-conditioned fixed permutation, and fixed orthogonal rotation (exact frame definitions from 0007B). Use matched initialization across frames within architecture, independent seeds across runs; architecture-specific initializations follow prior families, not identical across architectures. All 60 runs newly trained. No exact parent-model replay.

For orthogonal R, a frame-conjugated learned mapping is T_r(x)=R_r^T F_r(R_r x). If F is a composition of additive shears, T^{-1}_r(y)=R_r^T F^{-1}_r(R_r y). Each shear updates half the packed state (x0,x2,x1,x3) with a tanh function of the unchanged half and relation indicators. Inversion subtracts identical subnet outputs in reverse stage order. Orthogonal frame changes preserve vector norm but may alter the correspondence between the coupling partition and the teacher's coordinate dependencies. This is a mechanistic hypothesis, not proven by the observed interaction alone.

Train on forward targets only. Measure reverse predictions from actual held-out target coordinates separately from exact reversal of predicted coordinates. Rotation introduces 32 extra dense frame products per hop and 64 stored matrix values (or fixed generation); permutation indexes 16 metadata entries. These are not equal-compute measurements; optimizer states, backprop tape, decoding and additions are not counted in the product totals.

## 2. Return-A results

Five-seed means. MSE per coordinate; nearest-concept accuracy; reverse from true destination, no supplied inverse relation needed for reversible architecture.

| Fixture | Architecture | Frame | Weights | Weight+frame products/hop | MSE | Fwd 1 | Fwd 8 | Fwd 16 | Rev 1 | Rev 8 | Rev 16 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| local | standard11 | identity | 147 | 132+0 | 0.004420 | 100.00% | 92.68% | 76.25% | — | — | — |
| local | standard11 | permutation | 147 | 132+0 | 0.002384 | 100.00% | 97.32% | 88.04% | — | — | — |
| local | standard11 | rotation | 147 | 132+32 | 0.005432 | 100.00% | 92.68% | 67.14% | — | — | — |
| local | reversible4 | identity | 152 | 128+0 | 0.008312 | 100.00% | 68.57% | 43.21% | 100.00% | 67.32% | 40.54% |
| local | reversible4 | permutation | 152 | 128+0 | 0.141048 | 44.29% | 5.36% | 1.79% | 37.86% | 4.29% | 1.79% |
| local | reversible4 | rotation | 152 | 128+32 | 0.007821 | 100.00% | 69.64% | 36.79% | 100.00% | 65.00% | 33.75% |
| coupled | standard11 | identity | 147 | 132+0 | 0.181957 | 37.14% | 2.68% | 2.32% | — | — | — |
| coupled | standard11 | permutation | 147 | 132+0 | 0.165926 | 46.43% | 1.79% | 1.61% | — | — | — |
| coupled | standard11 | rotation | 147 | 132+32 | 0.189452 | 35.00% | 2.50% | 1.25% | — | — | — |
| coupled | reversible4 | identity | 152 | 128+0 | 0.807568 | 22.86% | 2.32% | 2.14% | 16.43% | 1.61% | 1.07% |
| coupled | reversible4 | permutation | 152 | 128+0 | 0.752072 | 15.71% | 2.14% | 2.68% | 10.71% | 2.32% | 2.50% |
| coupled | reversible4 | rotation | 152 | 128+32 | 0.691332 | 18.57% | 2.50% | 2.14% | 12.14% | 2.50% | 1.96% |

Local fixed permutation benefits the conventional network on average, with path-8 gain +4.64 pp (3/5 paired wins), but harms reversible coupling: MSE increases 0.132736, path-8 falls 63.21 pp and reverse path-8 falls 63.04 pp, unfavorable in every seed. Reversible + rotation improves mean forward path-8 by just 1.07 pp (4/5 seeds, substantial spread) and reduces mean MSE by 0.000491 (3/5), yet reduces path-16 from 43.21% to 36.79% and reverse path-16 from 40.54% to 33.75%. Standard + permutation obtains 97.32% path-8 and 88.04% path-16. Neither combined reversible variant beats both individual comparators on local path-8 in any paired seed.

Coupled tasks: all variants remain near the illustrative 1/49 random endpoint probability at deep traversal (not a measured random predictor). Reversible rotation reduces mean MSE versus reversible identity (0.807568→0.691332) but remains worse than conventional controls; no reliable useful path accuracy. The mathematical inverse does not repair learned mapping errors.

## 3. Interaction

Difference-in-differences = (reversible framed - reversible identity) - (standard framed - standard identity). Negative MSE and positive accuracy effects favor complementarity; descriptive only. "Beats both" compares combined configuration against standard framed and reversible identity within each seed.

| Fixture | Frame | MSE interaction | Path-8 interaction | Path-16 interaction | MSE beats both | Path-8 beats both |
|---|---|---:|---:|---:|---:|---:|
| local | permutation | 0.134772 | -67.86 pp | -53.21 pp | 0/5 | 0/5 |
| local | rotation | -0.001502 | 1.07 pp | 2.68 pp | 0/5 | 0/5 |
| coupled | permutation | -0.039464 | 0.71 pp | 1.25 pp | 0/5 | 1/5 |
| coupled | rotation | -0.123731 | 0.36 pp | 1.07 pp | 0/5 | 1/5 |

Rotation and permutation must not be applied indiscriminately to reversible cores. Preserve identity partition as a comparator; a future partition-aware or learned frame should be independently tested, including cross-block information mixing, stability and matched total storage. No general claim that permutation is harmful or rotation beneficial.

## 4. Reproduction and evidence

`node scripts/raan/experiment-0008d.mjs > raan-0008d-rerun.json`

- [Executable source](../../scripts/raan/experiment-0008d.mjs)
- [Aggregate results, fixture and paired effects](experiment-0008d-results.json)
- [Local raw runs and final weights](experiment-0008d-runs-local.json)
- [Coupled raw runs and final weights](experiment-0008d-runs-coupled.json)

60 models, 54,000 full-batch optimizer steps, all parameter finite-difference checks passed (max discrepancy 2.842221e-11). Frame norm/roundtrip max error 8.881784e-16. All disjoint splits, bijective teachers, finite metrics, parameter count, cadence and predicted-state inversion assertions passed. Local maximum 16-or-shorter-hop reconstruction L2 error across phases and seeds 2.701529e-12; coupled 8.744727e-8. Mathematical inversion is analytically exact in real arithmetic; finite-precision roundtrip error can accumulate. Reversal of true targets remains poor for coupled cases even though model-generated states reverse within numerical tolerance.

Limitations: execution was in the available JavaScript runtime, not standalone Node or owner hardware. Prior split reused, not fresh confirmation; five seeds; synthetic fixed geometry; no learned embeddings, language, measured hardware timing/RSS, equal total bytes/FLOPs, or training-memory savings. Backprop retains an explicit tape. No optimizer checkpoints or significance claims. No product/tangent/nested cosine/topology methods stacked in this pair.

Next: 0008E reverse traversal × cross-match/refeed, isolate direction from replay, evaluate candidate coverage, ambiguity, abstention and computational cost; 0008F–H remain staged.
