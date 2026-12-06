# RAAN-0008B — Multiplicative neurons × tangential projections

Date: 2026-12-06 (Alaska). Second pairwise interaction in series 0008. Parent [RAAN-0008A](experiment-0008a.md), commit 5bab2dfa74e291a5ca5527a5e42319dba3ba45d4. Geometric antecedent [0007A](experiment-0007a.md). No shared-core, routing, gain or topology intervention combined.

## Protocol

Reuse the parent 7×7, 49-concept codebook, four sinusoidal coordinates, four relation IDs, local ±1 shift and cross-block-dependent ±(other axis index+1) shift tasks. Five paired seeds 103,211,307,419,523. Same 140/28/28 disjoint source–relation train/validation/test splits per seed, A/B/A phase schedule (B swaps horizontal and vertical relation labels), 300 full-batch Adam steps per phase at 0.015, Float64. 112 held-out-first-edge free-running path probes per seed, depths 2/4/8/16. No snapping between hops. Endpoint nearest-codebook decode. No test selection or tuning. Same seeds and splits as 0008A are a controlled reuse, NOT independent confirmation.

For relation r, choose unit reference a from known codebook indices 0,8,17,25 (same reference IDs as 0007A). Compute p=(a·x)a and t=x−p. Verify t·a≈0 and p+t=x. Both features are relation-conditioned deterministic linear transforms of the original x. Reference indices are fixed, not fitted to the targets. Original vector is retained. Four appended features are duplicate coordinates, longitudinal p or tangential t. Center and scale each auxiliary channel to RMS sqrt(0.5) using all known concept coordinates and relation IDs, no relation targets; transductive normalization. Feature metadata and codebook cost additional storage.

Full additive and product controls use eight or ten hidden nodes and eight inputs (4 concept, 4 relation). Auxiliary variants use eight hidden nodes, 12 inputs (4 concept, 4 auxiliary, 4 relation). All H=8 variants initialize identical original input/output weights, and auxiliary weights initially zero. Product activation tanh(u*v+b) vs additive tanh(u+v+b), where u projects raw and auxiliary concept coordinates and v projects relation ID. Full analytical backpropagation. Parameter counts 108 for full8, 134 for full10, 140 for all auxiliary variants. Compare raw factorial and matched-width duplicate and longitudinal controls. Neither shared cores nor other mechanisms are present. Fixed feature transforms are recomputed on continuous predictions at inference; training features precomputed. Ten architectures × two tasks × five seeds = 100 runs; 90,000 optimizer steps.

## Results

Return-A five-seed means, per-coordinate MSE. Affine products count dense weight multiplications; gate products one per multiplicative hidden node; auxiliary features 4 normalization products for duplicate, 12 dot/projection/normalization products for tangent and longitudinal (subtractions, indexing and metadata not counted). Partial operation counts, not total FLOPs or measured timing. FP64 raw weight storage 8×weights; actual memory not measured.

### Local block-separable task

| Model | Weights | Affine products/hop | Gate products/hop | Feature products/hop | Return-A MSE | One-hop | Path-8 | Path-16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full_add_8 | 108 | 96 | 0 | 0 | 0.019122 | 97.14% | 53.75% | 24.82% |
| full_multiply_8 | 108 | 96 | 8 | 0 | 0.000697 | 100.00% | 100.00% | 100.00% |
| full_add_10 | 134 | 120 | 0 | 0 | 0.007399 | 100.00% | 81.25% | 55.71% |
| full_multiply_10 | 134 | 120 | 10 | 0 | 0.000500 | 100.00% | 100.00% | 100.00% |
| duplicate_add_8 | 140 | 128 | 0 | 4 | 0.022131 | 92.14% | 36.43% | 13.93% |
| duplicate_multiply_8 | 140 | 128 | 8 | 4 | 0.000655 | 100.00% | 100.00% | 100.00% |
| parallel_add_8 | 140 | 128 | 0 | 12 | 0.010978 | 99.29% | 67.32% | 42.50% |
| parallel_multiply_8 | 140 | 128 | 8 | 12 | 0.001120 | 100.00% | 100.00% | 99.46% |
| tangent_add_8 | 140 | 128 | 0 | 12 | 0.008285 | 100.00% | 81.96% | 54.64% |
| tangent_multiply_8 | 140 | 128 | 8 | 12 | 0.000746 | 100.00% | 100.00% | 100.00% |

### Cross-block-dependent task

| Model | Weights | Affine products/hop | Gate products/hop | Feature products/hop | Return-A MSE | One-hop | Path-8 | Path-16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full_add_8 | 108 | 96 | 0 | 0 | 0.235570 | 22.86% | 3.04% | 2.86% |
| full_multiply_8 | 108 | 96 | 8 | 0 | 0.254009 | 19.29% | 1.96% | 1.79% |
| full_add_10 | 134 | 120 | 0 | 0 | 0.208148 | 30.00% | 2.86% | 1.96% |
| full_multiply_10 | 134 | 120 | 10 | 0 | 0.255363 | 15.00% | 2.50% | 1.96% |
| duplicate_add_8 | 140 | 128 | 0 | 4 | 0.241196 | 22.14% | 1.43% | 1.43% |
| duplicate_multiply_8 | 140 | 128 | 8 | 4 | 0.286569 | 13.57% | 1.79% | 1.96% |
| parallel_add_8 | 140 | 128 | 0 | 12 | 0.252748 | 27.86% | 2.50% | 1.61% |
| parallel_multiply_8 | 140 | 128 | 8 | 12 | 0.248003 | 22.14% | 3.39% | 2.32% |
| tangent_add_8 | 140 | 128 | 0 | 12 | 0.243195 | 30.71% | 3.04% | 2.32% |
| tangent_multiply_8 | 140 | 128 | 8 | 12 | 0.269459 | 25.71% | 3.39% | 1.96% |

## Factorial interactions

Each row compares additive and product gates with a designated control feature (raw, duplicate or longitudinal) versus tangent. I = outcome(A+B) − outcome(A) − outcome(B) + outcome(baseline). Negative MSE or positive path-8 interaction is favorable on its scale. Raw factorial includes added parameters, while duplicate/longitudinal match 140. Path accuracy ceiling makes negative interactions possible when an individual mechanism already achieves 100%; no statistical significance or causal incompatibility inferred from such ceiling effects alone.

| Task | Feature control | MSE interaction | MSE SD | Path-8 interaction | Path-8 SD | Combined lower MSE than both | Combined higher path-8 than both |
|---|---|---:|---:|---:|---:|---:|---:|
| local | full | 0.010885 | 0.011537 | -28.21 pp | 21.16 pp | 3/5 | 0/5 |
| local | duplicate | 0.013936 | 0.008630 | -45.54 pp | 12.15 pp | 2/5 | 0/5 |
| local | parallel | 0.002318 | 0.004811 | -14.64 pp | 24.57 pp | 3/5 | 0/5 |
| coupled | full | 0.007825 | 0.051070 | 1.43 pp | 1.66 pp | 1/5 | 2/5 |
| coupled | duplicate | -0.019109 | 0.093477 | 0.00 pp | 2.19 pp | 1/5 | 1/5 |
| coupled | parallel | 0.031009 | 0.100463 | -0.54 pp | 3.46 pp | 1/5 | 2/5 |

### Paired comparisons

Negative MSE difference favors variant; positive path-8 difference favors variant.

| Task | Variant | Control | MSE difference | MSE wins | Path-8 difference | Path-8 wins |
|---|---|---|---:|---:|---:|---:|
| local | tangent_add_8 | duplicate_add_8 | -0.013845 | 4/5 | 45.54 pp | 5/5 |
| local | tangent_multiply_8 | duplicate_multiply_8 | 0.000091 | 2/5 | 0.00 pp | 0/5 |
| local | tangent_add_8 | parallel_add_8 | -0.002693 | 3/5 | 14.64 pp | 3/5 |
| local | tangent_multiply_8 | parallel_multiply_8 | -0.000374 | 3/5 | 0.00 pp | 0/5 |
| local | tangent_add_8 | full_add_10 | 0.000886 | 3/5 | 0.71 pp | 3/5 |
| local | tangent_multiply_8 | full_multiply_10 | 0.000246 | 1/5 | 0.00 pp | 0/5 |
| local | tangent_multiply_8 | full_multiply_8 | 0.000049 | 3/5 | 0.00 pp | 0/5 |
| coupled | tangent_add_8 | duplicate_add_8 | 0.001998 | 3/5 | 1.61 pp | 4/5 |
| coupled | tangent_multiply_8 | duplicate_multiply_8 | -0.017111 | 3/5 | 1.61 pp | 4/5 |
| coupled | tangent_add_8 | parallel_add_8 | -0.009554 | 3/5 | 0.54 pp | 3/5 |
| coupled | tangent_multiply_8 | parallel_multiply_8 | 0.021456 | 2/5 | 0.00 pp | 3/5 |
| coupled | tangent_add_8 | full_add_10 | 0.035046 | 1/5 | 0.18 pp | 2/5 |
| coupled | tangent_multiply_8 | full_multiply_10 | 0.014096 | 1/5 | 0.89 pp | 4/5 |
| coupled | tangent_multiply_8 | full_multiply_8 | 0.015450 | 1/5 | 1.43 pp | 4/5 |

Local: tangential additive improves path-8 from 36.43% to 81.96% versus matched duplicate features (all five paired seeds) and from 53.75% versus raw additive8; near-budget full additive10 reaches 81.25% path-8 with slightly lower mean MSE. Raw product8 reaches 100% path-8 and path-16 at 108 weights. Tangent-product reaches the same endpoint accuracy at 140 weights with slightly worse mean MSE; no efficiency advantage over raw product. Compared with raw product, MSE improves in three of five paired seeds but worsens on average. Duplicate and longitudinal product models also reach 100% path-8. The negative local path interaction is bounded by the ceiling, so it does not demonstrate inherent antagonism. Tangent features supply a relation-conditioned reparameterization, not additional independent facts; longitudinal also changes the representation.

Coupled: no model in this tranche resolves long-horizon inference, with path-8 results 1.43–3.39%, near the illustrative uniform 1/49 = 2.04% endpoint guess probability (not an executed random baseline). Tangent product increases mean one-hop accuracy relative to raw product8 from 19.29% to 25.71%, but worsens mean MSE, and path-8 remains 3.39%. Tangent additive achieves 30.71% one-hop, but full additive10 has lower mean MSE. No robust combined advantage on this harder geometry. Preserve negative results; investigate more expressive cross-coordinate operations separately.

## Reproduction and verification

`node scripts/raan/experiment-0008b.mjs > raan-0008b-rerun.json`

Optional fixture (local/coupled/all) and mode arguments support deterministic partial batches. Source derived from parent 0008A source blob 3a84a23b271b851916e93ccf75aeaad1af928d69, adapted and executed in the available JavaScript runtime across four batches. Reassembled aggregate records and replayed all four raw8 parent task/operator aggregate metrics exactly (max difference 0). Eight check groups passed, maximum finite-difference gradient discrepancy 3.48601e-11. Four batch files contain full per-seed weights, phase metrics, checkpoints and resource counts; summary includes factorial/paired comparisons and raw-run manifest.

- [Summary and raw-run manifest](experiment-0008b-results.json)
- [experiment-0008b-runs-local-raw.json](experiment-0008b-runs-local-raw.json) (20 runs)
- [experiment-0008b-runs-local-aux.json](experiment-0008b-runs-local-aux.json) (30 runs)
- [experiment-0008b-runs-coupled-raw.json](experiment-0008b-runs-coupled-raw.json) (20 runs)
- [experiment-0008b-runs-coupled-aux.json](experiment-0008b-runs-coupled-aux.json) (30 runs)

Standalone Node execution and target hardware RAM, timing, throughput and sub-gigabyte limit unverified. Synthetic known coordinate geometry, five seeds, no independent language/semantic evaluation, significance or universal efficiency claim. No optimizer checkpoint stored. Next 0008C: nested cosine × tangent, matched auxiliary width and reference/normalization controls; continue planned pairwise order. No promotion on reused test sets; fresh external confirmation remains 0009.
