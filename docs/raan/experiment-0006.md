# RAAN-0006 — Controlled standard neural association baseline and isolated topology/gain campaign

Date: 2026-12-06 (Alaska). Owner directive: investigate each method individually, establish standard neural node associations, seed interventions in consecutive controlled tests, then perform combined tests. Status: executed first controlled tranche. No cumulative stacking of distinct method families in this tranche.

## Fixture and protocol

A conventional 8-input / tanh-hidden / 4-output fully trainable MLP predicts the destination vector of a typed relation on a 6×6 toroidal graph (36 concepts, four fixed sinusoidal coordinates, four relation indicators). Input and output weights and biases of active hidden units train end-to-end by full-batch Adam, learning rate 0.015. There are 12 stored candidate hidden units, normally eight active; standard-6 and standard-12 width controls are included. Parameter count = 13H+4: 108 active values at H=8, 82 at H=6, 160 in the stored H=12 bank. Weights and Adam moments are Float64; 160 raw weights occupy 1,280 bytes, not full runtime memory. Active values are logical count, not actual memory savings.

For each of five seeds (7,19,41,83,131), randomly permute source IDs separately per relation; 112 train, 16 validation, 16 test source–relation pairs disjoint across each seed. Fixed input coordinates are supplied; the test is generalization to withheld edges, not learned embedding discovery. Test 64 length-eight paths at depths 2/4/8, with each path beginning on a held-out edge. End-point nearest-coordinate decoding, free-running intermediate neural outputs. Train 300 full-batch steps each on A, B, A (B exchanges horizontal and vertical relation labels; no context label in ordinary inputs). Same initialization, splits, optimizer and schedule for each method in a seed. Archive lookup is supplied current task identity. Test evaluations never determine weights, routing, pruning, or restoration. The same test set is reused at declared checkpoints for reporting.

## Consecutive isolation protocol

Baseline series: standard 8 active units; fixed 6 and 12 as width controls. Each intervention starts again from the same seed initialization and runs the same A/B/A schedule. This is intentionally not cumulative.

- Gradient routing: update only four of eight hidden-node parameter groups per step (incoming/outgoing and bias); select uniformly random groups or highest squared gradient norm; output biases always update; per-parameter Adam clocks advance only on update. Gradients computed for all active nodes, so this is selective learning, not cheaper backpropagation.
- Amplitude decay or magnification: estimate EMA of activation energy, normalize RMS by active-node mean. Decay-only gain target clamp(relative RMS,0.6,1), magnification-only clamp(relative RMS,1,1.5); smooth 0.8 old + 0.2 target every 10 steps. Gains multiply output and affect actual training derivatives; frozen at evaluation. No culling/regrowth combined.
- Static culling: at steps 120 and 240 in phase A only, remove one node by lowest activation energy or smallest exact training loss ablation. No regrowth. Negative-only alternative declines removal unless exact training loss decreases. Compare fixed six-active control, not only eight-active baseline. Culling deactivates nodes and resets stored weights; it does not free allocated bank storage.
- Dynamic retopologization: four swaps per phase, exact minimum loss-delta removal, then either random growth or candidate selection by normalized squared gradient of a zero-output candidate's initial feature. Each variant retains eight active nodes. Candidate hidden parameters come from the same initial bank; newly grown output coefficients start at zero and learn. Candidate probes count separately; neither random nor gradient version is a full arbitrary graph-rewiring engine.
- Retroactive repopulation: compare with same cold gradient regrowth; archive task-keyed incoming/outgoing node weights on removal, up to 24 records. On reactivation, restore only if validation loss improves compared with zero-output cold initialization; otherwise reset. Optimizer state reset. No change to candidate ranking. This is a matched extension, not an independent baseline-free improvement.

## Measured results

Means across five seeds. MSE is per coordinate on held-out edges; accuracy is nearest correct concept. Return A means after the third phase. Path-8 accuracy is free-running held-out-first-edge sequence endpoint accuracy, not independent eight-hop relationship discovery.

| Method | Final active | A MSE | B MSE | Return A MSE | A accuracy | B accuracy | Return A accuracy | Return A path-8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| standard8 | 8.0 | 0.04276 | 0.01850 | 0.02877 | 83.75% | 100.00% | 93.75% | 48.13% |
| standard12 | 12.0 | 0.00595 | 0.00609 | 0.00594 | 100.00% | 100.00% | 100.00% | 93.13% |
| standard6 | 6.0 | 0.12951 | 0.11101 | 0.09698 | 61.25% | 56.25% | 63.75% | 11.88% |
| random_gradient_mask | 8.0 | 0.12713 | 0.08667 | 0.05280 | 53.75% | 68.75% | 85.00% | 20.00% |
| preferential_gradient_mask | 8.0 | 0.10050 | 0.06108 | 0.04533 | 67.50% | 77.50% | 88.75% | 24.69% |
| amplitude_decay | 8.0 | 0.04429 | 0.02643 | 0.02976 | 80.00% | 96.25% | 93.75% | 41.25% |
| amplitude_magnification | 8.0 | 0.03471 | 0.02934 | 0.02932 | 88.75% | 93.75% | 92.50% | 43.13% |
| static_amplitude_cull | 6.0 | 0.14573 | 0.07299 | 0.13177 | 45.00% | 72.50% | 38.75% | 7.81% |
| static_utility_cull | 6.0 | 0.13482 | 0.09914 | 0.12950 | 52.50% | 52.50% | 36.25% | 7.81% |
| negative_only_cull | 8.0 | 0.04276 | 0.01850 | 0.02877 | 83.75% | 100.00% | 93.75% | 48.13% |
| random_regrowth | 8.0 | 0.07112 | 0.03648 | 0.04885 | 75.00% | 95.00% | 90.00% | 26.88% |
| gradient_regrowth | 8.0 | 0.05642 | 0.04658 | 0.05675 | 78.75% | 90.00% | 77.50% | 20.31% |
| retroactive_repopulation | 8.0 | 0.04668 | 0.04575 | 0.04008 | 85.00% | 87.50% | 91.25% | 34.38% |

Resource counters are means per seed across all phases, including evaluation in forward-node counts, not timing or total FLOPs:

| Method | Hidden-group updates | Forward node evaluations | Inactive candidate probes | Ablation candidates | Archived parameter values |
|---|---:|---:|---:|---:|---:|
| standard8 | 7200 | 833280 | 0 | 0 | 0.0 |
| standard12 | 10800 | 1249920 | 0 | 0 | 0.0 |
| standard6 | 5400 | 624960 | 0 | 0 | 0.0 |
| random_gradient_mask | 3600 | 833280 | 0 | 0 | 0.0 |
| preferential_gradient_mask | 3600 | 833280 | 0 | 0 | 0.0 |
| amplitude_decay | 7200 | 833280 | 0 | 0 | 0.0 |
| amplitude_magnification | 7200 | 833280 | 0 | 0 | 0.0 |
| static_amplitude_cull | 5760 | 667072 | 0 | 15 | 0.0 |
| static_utility_cull | 5760 | 667072 | 0 | 15 | 0.0 |
| negative_only_cull | 7200 | 835072 | 0 | 16 | 0.0 |
| random_regrowth | 7200 | 844032 | 0 | 96 | 0.0 |
| gradient_regrowth | 7200 | 853440 | 5376 | 96 | 0.0 |
| retroactive_repopulation | 7200 | 855283 | 5376 | 96 | 91.0 |

Negative-only removals: 0 across five seeds. Archived restore proposals accepted/rejected: 21/15. Preserve declines and failures; do not choose winners on this test set. Repeated ablations and candidate evaluations cost additional computation. No measured RSS or owner-hardware timing.

## Reproduction

`node scripts/raan/experiment-0006.mjs > raan-0006-rerun.json`

[Full results](experiment-0006-results.json) preserve each run's split seed, stage metrics, masks, gains, event log, early recovery and paths. The same campaign function was executed in the available JavaScript runtime. Standalone Node execution and process memory on target hardware remain unverified. Checks: disjoint splits; active and archive budget; finite weights and metrics; gain range; rewire cadence; negative-only culling; matched gradient update budget; static baseline; complete run count. No semantic, statistical-significance or general superiority claim.
