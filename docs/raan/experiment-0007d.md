# RAAN-0007D — Regional routing and persistent structural plasticity

Date: 2026-12-06 (Alaska). Executed isolated mechanisms; parent [RAAN-0007C](experiment-0007c.md), commit 6c04280ea8bf3392f1ccfdc9a95dfe25f9ff6b6a. Common benchmark and controls originate in [RAAN-0006](experiment-0006.md). Cross-family combinations remain deferred.

## Fixture

Same 36 concepts on the 6×6 torus; four supplied geometric coordinates, four relation IDs, five seeds (7,19,41,83,131), 112/16/16 disjoint train/validation/test source–relation pairs, 64 path probes, three A/B/A phases, 300 Adam steps per phase (0.015 learning rate, FP64). B changes relation-label semantics. Every path begins with a held-out edge; later states are free-running. These are reused benchmark splits, not fresh independent confirmation. No test metric selects training weights or edits. Ordinary additive tanh nodes throughout: no multiplication, angular features, inverse training, gain or archived restoration combined here.

## D-1A: regional gradient allocation

Two fixed groups of four hidden nodes. Standard eight and standard four controls; random four updates, globally highest four squared gradient norms, uniform regional top two per group, and nonuniform regional allocations. Each restricted policy updates four hidden-node parameter groups and all output biases per optimizer step. Nonuniform reserve one update per region, then distribute the other two by relative regional gradient energy (rounded); rank nodes locally. Per-parameter Adam clocks advance only when updated. All eight nodes still participate in dense forward and gradient calculation for masked policies, so fewer parameter updates do not establish fewer backpropagation operations. The four-node control has 56 active trainable values; its harness retains the 108-value initialization/buffer.

| Policy | Active trainable values | Hidden updates/run | Return-A test MSE | One-hop accuracy | Eight-hop accuracy |
|---|---:|---:|---:|---:|---:|
| standard8 | 108 | 7200 | 0.028769 | 93.75% | 48.13% |
| standard4 | 56 | 3600 | 0.243358 | 28.75% | 3.13% |
| random4 | 108 | 3600 | 0.052803 | 85.00% | 20.00% |
| global_top4 | 108 | 3600 | 0.045331 | 88.75% | 24.69% |
| uniform_regional | 108 | 3600 | 0.044459 | 87.50% | 27.81% |
| nonuniform_regional | 108 | 3600 | 0.049172 | 87.50% | 28.75% |

The nonuniform policy used an even 2:2 quota in 4,475 of 4,500 updates pooled across seeds (19 at 3:1, 6 at 1:3); it prevents starvation but is insufficiently responsive to show strong regional allocation. Uniform regional achieved lower final MSE; nonuniform achieved marginally higher mean path accuracy. Neither matched full training. Three controls reproduce RAAN-0006 within 1.4e-17 maximum aggregate metric difference. Future test: heterogeneous regional tasks and learned or continuously allocated quotas under a fixed update budget.

## D-1B: adaptive inference routing

Train a separate nine-value logistic selector on frozen dense-eight predictors at each phase, using training-pair labels indicating which four-node region gives the lower squared prediction error. 200 supervised selector updates per phase. All predictor weights remain frozen; no topology or gain training combined. Fixed choice is the best region on training examples; random choice is seeded; learned choice uses input and relation only. The diagnostic oracle scores both regions using the true target and is excluded from recursive paths. The stored dense predictor is not reduced to four nodes. Weight products are partial operation counts, excluding nonlinearities and decoding.

| Inference policy | Stored parameters | Nodes evaluated | Weight products/query | Test MSE | One-hop accuracy | Eight-hop accuracy |
|---|---:|---:|---:|---:|---:|---:|
| dense8 | 108 | 8 | 96 | 0.028769 | 93.75% | 48.13% |
| fixed_region | 108 | 4 | 48 | 2.946529 | 5.00% | 2.19% |
| random_region | 108 | 4 | 48 | 3.228218 | 3.75% | 5.00% |
| learned_region | 117 | 4 | 56 | 2.388718 | 8.75% | 2.50% |
| oracle_region | 108 | 8 | 96 | 2.258357 | 11.25% | — |

Even the oracle choosing the lower-error half performs poorly: dense-trained contributions are co-adapted, not autonomous specialists. A post-hoc router cannot recover their joint computation. The result rejects this specific implementation, not conditional computation in general. Train independently functional routes or conditionally activated subnets from the outset in a later separate experiment. The oracle's MSE is checked to be no higher than other half-network policies.

## D-2A: real sparse neural connections

Actual node and edge records, stable monotonically assigned IDs, typed input→hidden and hidden→output edges, forward and reverse adjacency indexes. No inactive weight bank in the active graph. Eight hidden nodes, 44 input-hidden and 26 hidden-output connections (70 weights), 12 biases = 82 trainable values. Compare dense six (72 edges, 82 values), dense eight (96 edges, 108 values), fixed sparse, magnitude-based removal followed by random growth, and the same removal followed by maximum absolute candidate gradient at zero. Both replacements insert a new record with zero weight, fresh optimizer state, and a new ID. Remove only eligible edges whose endpoints retain at least one connection. Alternate edge type at four forced edit points per phase (12 swaps per run), preserving typed edge counts and parameter budget. Removed edge is excluded from immediate regrowth. Training data alone determine edits; this is forced cadence, not validation-gated promotion or negative-only culling.

## D-2B: true node birth/death

Dense-eight graph; separately compare random deletion and minimum exact training-loss ablation utility. Remove entire node record, all incident edges and their Adam states; create a genuinely new hidden ID with fresh random input weights and zero output weights and optimizer state. Retain eight hidden nodes and 96 edges, 108 trainable values, with 12 replacements per run. No archive, gain, sparse rewiring, or routing combination. Full dense eight is the matched retention control.

| Model | Trainable values | Edges | Return-A test MSE | One-hop accuracy | Eight-hop accuracy |
|---|---:|---:|---:|---:|---:|
| dense6 | 82 | 72 | 0.096976 | 63.75% | 11.88% |
| dense8 | 108 | 96 | 0.028769 | 93.75% | 48.13% |
| sparse_static | 82 | 70 | 0.072002 | 85.00% | 13.13% |
| sparse_random_rewire | 82 | 70 | 0.064414 | 81.25% | 18.13% |
| sparse_gradient_rewire | 82 | 70 | 0.059340 | 78.75% | 22.81% |
| random_node_birth_death | 108 | 96 | 0.075377 | 76.25% | 17.19% |
| utility_node_birth_death | 108 | 96 | 0.066553 | 72.50% | 15.94% |

Gradient-directed replacement reduces mean MSE versus static sparse by 17.58%, improves eight-hop accuracy in four paired seeds, but decreases one-hop accuracy. Against random rewiring, it has lower mean MSE and higher mean eight-hop accuracy, yet only two paired path wins; no superiority claim. Forced node replacement is detrimental in this fixture even when loss utility chooses the deletion. Both node replacement variants lose MSE in all five seeds against dense retention. Preserve learned states, test quarantine and validation-gated edits; do not infer that infrequent or currently redundant nodes are disposable.

### Paired structural comparisons

Negative MSE difference favors variant. Positive path-8 difference favors variant. Five seeds, descriptive statistics only.

| Variant | Control | Mean MSE difference | MSE wins | Path-8 difference | Path-8 wins |
|---|---|---:|---:|---:|---:|
| sparse_static | dense6 | -0.024974 | 4/5 | 1.25 pp | 2/5 |
| sparse_random_rewire | sparse_static | -0.007588 | 3/5 | 5.00 pp | 4/5 |
| sparse_gradient_rewire | sparse_static | -0.012662 | 3/5 | 9.69 pp | 4/5 |
| sparse_gradient_rewire | sparse_random_rewire | -0.005074 | 3/5 | 4.69 pp | 2/5 |
| random_node_birth_death | dense8 | 0.046608 | 0/5 | -30.94 pp | 0/5 |
| utility_node_birth_death | dense8 | 0.037784 | 0/5 | -32.19 pp | 1/5 |
| utility_node_birth_death | random_node_birth_death | -0.008824 | 3/5 | -1.25 pp | 3/5 |

### Resource counters

Mean per run, excluding numerical gradient checks, graph traversal/indexing, bookkeeping, backward multiplies, optimizer operations and actual memory overhead. Forward edge products include training forward passes only; maintenance terms are separate. Raw weight values alone cannot establish total resource savings. Structural graph objects store IDs, indexes, optimizer fields; rollback snapshots and archived event logs add storage.

| Model | Training forward edge products | Maintenance forward products | Candidate gradient terms | Ablation coordinate terms |
|---|---:|---:|---:|---:|
| dense6 | 7257600 | 0 | 0 | 0 |
| dense8 | 9676800 | 0 | 0 | 0 |
| sparse_static | 7056000 | 0 | 0 | 0 |
| sparse_random_rewire | 7056000 | 0 | 0 | 0 |
| sparse_gradient_rewire | 7056000 | 92736 | 17472 | 0 |
| random_node_birth_death | 9676800 | 0 | 0 | 0 |
| utility_node_birth_death | 9676800 | 129024 | 0 | 43008 |

### Structural validation

All 35 structural runs pass budget, endpoint typing, unique IDs, forward/reverse index consistency, no-isolate and reciprocal reachability checks, finite difference checks before and after edits, and optimizer cadence. All 32 input/output pairs remain reachable at reported final checkpoints. Each run deliberately rejects an invalid edit and proves exact snapshot rollback (35 deliberate rejected transactions). Across ten edge-rewire runs, 120 actual edge replacements; across ten birth/death runs, 120 actual hidden-node replacements and 1,440 incident-edge replacements. These are committed transaction counts, not masked operations. Dense controls reproduce parent aggregate metrics within 2.8e-17. Maximum structural gradient discrepancy 4.25396e-10. Edges are typed by neural layer roles, not word-level semantic relations; persistent recurrent semantic graph editing remains an open follow-up.

## Reproduction and development notes

```sh
node scripts/raan/experiment-0007d-routing.mjs > raan-0007d-routing-rerun.json
node scripts/raan/experiment-0007d-structure.mjs > raan-0007d-structure-rerun.json
```

Structural script supports optional mode arguments (e.g. dense6 dense8) to run deterministic batches. Final structural result combines 35 completed runs of the same function; raw result is compact JSON and includes initial topology, final weights and optimizer records, edit logs, per-seed metrics and resource counters. The routing result retains regional quotas, final weights, routing choices and metrics. Executed both functions in the available JavaScript runtime, not on target hardware. Initial structural attempt failed budget validation due to negative JavaScript remainder in wrapped output indexes; corrected using nonnegative modulo and explicit 44:26 check. A second all-at-once run encountered a connection interruption. An intermediate script hit a strict-mode syntax error before execution. Final corrected version precompiles adjacency and Adam corrections and executes in mode batches. Aborted attempts excluded.

- [Routing results](experiment-0007d-routing-results.json)
- [Structural results](experiment-0007d-structure-results.json)

65 primary model runs, 58,500 Adam steps, plus 15 trained routing heads and 3,000 selector steps. Seven routing and eleven structural check groups. Five seeds and one synthetic geometry; no statistical significance, natural-language inference, full RAM accounting or actual speed claim. Standalone Node execution, target hardware memory/throughput, and sub-gigabyte training targets remain unverified. Remaining 007-D follow-ups: train conditional routes jointly, improve quota response, validation-gated topology revisions, and persistent semantic-edge graph editing. Next tranche 007-E tests contextual gain, hysteresis, rare-node preservation and optimizer/archive-state policies independently. Combined testing remains deferred.
