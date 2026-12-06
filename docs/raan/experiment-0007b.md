# RAAN-0007B — Rotating multipliers, shared weights, truncation and residual paths

Date: 2026-12-06 (Alaska). Executed controlled single-mechanism tranche, parent [RAAN-0007A](experiment-0007a.md), commit 39f64d24f65134fe7aa48a229f70f161545007bd.

## Fixture and intervention design

Identical 36-concept 6×6 torus, four supplied coordinates, four relation IDs, disjoint 112/16/16 train/validation/test source-relation pairs, five seeds, 64 path probes and A/B/A task switch as RAAN-0006/0007A. Full-batch Adam 0.015, 300 updates per phase. End-to-end tanh neural operators with linear readout. All active weights train. Test data do not drive training. All variants restart per seed; no multiplication, tangent, gain or topology interventions from other tranches. No fresh confirmation set yet. Standard 8 and 12 reproduce parent metrics to 1e-9. Standard 6/7 add near-parameter controls.

### A. Rotation and permutation

Fixed relation-conditioned frame R_r applied to source, predict in that frame, invert by R_r^T for output; training target is transformed by the same frame. Four predetermined permutations and four 4×4 orthogonal matrices from three cross-coordinate Givens rotations each, defined in executable source and JSON. Frames are not learned, not fitted to targets and not actual inverse neural mappings. Roundtrip and norm verified. Independent full-width additive MLP control versus fixed permutation and rotation, exactly 108 parameters. Then compare the same frame choices inside the matched shared block family; this isolates frame changes relative to the shared identity-frame control. No unrelated mechanisms stacked.

### B. Shared narrow core

Split the four source coordinates into two blocks of two. Each local MLP takes two block coordinates, four relation indicators and one fixed block-identity scalar (-1 or +1); outputs two coordinates. Reassemble both results, undo frame if applicable. Both blocks run sequentially in this implementation, not simultaneous independent weights unless explicitly untied. Four-hidden-node shared core uses 42 trainable values; independent two-core version uses 84, same initialization and features; each core initially identical. Shared eight-hidden-node core has 82 values and twice as many hidden activations per query as independent four-hidden-node pair. Compare standard6 (82) at equal raw parameter count but different computation. All block hidden and output weights train; shared gradients accumulate over both calls. Full-width state retained across operations. Sharing does not make arbitrary independent weights available.

### C. Hard truncation and residual bypass

Fixed first two coordinates plus relation ID passed to the 8-hidden-unit MLP; output all four coordinates (92 parameters). Compare same compressed network with fixed full-state residual bypass y=x+F(truncate(x),r). Compare full-input residual and standard full-input baseline (108 parameters) to isolate skip effects, and standard7 (95) as near-parameter control. Full-state bypass is additional retained information, not magical recovery of discarded input. Verified 90 unordered pairs of concepts with identical compressed coordinates and differing correct targets for every relation; no deterministic predictor from this hard window alone can distinguish those pairs. Task favors local displacement, so residual improvement need not generalize.

## Results

Five-seed means, MSE per coordinate, nearest-concept endpoint accuracy. Eight-hop path starts on a withheld edge; free-running, no snap. Standard deviations descriptive.

| Model | Parameters | A MSE | B MSE | Return A MSE | Return A accuracy | Return A path-8 | Return A MSE SD |
|---|---:|---:|---:|---:|---:|---:|---:|
| standard6 | 82 | 0.12951 | 0.11101 | 0.09698 | 63.75% | 11.88% | 0.01797 |
| standard7 | 95 | 0.07474 | 0.05080 | 0.05963 | 83.75% | 25.31% | 0.01062 |
| standard8 | 108 | 0.04276 | 0.01850 | 0.02877 | 93.75% | 48.13% | 0.01835 |
| standard12 | 160 | 0.00595 | 0.00609 | 0.00594 | 100.00% | 93.13% | 0.00553 |
| full_permutation8 | 108 | 0.01585 | 0.00750 | 0.01798 | 96.25% | 53.13% | 0.01219 |
| full_rotation8 | 108 | 0.03552 | 0.03298 | 0.04642 | 85.00% | 30.63% | 0.01188 |
| full_residual8 | 108 | 0.06053 | 0.04101 | 0.03968 | 88.75% | 41.56% | 0.02233 |
| truncate8 | 92 | 0.31057 | 0.31901 | 0.31208 | 2.50% | 16.88% | 0.02775 |
| truncate_residual8 | 92 | 0.14366 | 0.14437 | 0.14856 | 50.00% | 21.25% | 0.01652 |
| block_independent4 | 84 | 0.02292 | 0.02315 | 0.04798 | 80.00% | 28.44% | 0.02335 |
| block_shared4 | 42 | 0.10591 | 0.06553 | 0.04926 | 90.00% | 28.75% | 0.03465 |
| block_shared8 | 82 | 0.01228 | 0.01195 | 0.00667 | 100.00% | 84.69% | 0.00500 |
| block_shared_permutation4 | 42 | 0.23501 | 0.22059 | 0.21375 | 0.00% | 3.44% | 0.00932 |
| block_shared_rotation4 | 42 | 0.19407 | 0.15984 | 0.16439 | 21.25% | 5.00% | 0.01351 |

Resource accounting (per model, optimizer updates include all stored trainable parameters, not FLOPs). Weight products count dense layer multiplications, exclude additions, nonlinearities, decoding, backprop and frame indexing. Rotation products count naive input and output matrix multiplies at inference. Metadata consists of four permutations or matrices, stored separately in JSON. FP64 weights; raw storage alone, not RSS. Training frames precomputed, not recomputed per step.

| Model | Weight bytes FP64 | Calls × hidden width | Weight products/query | Frame products/query | Parameter updates |
|---|---:|---:|---:|---:|---:|
| standard6 | 656 | 1 × 6 | 72 | 0 | 73800 |
| standard7 | 760 | 1 × 7 | 84 | 0 | 85500 |
| standard8 | 864 | 1 × 8 | 96 | 0 | 97200 |
| standard12 | 1280 | 1 × 12 | 144 | 0 | 144000 |
| full_permutation8 | 864 | 1 × 8 | 96 | 0 | 97200 |
| full_rotation8 | 864 | 1 × 8 | 96 | 32 | 97200 |
| full_residual8 | 864 | 1 × 8 | 96 | 0 | 97200 |
| truncate8 | 736 | 1 × 8 | 80 | 0 | 82800 |
| truncate_residual8 | 736 | 1 × 8 | 80 | 0 | 82800 |
| block_independent4 | 672 | 2 × 4 | 72 | 0 | 75600 |
| block_shared4 | 336 | 2 × 4 | 72 | 0 | 37800 |
| block_shared8 | 656 | 2 × 8 | 144 | 0 | 73800 |
| block_shared_permutation4 | 336 | 2 × 4 | 72 | 0 | 37800 |
| block_shared_rotation4 | 336 | 2 × 4 | 72 | 32 | 37800 |

Paired return-A comparisons. Negative MSE difference favors variant; positive path difference favors variant. No significance claim.

| Variant | Control | Mean MSE difference | MSE wins | Path-8 difference | Path-8 wins |
|---|---|---:|---:|---:|---:|
| full_permutation8 | standard8 | -0.01079 | 4/5 | 5.00 pp | 3/5 |
| full_rotation8 | standard8 | 0.01765 | 1/5 | -17.50 pp | 1/5 |
| full_residual8 | standard8 | 0.01091 | 2/5 | -6.56 pp | 2/5 |
| truncate8 | standard8 | 0.28331 | 0/5 | -31.25 pp | 0/5 |
| truncate_residual8 | truncate8 | -0.16352 | 5/5 | 4.38 pp | 4/5 |
| truncate_residual8 | full_residual8 | 0.10888 | 0/5 | -20.31 pp | 1/5 |
| truncate_residual8 | standard7 | 0.08893 | 0/5 | -4.06 pp | 1/5 |
| block_shared4 | block_independent4 | 0.00128 | 3/5 | 0.31 pp | 3/5 |
| block_shared8 | block_independent4 | -0.04131 | 5/5 | 56.25 pp | 5/5 |
| block_shared8 | standard6 | -0.09030 | 5/5 | 72.81 pp | 5/5 |
| block_shared_permutation4 | block_shared4 | 0.16449 | 0/5 | -25.31 pp | 0/5 |
| block_shared_rotation4 | block_shared4 | 0.11513 | 0/5 | -23.75 pp | 1/5 |

Parent replay maximum aggregate differences: standard8 0.000e+0; standard12 0.000e+0. Max finite-difference gradient discrepancy 6.9895e-11. 70 runs, 63,000 optimizer steps. All eight check groups passed.

## Reproduction and boundaries

`node scripts/raan/experiment-0007b.mjs > raan-0007b-rerun.json`

The same campaign function was executed in available JavaScript runtime. [Results and final weights](experiment-0007b-results.json). Standalone Node execution, process RSS and owner-hardware timing remain unverified. No equal-compute, generic compression, semantic intelligence or full invertibility claim. Retain negative results. Next 007-C: reversible coupling and reverse inference/replay independently, including explicitly trained inverses and non-bijective held-out relations. Cross-family combinations remain staged later.
