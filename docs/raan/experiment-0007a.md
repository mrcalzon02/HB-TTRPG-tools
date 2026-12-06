# RAAN-0007A — Multiplicative neurons, nested cosine and tangent features

Date: 2026-12-06 (Alaska). Status: executed controlled single-mechanism tranche. Parent: [RAAN-0006](experiment-0006.md), commit 5871bda4e339344b7a8fb5fae1b9da837ad3e915.

## Method

Use the identical 36-concept 6×6 torus, four supplied coordinates, four relation IDs, 112/16/16 train/validation/test source–relation splits, five seeds, 64 path probes and A/B/A task switch schedule as RAAN-0006. Each run restarts from the same seed; full-batch Adam 0.015, 300 steps per phase. No topology changes, gain controls or combined interventions. Standard 8- and 12-node controls must reproduce the parent to 1e-9 across mean phase MSE, one-hop accuracy and path-8 accuracy; a 10-node control adds a near-parameter-matched comparison to auxiliary-feature models. Reusing the previous test set is for controlled comparison, not fresh confirmation. No method selection from test metrics during training.

### A. Multiplicative neurons (108 trainable parameters)

Let u be the dot product of a neuron's four source-coordinate weights and its concept vector; v the dot product of its four relation weights and the relation one-hot vector. Standard tanh(u+v+b); test tanh(u+v+uv+b) and tanh(uv+b) separately. Identical incoming/output dimensions, same initialized weights and biases, but different initial functions. Extra scalar products and derivative factors are counted qualitatively; no equal FLOP claim. Full analytical backpropagation into incoming and outgoing weights. Finite differences verify every parameter for each run.

### B. Geometric features (140 trainable parameters)

Retain all original eight inputs and add exactly four deterministic features. Compare duplicate raw coordinates (same capacity, no new input information), direct cosine to four fixed landmarks, nested cosine between nine-anchor association profiles and each landmark's profile, longitudinal projection and tangential residual. Landmark IDs [0,7,19,34], common anchor IDs [0,1,4,7,11,14,19,27,34], relation-conditioned unit reference IDs [0,8,17,25]. For tangent: p=(a·x)a, t=x-p; a is the unit vector of a fixed reference associated with the supplied relation ID. These arbitrary references are not ground-truth target relations. Tangent orthogonality and exact reconstruction checked before scaling. Direct and nested cosine use zero-score guard for degenerate norms. Center and scale auxiliary channels to RMS sqrt(0.5) using the known codebook and all four relation IDs, no edges or targets. The original codebook already contains all concept positions; this is transductive. All auxiliary input weights initially zero; core weights copied from matched standard8 initialization. Extra features are deterministic transforms, not new factual information. Compare extra-feature variants at identical input/hidden width; raw duplicate has redundant coordinates, not an independent learned feature source. Standard 10 (134 weights) and 12 (160) are useful capacity controls. Runtime recomputes features on continuous predicted states, not by snapping to correct nodes. Only endpoint decoding uses nearest known vector.

Parameter counts 13H+4 for eight inputs, 17H+4 for twelve. FP64 weights; 108 weights=864 bytes, 140=1120 bytes, 134=1072 bytes, 160=1280 bytes. Fixed feature metadata, activation/Adam state, codebook, cache and feature computation are additional. No actual memory or timing claim.

## Measured results

Five-seed means, population SD (descriptive only). Path-8 starts with a held-out edge and runs free intermediate predictions. Lower MSE is better.

| Method | Parameters | A MSE | B MSE | Return A MSE | Return A accuracy | Return A path-8 | Return A MSE SD |
|---|---:|---:|---:|---:|---:|---:|---:|
| standard8 | 108 | 0.04276 | 0.01850 | 0.02877 | 93.75% | 48.13% | 0.01835 |
| standard10 | 134 | 0.00783 | 0.00953 | 0.01478 | 100.00% | 76.25% | 0.00457 |
| standard12 | 160 | 0.00595 | 0.00609 | 0.00594 | 100.00% | 93.13% | 0.00553 |
| multiplicative_residual8 | 108 | 0.01441 | 0.00475 | 0.00796 | 100.00% | 84.69% | 0.00716 |
| multiplicative_product8 | 108 | 0.00059 | 0.00015 | 0.00012 | 100.00% | 100.00% | 0.00004 |
| duplicate_aux8 | 140 | 0.03965 | 0.02881 | 0.02836 | 92.50% | 52.19% | 0.02335 |
| direct_cosine_aux8 | 140 | 0.02982 | 0.01786 | 0.02757 | 96.25% | 26.25% | 0.00834 |
| nested_cosine_aux8 | 140 | 0.03182 | 0.02084 | 0.03882 | 87.50% | 36.25% | 0.02767 |
| longitudinal_aux8 | 140 | 0.05324 | 0.02641 | 0.01925 | 98.75% | 71.88% | 0.00677 |
| tangential_aux8 | 140 | 0.03272 | 0.02624 | 0.01521 | 98.75% | 78.44% | 0.01119 |

Paired comparisons on return A. Negative MSE difference favors the variant; positive path-8 difference favors the variant. No significance claim.

| Variant | Control | Mean MSE difference | MSE wins | Path-8 difference | Path-8 wins |
|---|---|---:|---:|---:|---:|
| multiplicative_residual8 | standard8 | -0.02081 | 4/5 | 36.56 pp | 3/5 |
| multiplicative_product8 | standard8 | -0.02865 | 5/5 | 51.88 pp | 5/5 |
| nested_cosine_aux8 | direct_cosine_aux8 | 0.01125 | 3/5 | 10.00 pp | 3/5 |
| direct_cosine_aux8 | duplicate_aux8 | -0.00079 | 2/5 | -25.94 pp | 1/5 |
| nested_cosine_aux8 | duplicate_aux8 | 0.01046 | 2/5 | -15.94 pp | 1/5 |
| tangential_aux8 | longitudinal_aux8 | -0.00404 | 3/5 | 6.56 pp | 4/5 |
| tangential_aux8 | duplicate_aux8 | -0.01315 | 5/5 | 26.25 pp | 5/5 |
| longitudinal_aux8 | duplicate_aux8 | -0.00911 | 4/5 | 19.69 pp | 4/5 |

Parent baseline replay max absolute aggregate differences: standard8 0.000e+0; standard12 0.000e+0. Maximum numerical gradient error across all runs: 8.5776e-11. Fifty runs, 45,000 Adam steps. Stored final weights and per-seed validation/test checkpoints, path results, spreads and comparisons in [JSON](experiment-0007a-results.json).

## Reproduction and boundaries

`node scripts/raan/experiment-0007a.mjs > raan-0007a-rerun.json`

The same campaign function was executed in the available JavaScript runtime. Standalone Node, hardware RAM and throughput remain unverified. Seven check groups passed. No novel-math, general compression, or semantic intelligence claim. Auxiliary comparisons change fixed feature maps and feature cost; they do not establish equal-total-memory/equal-compute gains. Next tranche 007-B compares rotations/permutations and shared vs unshared narrow operators, truncation and residual paths under controlled trainable tasks; 007-C remains forward/reverse and reversible/replay tests. Fresh confirmation splits and combined interactions remain separate stages.
