# RAAN-0004 — Non-uniform topological gradient routing and node lifecycle

Date: 2026-12-06 (Alaska). Executed synthetic prototype, not an established new technique or semantic model.

Owner directions: non-uniform topological gradient routing; selective/erratic static-node culling (speech-to-text wording ambiguous, interpreted provisionally); negative spatial retopologization; retroactive node repopulation. Treat these as project terminology.

## Operational definitions

1. Non-uniform topological gradient routing: partition logical graph into regions or communities, allocate a fixed global active-edge/node budget non-uniformly according to observed learning utility, reserve minimum connectivity where needed, and distinguish training gradient masks from inference routing. During training estimate benefit of candidate activation at zero by squared gradient divided by feature energy (linear readout approximation); rank globally rather than forcing equal region sizes. General network extension: use local bounded candidate sets, validation, normalized signal and cost. Spatial refers to graph topology, not literal position. Do not interpret larger gradients as inherently correct facts.
2. Static-node culling: selectively deactivate persistently dormant, redundant or low-utility nodes. A rarely active node may be essential to rare tasks; require task-stratified evaluation, minimum age, lock/provenance protection, reachability checks and reversible quarantine. Erratic/stochastic probing is optional; compare it with scheduled deterministic pruning. Current experiment culls active readout features at a fixed interval, not actual removal of the retained hidden feature bank.
3. Negative spatial retopologization: for candidate node i, measure Delta_i=L(G without i)-L(G). Negative Delta means removal improves the measured objective, positive Delta means removal is costly. In general first-order estimate -w_i*partial L/partial w_i applies to a connection set to zero; interactions, saturation and higher order effects matter. Do not prune merely because a weight or gradient is negative. Rewire harmful/redundant routes toward under-served regions; evaluate topology changes, reverse adjacency and held-out performance before promotion. In this small fixture the exact training ablation is measured, and smallest Delta is pruned at fixed cadence, even if positive; strictly negative-only culling is a future ablation.
4. Retroactive node repopulation: retain bounded dormant records (ID, operator/weights, old neighbors, task/context, evidence, last validation, version/locks, optional optimizer state); consider restoration when gradients or loss identify need. Reintroduce under the same active budget, restore old weights or reinitialize and verify; rollback if validation regresses. Protect against infinite churn and stale/duplicated evidence. Current fixture archives task-specific output coefficients, not entire nodes/edges. Candidate ranking is unchanged; archive restores a matching coefficient only if validation loss beats zero initialization. No claim of retroactive modification of past events.

Related research: RigL (Evci et al., 2020), https://proceedings.mlr.press/v119/evci20a.html ; ReDo dormant neuron recycling (Sokar et al., 2023), https://proceedings.mlr.press/v202/sokar23a.html . Related mechanisms, not identical to these proposed names.

## Experiment: fixed budget, task switch, return

Nine inputs, 24 fixed nonlinear tanh features in three regions of eight, eight active trainable readout coefficients. Train on 192 examples, use 96 validation examples and 128 held-out test examples per seed. Five deterministic seeds, A/B/A task sequence with supplied task identity, 120 gradient steps per phase. Teachers are sparse sums of the fixed nonlinear features; target region demand changes between tasks. Compare fixed mask, magnitude/random regrowth, exact-loss/normalized-gradient regrowth, and same gradient policy with bounded context-keyed archive. Every 10 steps except the final step of each phase, replace one active feature in dynamic variants. Gradient candidates exclude the just-pruned feature. No hidden layer training, no actual deletion of feature bank, no equal-compute claim. Test scores do not drive training. All runs and intermediate measurements in [JSON](experiment-0004-results.json).

| Method | A final held-out MSE | B final held-out MSE | Return A final MSE | Return A at step 30 |
|---|---:|---:|---:|---:|
| static | 0.22822 | 0.13796 | 0.23292 | 0.32286 |
| random | 0.04579 | 0.16795 | 0.02722 | 0.09282 |
| gradient | 0.01695 | 0.01026 | 0.01410 | 0.11423 |
| archive | 0.01657 | 0.01043 | 0.01240 | 0.13383 |

Mean active region counts (three regions):
- static: [2.6, 3.2, 2.2] → [2.6, 3.2, 2.2] → [2.6, 3.2, 2.2].
- random: [4.0, 3.4, 0.6] → [3.4, 3.0, 1.6] → [3.2, 3.4, 1.4].
- gradient: [4.4, 2.6, 1.0] → [0.4, 4.4, 3.2] → [3.8, 3.2, 1.0].
- archive: [4.4, 2.4, 1.2] → [0.4, 4.2, 3.4] → [4.0, 3.0, 1.0].

Archive: 59 accepted restores and 16 rejected proposals across five seeds, 18 accepted on the returning phase. No guarantee of improvement over the no-archive comparator. Exact ablation fixture: removing useful negative weight -1 changes loss by 1.65000; removing harmful positive weight +0.6 changes loss by -0.27000. Weight sign is not causal utility.

## Reproduction and next work

Run `node scripts/raan/experiment-0004.mjs > raan-0004-rerun.json`. Same experiment function executed in available JavaScript runtime; target Node and hardware unverified. Checks: fixed active budget and finite loss; static topology unchanged; rewire cadence; negative weight is not harmful contribution; archive cap and inactive weights zero. Full feature bank and candidate probes cost compute and storage; archive costs additional storage; active readout coefficients do not constitute total model size. One synthetic family and five seeds are not sufficient evidence of general superiority. Next: train actual sparse hidden nodes and edges, isolate cull vs growth ablations, context-specific gradient masks, rare-concept retention and minimum connectivity, explicit graph reverse indexes and transactional restoration, angular and tangent-based candidate selection, matched compute and memory, and held-out semantic relations.
