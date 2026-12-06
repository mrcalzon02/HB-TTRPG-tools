# RAAN-0008F — Gradient preferential routing × adaptive amplitude gain

Date: 2026-12-06 (Alaska). Executed after [0008E](experiment-0008e.md) at research checkpoint 5b38e08e188fadd087688b525c006c6a80faedb2. Extends isolated [0006](experiment-0006.md) and [0007D](experiment-0007d.md). Baseline archived in [0008D](experiment-0008d.md). Research-only; no LCI runtime changes.

## Fixture and comparison

Same 7×7 local and coupled torus fixtures, four coordinates, four relation indicators, 140/28/28 disjoint train/validation/test source-relation pairs per seed, five seeds [103,211,307,419,523], 112 held-out-first-edge paths with 16 independently drawn relation positions (first is held-out relation), A/B/A task schedule, 300 Adam updates per phase, learning rate 0.015, Float64. No intermediate snapping, topology edits, context labels, inverse heads or candidate replay. This preserves the previous forward benchmark rather than introducing a new semantic corpus.

Cross five policies with unit or adaptive amplitude gain in the same 11-hidden-unit ordinary tanh network (147 trainable weights): full training (11 updates/step); random six; global top-six squared gradient norm; fixed regional top-three per region; adaptive regional six. Regions contain five and six fixed hidden nodes. Adaptive allocation assigns q = clamp(round(6 E_left/(E_left+E_right)),1,5) updates left and 6-q right (equal split if zero energy), ranking by squared gradient norm within region. Reserve at least one update per region, not per node. Equal initialization across dense11 variants. Random allocation uses an independent RNG, identical schedules with and without gains. Dense6 (82 trainable weights) is an independently initialized width control with equal hidden-group update count but fewer active nodes and a different initialization scale. 110 new model trainings (11 modes × two fixtures × five seeds).

All hidden nodes still compute full forward and backward gradients before selection; only Adam updates are restricted. Each hidden group has 13 parameters; output biases always update. Individual Adam clocks advance only when a parameter receives an update. Gain changes contribution and derivatives during training: output y = b + sum_j W_j (g_j tanh(z_j)). Every training batch updates EMA of unscaled activation energy (0.9 old + 0.1 batch mean square, initial 0.25). Every tenth optimizer step, normalize RMS by mean RMS across hidden nodes, clamp target to [0.6,1.5], then smooth gain using 0.8 old + 0.2 target. Gains are not independently optimized weights; freeze during validation, test and rollout. This design deliberately allows gain to influence subsequent gradient allocation. Fixed gain and allocation hyperparameters are design choices, not optimized using test results.

## Return-A metrics and retention

Five-seed means. Early A = validation MSE 60 steps into third phase. Forget A = original task A held-out MSE at end of phase B; a low value does not by itself indicate a good B model or good final A recovery.

| Fixture | Mode | Weights + gain values | Parameter updates/run | Test MSE | One-hop | Path-8 | Path-16 | Early A | Forget A |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| local | full_unit | 147+0 | 132300 | 0.004420 | 100.00% | 92.68% | 76.25% | 0.030881 | 0.363320 |
| local | full_gain | 147+11 | 132300 | 0.004041 | 100.00% | 94.82% | 71.79% | 0.040165 | 0.369414 |
| local | random_unit | 147+0 | 73800 | 0.013704 | 99.29% | 58.75% | 28.39% | 0.092538 | 0.337137 |
| local | random_gain | 147+11 | 73800 | 0.017585 | 97.14% | 52.32% | 28.39% | 0.088466 | 0.333811 |
| local | global_unit | 147+0 | 73800 | 0.014456 | 99.29% | 61.07% | 33.93% | 0.094425 | 0.326558 |
| local | global_gain | 147+11 | 73800 | 0.018994 | 97.14% | 50.71% | 25.71% | 0.097099 | 0.361658 |
| local | regional_fixed_unit | 147+0 | 73800 | 0.010049 | 100.00% | 72.32% | 38.93% | 0.116245 | 0.347649 |
| local | regional_fixed_gain | 147+11 | 73800 | 0.023149 | 93.57% | 45.36% | 19.64% | 0.120292 | 0.348242 |
| local | regional_adaptive_unit | 147+0 | 73800 | 0.016975 | 98.57% | 49.64% | 28.57% | 0.119272 | 0.332172 |
| local | regional_adaptive_gain | 147+11 | 73800 | 0.012738 | 100.00% | 65.54% | 40.54% | 0.094944 | 0.328609 |
| local | narrow6_unit | 82+0 | 73800 | 0.066050 | 62.14% | 15.54% | 4.29% | 0.110458 | 0.292686 |
| coupled | full_unit | 147+0 | 132300 | 0.181957 | 37.14% | 2.68% | 2.32% | 0.262912 | 0.873130 |
| coupled | full_gain | 147+11 | 132300 | 0.188208 | 40.00% | 2.68% | 1.96% | 0.275098 | 0.903132 |
| coupled | random_unit | 147+0 | 73800 | 0.203954 | 34.29% | 2.50% | 2.14% | 0.325262 | 0.767580 |
| coupled | random_gain | 147+11 | 73800 | 0.219996 | 30.00% | 2.86% | 1.43% | 0.321506 | 0.742983 |
| coupled | global_unit | 147+0 | 73800 | 0.182579 | 32.14% | 2.14% | 1.61% | 0.310841 | 0.787438 |
| coupled | global_gain | 147+11 | 73800 | 0.201194 | 32.86% | 1.79% | 1.96% | 0.278995 | 0.809865 |
| coupled | regional_fixed_unit | 147+0 | 73800 | 0.204882 | 35.71% | 1.79% | 1.25% | 0.309918 | 0.817324 |
| coupled | regional_fixed_gain | 147+11 | 73800 | 0.217378 | 22.86% | 2.32% | 2.50% | 0.328694 | 0.794770 |
| coupled | regional_adaptive_unit | 147+0 | 73800 | 0.208503 | 35.71% | 1.61% | 2.32% | 0.307586 | 0.800610 |
| coupled | regional_adaptive_gain | 147+11 | 73800 | 0.217669 | 24.29% | 1.96% | 1.96% | 0.324271 | 0.804999 |
| coupled | narrow6_unit | 82+0 | 73800 | 0.282745 | 20.00% | 2.68% | 2.86% | 0.355349 | 0.676054 |

Local: full training remains the stronger comparator. Full gain gives modest eight-hop improvement but worse sixteen-hop and early return A. Among restricted unit-gain policies, fixed regional performs best on mean MSE and eight-hop accuracy, beating random in 4/5 paired seeds on both. Adaptive quota without gain performs worse than fixed regional (path-8 −22.68 pp). With gains, adaptive regional beats random gain in MSE in 5/5 seeds and path-8 in 4/5; it also beats fixed regional gain by 20.18 pp at path-8 (4/5). Gain improves the adaptive quota policy from 49.64% to 65.54% at eight hops and 28.57% to 40.54% at sixteen, but does not exceed full training. Fixed regional without gain has higher mean eight-hop accuracy and lower MSE than adaptive regional with gain, despite slightly lower path-16. No combined local configuration beats both its routing-only and full-gain comparator in any seed for MSE or path-8.

Coupled: all variants remain near the illustrative 1/49 uniform random endpoint probability at long depth (not a measured random predictor). Global preferential unit-gain nearly matches full unit-gain MSE (0.182579 vs 0.181957) and beats random unit-gain MSE in 4/5 seeds, but deep endpoint accuracy remains poor. No gain/routing combination demonstrates robust improvement in cross-coordinate reasoning.

## Factorial effects

Difference-in-differences = (routed gain − routed unit) − (full gain − full unit). Negative MSE and positive accuracy favor complementarity. Combined beats both means strictly better than routed unit and full gain in a seed. Descriptive, not significance.

| Fixture | Routing | Gain MSE effect | MSE interaction | Gain path-8 effect | Path-8 interaction | MSE beats both | Path-8 beats both |
|---|---|---:|---:|---:|---:|---:|
| local | random | 0.003881 | 0.004261 | -6.43 pp | -8.57 pp | 0/5 | 0/5 |
| local | global | 0.004538 | 0.004918 | -10.36 pp | -12.50 pp | 0/5 | 0/5 |
| local | regional_fixed | 0.013100 | 0.013480 | -26.96 pp | -29.11 pp | 0/5 | 0/5 |
| local | regional_adaptive | -0.004237 | -0.003857 | 15.89 pp | 13.75 pp | 0/5 | 0/5 |
| coupled | random | 0.016041 | 0.009790 | 0.36 pp | 0.36 pp | 2/5 | 2/5 |
| coupled | global | 0.018616 | 0.012365 | -0.36 pp | -0.36 pp | 0/5 | 0/5 |
| coupled | regional_fixed | 0.012496 | 0.006245 | 0.54 pp | 0.54 pp | 0/5 | 1/5 |
| coupled | regional_adaptive | 0.009166 | 0.002915 | 0.36 pp | 0.36 pp | 0/5 | 1/5 |

## Allocation concentration

Effective updated-node count = inverse Simpson concentration 1/sum_j (updates_j / total_updates)^2. Range 1 to H; not active network width. Gain/update correlation = Pearson correlation across nodes of final gain and cumulative update count, averaged over seeds; undefined when all counts or gains identical. It describes association rather than proving a causal positive-feedback mechanism.

| Local mode | Effective updated nodes | Mean min updates | Mean max updates | Gain/update correlation | Final gain range |
|---|---:|---:|---:|---:|---:|
| full_unit | 11.00 | 900.0 | 900.0 | — | 1.000–1.000 |
| full_gain | 11.00 | 900.0 | 900.0 | — | 0.779–1.208 |
| random_unit | 10.99 | 468.6 | 508.6 | — | 1.000–1.000 |
| random_gain | 10.99 | 468.6 | 508.6 | -0.070 | 0.611–1.248 |
| global_unit | 9.95 | 108.4 | 666.0 | — | 1.000–1.000 |
| global_gain | 9.00 | 7.6 | 711.2 | 0.811 | 0.600–1.305 |
| regional_fixed_unit | 10.13 | 189.8 | 677.2 | — | 1.000–1.000 |
| regional_fixed_gain | 9.45 | 44.2 | 708.0 | 0.688 | 0.600–1.324 |
| regional_adaptive_unit | 10.15 | 151.4 | 657.4 | — | 1.000–1.000 |
| regional_adaptive_gain | 9.15 | 22.0 | 728.6 | 0.721 | 0.600–1.340 |
| narrow6_unit | 6.00 | 900.0 | 900.0 | — | 1.000–1.000 |

Global preferential plus adaptive gain concentrates updates markedly: effective updated-node count 9.95→9.00, mean least-updated node 108.4→7.6 of 900 steps, minimum across all five seeds 0, 1 never-updated nodes across the five runs. Mean correlation 0.811. Regional reservation reduces regional starvation but does not protect each individual node. Adaptive regional gain also concentrates updates (10.15→9.15, minimum mean 151.4→22) even when its accuracy improves. Fixed regional plus gain has strongly unfavorable interaction. This motivates an independently tested exploration floor or gain-normalized gradient score and causal ablation; it does not establish that concentration is inherently harmful.

Quota utilization on local fixture (4500 selections each across five seeds): adaptive unit 1:5=77, 2:4=2071, 3:3=2315, 4:2=37; adaptive gain 1:5=149, 2:4=1968, 3:3=2284, 4:2=99. Full histograms and per-node counts are in raw results. More flexible quota is not inherently better.

## Resource accounting and verification

Dense11: 147 weights (1176 raw FP64 bytes), 132 dense weight products/hop; gain adds 11 FP64 values (88 bytes) and 11 explicit gain products/hop in harness (fixed inference gains could be folded into output weights, not tested). Dense6: 82 weights, 72 products/hop. Full dense11 updates 132300 parameters per run; restricted dense11 and dense6 update 73800 (44.22% fewer than full). All dense11 modes still evaluate 1,386,000 training hidden activations and corresponding full gradient groups (140 × 11 × 900), whereas dense6 evaluates 756000. Adaptive gain additionally maintains EMA, updates gain values every 10 steps; scoring/sorting, optimizer state, data, and decoding are extra. No measured FLOPs, wall-time, RSS or true sparsity claim.

110 new models, 99000 full-batch optimizer iterations, 684000 hidden-group updates, 9288000 individual parameter updates. Exact aggregate baseline replay of both 0008D identity-standard11 controls. All gradient checks pass with unit gain (max 3.041745e-11) and nonunit gain (max 3.134221e-11), as do split, finite metric, update budget, per-parameter age and gain-bound assertions. Final weights, gains, ages, phase metrics, update counts and checkpoints preserved; optimizer moments not archived, so not resumable checkpoints.

`node scripts/raan/experiment-0008f.mjs > raan-0008f-rerun.json`

- [Executable source](../../scripts/raan/experiment-0008f.mjs)
- [Summary, factorial effects, paired comparisons](experiment-0008f-results.json)
- [Local raw records](experiment-0008f-runs-local.json)
- [Coupled raw records](experiment-0008f-runs-coupled.json)

Limitations: available JavaScript runtime execution only, standalone Node and physical runner unverified. Reused synthetic fixtures and five seeds, known coordinate codebook; no unseen graph, language or fresh independent confirmation. Same update budget is not same total capacity, bytes or compute. Gain policy and allocation rules are fixed, no learned router or per-node exploration guarantee; no causal claim from correlation, no significance claim.

Next: [0008G](staged-interaction-testing-programme.md) utility culling × retroactive repopulation, retain cold-growth and warm-archive controls and isolate deletion criteria, archive restoration, validation gates and storage overhead. No automatic promotion of gain/routing combination.
