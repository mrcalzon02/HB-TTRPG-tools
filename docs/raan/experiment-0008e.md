# RAAN-0008E — Reverse traversal × cross-match/refeed

Date: 2026-12-06 (Alaska). Executed staged interaction experiment, after [0008D](experiment-0008d.md) (research checkpoint 1024a74c21609b2493d0930b742a7f9f26b583fd). Extends isolated [0007C](experiment-0007c.md) reverse proposal and candidate replay. No LCI runtime changes.

## Design and controls

For local and coupled 7×7 torus, freeze ten standard11 identity-frame forward heads F (five seeds each) from 0008D. Reproduce all ten return-A held-out forward MSE values exactly. Train independent 147-weight backward head B on reversed 140 training edges, same A/B/A schedule, 300 full-batch Adam steps per phase, 28 validation and 28 held-out edges. Backward input = destination coordinates with original relation ID; target = source coordinates. F is not retrained. Reverse paths start on the reversal of a held-out edge, then extend backward with independently drawn relation IDs (112 paths of length 16, prefix lengths 2/4/8/16); one-hop metrics use the 28 held-out edges. This differs from 0008D forward-path construction. Exact inverse IDs generate bijective truth and the supplied-inverse control; the learned inverse head sees the original IDs. Supplied-inverse control may have trained on inverse counterpart: 84/140 local and 98/140 coupled test edges across seeds.

Cross eight inference modes with two proposals (control: F(y,inverse-r), learned: B(y,r)), plus exhaustive forward-only replay. Let p be the proposal and y the observed destination. Direct emits continuous p. Snap emits nearest known coordinate. Replay4 picks minimum squared forward residual ||F(c,r)-y||² over nearest four candidates to p. Cross4 ranks the same four by 0.5||c-p||² + 0.5||F(c,r)-y||². Refeed updates p twice by p ← p − 0.2 ∇_p(0.5||F(p,r)-y||²); the gradient is computed analytically through the frozen head, and weights do not change. Refeed can stand alone or precede snap/replay/cross. All discrete modes return known codebook coordinates, so they must be compared with snapped controls; direct/continuous refeed do not snap. No validation or test tuning of fixed step size, step count or score mixture. Exhaustive replay ranks all 49 codebook entries by forward residual only; it does not apply a backward prior.

Compute accounting: one forward or backward head is 147 weights, 132 dense products per call, excluding nonlinearities/additions. Learned proposals retain both heads (294 weights = 2352 raw FP64 bytes, versus one 1176-byte head). Refeed uses two forward-plus-input-Jacobian calls, not equivalent to two forward-only calls. Candidate forward outputs F(c,r) are cached (196 vectors, 784 FP64 values = 6272 raw bytes plus container overhead); forward score counts below express hypothetical uncached calls, not measured runtime. All candidates require distance/rank work; even the direct-mode harness computes shortlist coverage for analysis. Codebook storage and cache cost are shared requirements of the comparisons, not free learned knowledge.

## Bijective return-A results

Five-seed mean endpoint accuracy. Proposals, Jacobian and candidate columns indicate per-hop logical costs. For candidate scores cached implementation needs distances rather than new model calls.

| Fixture | Method | 1 hop | 2 hops | 4 hops | 8 hops | 16 hops | Proposal calls | F+Jacobian calls | Candidate scores |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| local | control_direct | 100.00% | 100.00% | 99.11% | 92.50% | 75.89% | 1 | 0 | 0 |
| local | control_snap | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 0 | 0 |
| local | control_replay4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 0 | 4 |
| local | control_cross4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 0 | 4 |
| local | control_refeed | 100.00% | 100.00% | 100.00% | 98.93% | 96.43% | 1 | 2 | 0 |
| local | control_refeed_snap | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 2 | 0 |
| local | control_refeed_replay4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 2 | 4 |
| local | control_refeed_cross4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 2 | 4 |
| local | learned_direct | 99.29% | 98.57% | 93.57% | 82.50% | 55.71% | 1 | 0 | 0 |
| local | learned_snap | 99.29% | 98.93% | 98.39% | 96.79% | 94.64% | 1 | 0 | 0 |
| local | learned_replay4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 0 | 4 |
| local | learned_cross4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 0 | 4 |
| local | learned_refeed | 100.00% | 99.64% | 97.86% | 94.11% | 74.29% | 1 | 2 | 0 |
| local | learned_refeed_snap | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 2 | 0 |
| local | learned_refeed_replay4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 2 | 4 |
| local | learned_refeed_cross4 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 1 | 2 | 4 |
| local | all49 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 49 |
| coupled | control_direct | 55.00% | 28.39% | 7.50% | 3.39% | 1.43% | 1 | 0 | 0 |
| coupled | control_snap | 55.00% | 35.18% | 19.11% | 5.36% | 3.21% | 1 | 0 | 0 |
| coupled | control_replay4 | 55.00% | 43.04% | 25.71% | 10.71% | 3.39% | 1 | 0 | 4 |
| coupled | control_cross4 | 60.71% | 50.36% | 33.39% | 16.25% | 6.25% | 1 | 0 | 4 |
| coupled | control_refeed | 62.86% | 42.50% | 20.00% | 7.14% | 1.61% | 1 | 2 | 0 |
| coupled | control_refeed_snap | 62.86% | 48.75% | 28.04% | 12.32% | 4.11% | 1 | 2 | 0 |
| coupled | control_refeed_replay4 | 52.14% | 40.18% | 24.82% | 11.25% | 3.57% | 1 | 2 | 4 |
| coupled | control_refeed_cross4 | 60.71% | 51.07% | 35.18% | 16.61% | 6.43% | 1 | 2 | 4 |
| coupled | learned_direct | 34.29% | 15.18% | 5.36% | 1.96% | 2.32% | 1 | 0 | 0 |
| coupled | learned_snap | 34.29% | 23.21% | 13.21% | 4.82% | 2.32% | 1 | 0 | 0 |
| coupled | learned_replay4 | 50.71% | 39.64% | 27.50% | 12.50% | 5.00% | 1 | 0 | 4 |
| coupled | learned_cross4 | 55.00% | 49.11% | 34.46% | 17.68% | 9.64% | 1 | 0 | 4 |
| coupled | learned_refeed | 49.29% | 29.82% | 12.50% | 3.57% | 2.50% | 1 | 2 | 0 |
| coupled | learned_refeed_snap | 49.29% | 39.11% | 24.29% | 13.93% | 6.07% | 1 | 2 | 0 |
| coupled | learned_refeed_replay4 | 52.86% | 42.68% | 29.64% | 14.29% | 5.71% | 1 | 2 | 4 |
| coupled | learned_refeed_cross4 | 57.86% | 47.32% | 34.29% | 15.71% | 7.68% | 1 | 2 | 4 |
| coupled | all49 | 50.00% | 36.25% | 19.82% | 9.29% | 4.46% | 0 | 0 | 49 |

Local learned direct 8/16-hop 82.50/55.71%; continuous refeed 94.11/74.29%; nearest-node snap 96.79/94.64%; learned replay4 and cross4 100/100%. Refeed+snap also 100/100%. Supplied inverse + snap already 100/100%, so the local result is not a superiority claim over known inverse IDs or codebook snapping.

Coupled: learned cross4 17.68%/9.64% at 8/16 hops, versus learned snap 4.82%/2.32%, learned replay4 12.50%/5.00%, all49 9.29%/4.46%. Cross4 beats all49 on eight hops in four seeds (one tie); on 16 hops three wins and two ties. This is a combined prior-plus-forward score versus forward-only exhaustive ranking, not evidence that four candidates are intrinsically better than 49 under an identical score. Refeed before cross4 decreases mean 8/16-hop results to 15.71/7.68%; cross4 beats supplied inverse cross4 at eight hops on average (16.25% control), but no robust solution to coupled deep inference. Reference random endpoint probability 1/49 ≈ 2.04%, not measured random baseline.

### Factorial effects at depth eight

Interaction = (learned treatment − learned baseline) − (control treatment − control baseline). Positive accuracy favors complementarity. Combined beats both = learned treatment > learned baseline and control treatment in paired seed. Descriptive, not significance.

| Fixture | Treatment vs baseline | Control effect | Learned effect | Interaction | Combined beats both |
|---|---|---:|---:|---:|---:|
| local | snap → replay4 | 0.00 pp | 3.21 pp | 3.21 pp | 0/5 |
| local | snap → cross4 | 0.00 pp | 3.21 pp | 3.21 pp | 0/5 |
| local | direct → refeed | 6.43 pp | 11.61 pp | 5.18 pp | 1/5 |
| local | refeed_snap → refeed_replay4 | 0.00 pp | 0.00 pp | 0.00 pp | 0/5 |
| local | replay4 → refeed_replay4 | 0.00 pp | 0.00 pp | 0.00 pp | 0/5 |
| local | cross4 → refeed_cross4 | 0.00 pp | 0.00 pp | 0.00 pp | 0/5 |
| coupled | snap → replay4 | 5.36 pp | 7.68 pp | 2.32 pp | 3/5 |
| coupled | snap → cross4 | 10.89 pp | 12.86 pp | 1.96 pp | 3/5 |
| coupled | direct → refeed | 3.75 pp | 1.61 pp | -2.14 pp | 0/5 |
| coupled | refeed_snap → refeed_replay4 | -1.07 pp | 0.36 pp | 1.43 pp | 2/5 |
| coupled | replay4 → refeed_replay4 | 0.54 pp | 1.79 pp | 1.25 pp | 3/5 |
| coupled | cross4 → refeed_cross4 | 0.36 pp | -1.96 pp | -2.32 pp | 0/5 |

## Many-to-one and unreachable reverse queries

New synthetic 7×7 graph: r0/r1 shift x by ±1, r2 shifts y and collapses x to its lower even coordinate, r3 shifts x and collapses y. Of 196 possible reverse query groups (relation,destination), 112 have one origin, 42 have two, 42 have none. Split complete groups by cardinality: 107 train (136 forward edges), 44 validation, 45 test (24 reachable, including seven two-origin, 21 unreachable), disjoint. Each seed trains fresh forward head F and backward centroid head B for 300 steps on reachable training groups only. No unreachable training examples. Control proposal uses destination coordinates unchanged, not supplied inverse or trained proposal; no known inverse exists for collapse. The codebook is known, not the withheld target edges. Forward mean held-out endpoint accuracy 92.90%.

Set-valued snap/replay/cross retain all four scored shortlist entries for thresholding, not just the best (continuous modes omitted); all49 retains all. Select one threshold per seed/method only on validation, maximizing macro F1 then exactness, then lowest threshold. Empty selection = abstention. Empty/empty F1 = 1. Evaluate on untouched group-disjoint test set. Full known graph oracle yields exact predecessor sets by definition, not a learned comparator.

| Method | Macro F1 | Reachable exact set | Two-origin exact set | Unreachable abstention | Both origins in shortlist |
|---|---:|---:|---:|---:|---:|
| control_snap | 0.46667 | 0.00% | 0.00% | 100.00% | 0.00% |
| control_replay4 | 0.77926 | 50.83% | 0.00% | 96.19% | 0.00% |
| control_cross4 | 0.64815 | 8.33% | 0.00% | 89.52% | 0.00% |
| control_refeed_snap | 0.46667 | 0.00% | 0.00% | 100.00% | 51.43% |
| control_refeed_replay4 | 0.87111 | 71.67% | 20.00% | 93.33% | 51.43% |
| control_refeed_cross4 | 0.82667 | 57.50% | 0.00% | 96.19% | 51.43% |
| learned_snap | 0.71407 | 58.33% | 0.00% | 85.71% | 100.00% |
| learned_replay4 | 0.89037 | 79.17% | 45.71% | 93.33% | 100.00% |
| learned_cross4 | 0.85333 | 68.33% | 11.43% | 99.05% | 100.00% |
| learned_refeed_snap | 0.80000 | 66.67% | 0.00% | 93.33% | 100.00% |
| learned_refeed_replay4 | 0.89037 | 79.17% | 45.71% | 93.33% | 100.00% |
| learned_refeed_cross4 | 0.87407 | 73.33% | 22.86% | 95.24% | 100.00% |
| all49 | 0.89037 | 79.17% | 45.71% | 93.33% | 100.00% |

Learned replay4 matches every per-seed test metric of all49 (macro F1 0.89037, reachable exact 79.17%, two-origin exact 45.71%, unreachable abstention 93.33%). Both true origins appear in all learned top-four shortlists on this fixture. That sharply limits replay candidates without changing the measured outcome; cost is additional trained head and candidate ranking, with no hardware timing claim. Learned replay4 beats learned snap and control replay4 in macro F1 on all five paired seeds, despite negative difference-in-differences (-0.13630, diminishing returns). Refeed before learned replay4 produces identical aggregate metrics; adding refeed is unnecessary here. Cross4 lowers two-origin exactness relative to replay4; prior penalty can suppress a valid alternative. Even with perfect top-four inclusion, correct complete ambiguous set recovery remains below half. Preserve uncertainty and calibrated abstention; do not claim unique recovery of a many-to-one origin.

## Reproduction, decisions and evidence

`node scripts/raan/experiment-0008e.mjs > raan-0008e-rerun.json`

- [Executable source](../../scripts/raan/experiment-0008e.mjs)
- [Summary, seed variability, factorial effects and raw manifest](experiment-0008e-results.json)
- [Local raw records](experiment-0008e-runs-local.json)
- [Coupled raw records](experiment-0008e-runs-coupled.json)
- [Ambiguous raw records, split group IDs and thresholds](experiment-0008e-runs-ambiguous.json)

20 newly trained heads (10 bijective backward, 10 ambiguous forward/backward), 12,000 optimizer steps, ten frozen forward heads reused, 15 seed-fixture records. Exact forward parent replay, group-disjoint split assertions, finite metrics and gradients verified. Max parameter finite-difference discrepancy 2.670875e-11; max refeed input-gradient discrepancy 2.766559e-10. Raw records include final weights and all mode/depth metrics; not complete per-query scores or optimizer checkpoints.

Limitations: experiment executed in available JavaScript runtime, standalone Node and physical runners not verified. No wall-time, peak RSS, equal total storage or equal FLOP measurement; cached and uncached accounting explicitly separate. Same bijective fixture/splits and seeds; new ambiguous synthetic graph, not natural-language or independent confirmation corpus. Fixed hyperparameters are an experimental design choice. No significance claim. Future independent test should vary candidate K and score mixture using validation only, include matched-score exhaustive ranking, learned rejection/cardinality, and unseen graphs.

Next [staged programme](staged-interaction-testing-programme.md): 0008F gradient routing × adaptive gain; retain independent routing, gain, and matched active-budget controls. Do not promote the combined architecture yet.
