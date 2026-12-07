# RAAN-0008G — Utility culling × retroactive repopulation

Date: 2026-12-06 (Alaska). Executed after [0008F](experiment-0008f.md), research checkpoint b02a4218aeb54c8157c25e14339c34b22b3e958c. Extends isolated [0006](experiment-0006.md), [0007D](experiment-0007d.md) and [0007E](experiment-0007e.md). Research-only, no LCI runtime changes.

## Design

Same 49-concept 7×7 local and coupled torus, four supplied coordinates, four relation IDs, five seeds [103,211,307,419,523], 140/28/28 disjoint train/validation/test source-relation pairs, 112 held-out-first-edge path probes to depth 16, A/B/A task schedule, 300 full-batch Adam steps per phase, learning rate 0.015, FP64. Ordinary tanh MLP and continuous free-running traversal, no snapping or other previous mechanisms. Eleven active hidden units (147 trainable active weights) and fifteen stored candidate slots (199 bank weights). Dense11 (147 stored) and dense15 (199 stored) controls have no edits; dense15 uses its own width-dependent initialization scale. Dense11 and every editing treatment share identical initial active weights for each seed. All active parameters update; dormant slots are not evaluated during normal training.

Cross three deletion criteria (random, lowest mean squared hidden activation, minimum exact training-loss ablation delta) with two restoration policies (cold-only, validation-gated historical weights). Add two utility-removal variants that can reject the entire edit, one cold and one warm. Ten modes × two fixtures × five seeds = 100 new training runs. Four edit attempts per phase at steps 60/120/180/240. Forced modes commit all twelve; gated modes can reject. The same exact ablation diagnostic is computed even for random and amplitude controls, counted as maintenance. A positive ablation delta means deleting the contribution increases loss. Utility chooses the smallest delta, not necessarily a beneficial deletion.

After a chosen drop, rank the four previously dormant candidate slots (immediate re-add of dropped slot excluded) by sum of squared output gradients at zero output weights divided by candidate mean squared activation plus 1e-12, using initial cold input features and training residual of the remaining model. All treatments share this growth rule; selected slots can diverge because histories differ. Cold restoration uses initial input weights/bias and zero output coefficients, fresh Adam moments and per-parameter ages.

Archive stores the removed node's 13 FP64 weights keyed by supplied task identity and slot ID. It is updated only when the structural edit commits. Same-key record overwritten; cap 30 records. For an available historical candidate, compare validation MSE of warm weights against the cold alternative; use warm only if better by more than 1e-12. Optimizer always resets; no stale momentum restoration. The separate whole-edit gate compares selected replacement with the pre-edit active model and accepts only if validation MSE decreases by more than 1e-12. If rejected, restore both slots' exact weights, moments, ages and active list; verify unchanged archive entry and recovered validation loss. Immediate loss gates do not guarantee future learning utility. This uses task labels for archive lookup and repeated validation for edit selection, not unsupervised context recognition or independent validation for final model selection. Test data never choose edits.

## Return-A association results

Five-seed means. Early A = validation MSE after step 60 of third phase (after any edit); forget A = old task A held-out MSE at end of phase B. Low forget A alone is not evidence of good B learning. Active/bank columns count raw trainable weight slots, not measured process memory.

| Fixture | Mode | Active/bank weights | Test MSE | One hop | Eight hops | Sixteen hops | Early A | Forget A |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| local | dense11 | 147/147 | 0.004420 | 100.00% | 92.68% | 76.25% | 0.030881 | 0.363320 |
| local | dense15 | 199/199 | 0.002656 | 100.00% | 96.07% | 87.14% | 0.023894 | 0.369914 |
| local | random_cold | 147/199 | 0.015402 | 100.00% | 50.00% | 25.71% | 0.338724 | 0.322934 |
| local | random_warm | 147/199 | 0.017949 | 97.86% | 44.29% | 21.07% | 0.316239 | 0.321495 |
| local | amplitude_cold | 147/199 | 0.010131 | 97.86% | 78.57% | 54.82% | 0.162017 | 0.345576 |
| local | amplitude_warm | 147/199 | 0.011168 | 100.00% | 78.93% | 57.68% | 0.179846 | 0.347454 |
| local | utility_cold | 147/199 | 0.009180 | 99.29% | 73.04% | 46.25% | 0.148252 | 0.359499 |
| local | utility_warm | 147/199 | 0.009447 | 100.00% | 73.39% | 44.82% | 0.149108 | 0.359820 |
| local | utility_gated_cold | 147/199 | 0.007553 | 100.00% | 81.43% | 56.25% | 0.036355 | 0.362218 |
| local | utility_gated_warm | 147/199 | 0.007553 | 100.00% | 81.43% | 56.25% | 0.036355 | 0.362218 |
| coupled | dense11 | 147/147 | 0.181957 | 37.14% | 2.68% | 2.32% | 0.262912 | 0.873130 |
| coupled | dense15 | 199/199 | 0.093186 | 66.43% | 3.04% | 2.50% | 0.207496 | 0.901659 |
| coupled | random_cold | 147/199 | 0.203767 | 30.71% | 1.79% | 1.07% | 0.464361 | 0.728659 |
| coupled | random_warm | 147/199 | 0.215075 | 30.00% | 1.79% | 2.32% | 0.463355 | 0.746614 |
| coupled | amplitude_cold | 147/199 | 0.206635 | 32.14% | 2.50% | 1.07% | 0.363863 | 0.831367 |
| coupled | amplitude_warm | 147/199 | 0.211488 | 30.71% | 2.32% | 1.96% | 0.389821 | 0.824707 |
| coupled | utility_cold | 147/199 | 0.212486 | 35.71% | 1.96% | 1.79% | 0.352279 | 0.801171 |
| coupled | utility_warm | 147/199 | 0.195821 | 37.86% | 1.61% | 1.79% | 0.379885 | 0.785556 |
| coupled | utility_gated_cold | 147/199 | 0.150438 | 45.71% | 2.14% | 3.21% | 0.234776 | 0.848353 |
| coupled | utility_gated_warm | 147/199 | 0.150438 | 45.71% | 2.14% | 3.21% | 0.234776 | 0.848353 |

Local: dense11 and dense15 outperform all replacement modes in mean path-8 and path-16. Utility cold beats random cold by 23.04 pp at eight hops (4/5 paired wins) and lower MSE in 4/5. Utility warm beats random warm by 29.11 pp (5/5) and lower MSE in all five. Amplitude cold/warm have higher mean path-8 than utility cold/warm despite utility's lower mean MSE; utility does not reliably beat amplitude. Warm utility changes local mean path-8 from 73.04% to 73.39%, with lower MSE in only 1/5 paired seeds. Random warm increases MSE in every local and coupled seed. Amplitude warm yields only small local path gains and worse mean MSE.

Whole-edit gate improves utility cold local path-8 by 8.39 pp (4/5 wins), improves utility warm by 8.04 pp (4/5), and improves mean early-A validation MSE substantially. Nonetheless gated utility loses local final MSE and path-8 to dense11 in all five seeds. Gated warm and gated cold give identical per-seed endpoint metrics in both fixtures; no warm restoration passes and commits under whole-edit gating. Do not attribute this improvement to the archive.

Coupled: utility warm improves final MSE relative to utility cold in 4/5 seeds, mean 0.212486→0.195821, but not deep traversal. Gated utility mean MSE 0.150438 vs dense11 0.181957 (only 2/5 paired MSE wins), with poor path-8. Dense15 lowers coupled one-hop error more strongly (MSE 0.093186, accuracy 66.43%) but deep accuracy remains near 1/49 illustrative uniform guess probability (not measured random baseline). No reliable deep coupled solution.

## Factorial effects

Difference-in-differences = (utility warm − utility cold) − (control warm − control cold). Negative MSE, positive accuracy favor complementarity. Combined beats both = utility warm strictly better than utility cold and control warm within paired seed. Descriptive only.

| Fixture | Removal control | Archive effect on utility MSE | MSE interaction | Archive effect on utility path-8 | Path-8 interaction | MSE beats both | Path-8 beats both |
|---|---|---:|---:|---:|---:|---:|---:|
| local | random | 0.000267 | -0.002280 | 0.36 pp | 6.07 pp | 1/5 | 2/5 |
| local | amplitude | 0.000267 | -0.000771 | 0.36 pp | -0.00 pp | 0/5 | 1/5 |
| coupled | random | -0.016665 | -0.027973 | -0.36 pp | -0.36 pp | 2/5 | 1/5 |
| coupled | amplitude | -0.016665 | -0.021518 | -0.36 pp | -0.18 pp | 3/5 | 0/5 |

Utility/archive interaction reduces coupled MSE relative to random/amplitude controls, but no robust endpoint benefit. Local improvements against random partly reflect random warm failure. Retain all negative results. This tests cold-feature selection with optional restoration, not archive-first candidate search. Future experiments may score historical candidates directly, compare contextual fit and complementary contribution, and gate on post-adaptation performance rather than immediate validation alone. Preserve stable identities if implementing true node allocation/deallocation.

## Lifecycle and resource accounting

Five-seed counts of committed/rejected proposals and historical restoration offers/commits. Return-A warm = commits of restored weights during third phase. Archive payload is final mean numeric bytes (104 bytes per record). Maintenance counts active-node evaluations for deletion diagnostics, post-drop growth scoring, validation comparisons and rollback verification; candidate features and ablation coordinate arithmetic counted separately in raw records.

| Fixture | Mode | Commit/reject | Historical offers | Warm commits | Return-A warm | Archive bytes | Maintenance hidden evals/run |
|---|---|---:|---:|---:|---:|---:|---:|
| local | random_cold | 60/0 | 0 | 0 | 0 | 0.0 | 42672.0 |
| local | random_warm | 60/0 | 19 | 1 | 0 | 1144.0 | 43842.4 |
| local | amplitude_cold | 60/0 | 0 | 0 | 0 | 0.0 | 42672.0 |
| local | amplitude_warm | 60/0 | 31 | 5 | 2 | 936.0 | 44581.6 |
| local | utility_cold | 60/0 | 0 | 0 | 0 | 0.0 | 42672.0 |
| local | utility_warm | 60/0 | 33 | 8 | 6 | 811.2 | 44704.8 |
| local | utility_gated_cold | 2/58 | 0 | 0 | 0 | 0.0 | 46244.8 |
| local | utility_gated_warm | 2/58 | 3 | 0 | 0 | 41.6 | 46429.6 |
| coupled | random_cold | 60/0 | 0 | 0 | 0 | 0.0 | 42672.0 |
| coupled | random_warm | 60/0 | 19 | 2 | 0 | 1081.6 | 43842.4 |
| coupled | amplitude_cold | 60/0 | 0 | 0 | 0 | 0.0 | 42672.0 |
| coupled | amplitude_warm | 60/0 | 29 | 7 | 4 | 977.6 | 44458.4 |
| coupled | utility_cold | 60/0 | 0 | 0 | 0 | 0.0 | 42672.0 |
| coupled | utility_warm | 60/0 | 31 | 17 | 9 | 790.4 | 44581.6 |
| coupled | utility_gated_cold | 3/57 | 0 | 0 | 0 | 0.0 | 46183.2 |
| coupled | utility_gated_warm | 3/57 | 2 | 0 | 0 | 62.4 | 46306.4 |

Across all 100 models: 960 edit attempts, 730 commits, 230 exact rollbacks; forced modes account for 720 commits. Whole-edit gated modes commit 10 of 240 proposals (4.17%); 230 rejected (95.83%). Across warm modes, 167 historical offers, 40 committed warm restorations (23.95%), including zero in whole-edit gated modes. The remaining warm candidates are rejected vs cold or by whole-edit validation. These low acceptance counts support conservative structural editing in this fixture, not a claim that archived knowledge has no utility.

All 11-active treatments perform 1,386,000 training hidden evaluations/run and 132 dense weight products per normal hop. Each edit separately probes 4×140=560 dormant features and computes 11×140×4=6160 ablation coordinate terms, plus maintenance passes. The 15-slot bank stores 199 FP64 values (1592 bytes) vs dense11 147 values (1176 bytes); archive adds a variable number of 104-byte records. The immutable initial bank, full optimizer buffers, key/slot metadata, temporary transaction snapshots and actual JS allocation overhead are additional. The bank is not true freed memory; inactive slots are logically dormant. No equal-compute, equal-total-storage or measured speed claim. Dense15 is the same bank weight count but trains and evaluates all fifteen.

## Verification and reproducibility

100 new models, 90,000 optimizer steps. Both dense11 baselines exactly replay aggregate 0008F metrics. Initial and final all-parameter numerical gradient checks pass, maximum errors 2.365982e-11 and 2.767295e-10. Verified disjoint splits, finite weights/metrics, constant active budget, archive cap, edit cadence, fresh optimizer on warm restoration and exact rollback of all rejected edits. Raw records preserve per-seed final bank weights, active list, optimizer ages, archive weights, edit events and metrics, not resumable full optimizer checkpoints.

`node scripts/raan/experiment-0008g.mjs > raan-0008g-rerun.json`

- [Executable source](../../scripts/raan/experiment-0008g.mjs)
- [Summary, factorial effects, paired comparisons and raw manifest](experiment-0008g-results.json)
- [Local raw records](experiment-0008g-runs-local.json)
- [Coupled raw records](experiment-0008g-runs-coupled.json)

Limitations: execution in available JavaScript runtime, standalone Node and owner hardware not verified. Fixed 15-slot bank and supplied task ID; no true node lifecycle, automatic context recognition, independent semantic confirmation, measured RSS/throughput, or equal compute/total memory. Fixed edit schedule, validation tolerance and candidate ranking are design decisions. Five seeds and reused synthetic splits; no statistical significance claim.

Next: [0008H](staged-interaction-testing-programme.md) context recognition × adaptive hysteresis, compare fixed/immediate/adaptive switching across independently generated persistent and rapid contexts and matched recognition controls. Then selected combinations and independent confirmation in 0009; do not promote all mechanisms by default.
