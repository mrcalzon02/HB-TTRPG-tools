# RAAN-0008A — Multiplicative neurons × shared neural cores

Date: 2026-12-06 (Alaska). First pairwise interaction in series 0008. Parent [RAAN-0007E](experiment-0007e.md), commit 59234694c504a43c1b7e5cfc57ed294c065de9d4. Mechanism antecedents [0007A](experiment-0007a.md) and [0007B](experiment-0007b.md). No other mechanism combined.

## Protocol

New 7×7 toroidal geometry (49 concepts), four supplied sine/cosine coordinates, four relations, five new seeds 103,211,307,419,523. Per seed 140/28/28 disjoint source-relation training/validation/test pairs; both tasks use the same split. A/B/A schedule, B swaps horizontal/vertical relation labels, 300 full-batch Adam steps per phase at 0.015, Float64. 112 free-running paths per seed starting at held-out edges, depths 2,4,8,16; nearest codebook decode only at endpoint. No test-driven weight updates or selection. New size/seeds are not an external independently designed benchmark.

Local task: ±1 shifts along either axis. Coupled task: x ± (y+1), or y ± (x+1), modulo 7. Both are bijective. Exhaustively enumerate (block, relation, local coordinate) groups: local 0/56 ambiguous, coupled 28/56 ambiguous. In the latter, identical local inputs can require different outputs depending on the inaccessible other block.

Factorial at four and eight hidden nodes per core: independent additive, independent product, shared additive, shared product. Block input comprises two local coordinates, four relation one-hot values, and signed block ID; two outputs, two calls per query. No cross-block mixer. Independent banks start identically; shared gradients accumulate across calls. Additive tanh(u+v+b) vs multiplicative tanh(uv+b), where u projects local concept coordinates and v projects relation and block ID. Same parameter count at fixed topology; multiplication adds one product per hidden activation and additional backward arithmetic. Sharing halves stored independent weights, not necessarily total RAM. Full-width additive/product controls at widths 3,6,8,12 use all coordinates and relation ID; different fan-in and initialization, equal/near parameter budgets but not equal computation. 16 architectures × 2 tasks × 5 seeds = 160 models, 144,000 optimizer steps.

## Measured results

Means on return A, per-coordinate MSE. Affine and gate products are partial counts, not FLOPs or wall time; exclude tanh, bias, decoding, gradient/optimizer work and allocation. FP64 raw weight bytes = 8×parameters.

### Block-local task

| Model | Weights | Affine products/hop | Gate products/hop | MSE | One-hop | Path-8 | Path-16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| full_add_3 | 43 | 36 | 0 | 0.307580 | 8.57% | 2.50% | 1.79% |
| full_multiply_3 | 43 | 36 | 3 | 0.224486 | 17.86% | 2.86% | 2.68% |
| full_add_6 | 82 | 72 | 0 | 0.066050 | 62.14% | 15.54% | 4.29% |
| full_multiply_6 | 82 | 72 | 6 | 0.000894 | 100.00% | 100.00% | 99.82% |
| full_add_8 | 108 | 96 | 0 | 0.019122 | 97.14% | 53.75% | 24.82% |
| full_multiply_8 | 108 | 96 | 8 | 0.000697 | 100.00% | 100.00% | 100.00% |
| full_add_12 | 160 | 144 | 0 | 0.003192 | 100.00% | 97.50% | 80.71% |
| full_multiply_12 | 160 | 144 | 12 | 0.000477 | 100.00% | 100.00% | 100.00% |
| independent_add_4 | 84 | 72 | 0 | 0.020919 | 93.57% | 43.75% | 18.93% |
| independent_multiply_4 | 84 | 72 | 8 | 0.000771 | 100.00% | 100.00% | 100.00% |
| shared_add_4 | 42 | 72 | 0 | 0.045057 | 79.29% | 24.82% | 9.11% |
| shared_multiply_4 | 42 | 72 | 8 | 0.077917 | 43.57% | 19.46% | 6.07% |
| independent_add_8 | 164 | 144 | 0 | 0.000855 | 100.00% | 99.82% | 95.00% |
| independent_multiply_8 | 164 | 144 | 16 | 0.000172 | 100.00% | 100.00% | 100.00% |
| shared_add_8 | 82 | 144 | 0 | 0.001700 | 100.00% | 99.29% | 87.86% |
| shared_multiply_8 | 82 | 144 | 16 | 0.007275 | 99.29% | 73.75% | 47.86% |

### Cross-block-dependent task

| Model | Weights | Affine products/hop | Gate products/hop | MSE | One-hop | Path-8 | Path-16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| full_add_3 | 43 | 36 | 0 | 0.410470 | 6.43% | 1.07% | 1.43% |
| full_multiply_3 | 43 | 36 | 3 | 0.345131 | 6.43% | 3.21% | 3.39% |
| full_add_6 | 82 | 72 | 0 | 0.282745 | 20.00% | 2.68% | 2.86% |
| full_multiply_6 | 82 | 72 | 6 | 0.274264 | 16.43% | 1.61% | 1.25% |
| full_add_8 | 108 | 96 | 0 | 0.235570 | 22.86% | 3.04% | 2.86% |
| full_multiply_8 | 108 | 96 | 8 | 0.254009 | 19.29% | 1.96% | 1.79% |
| full_add_12 | 160 | 144 | 0 | 0.129639 | 56.43% | 1.96% | 2.14% |
| full_multiply_12 | 160 | 144 | 12 | 0.208977 | 28.57% | 2.14% | 2.50% |
| independent_add_4 | 84 | 72 | 0 | 0.279638 | 4.29% | 2.32% | 1.79% |
| independent_multiply_4 | 84 | 72 | 8 | 0.290964 | 5.00% | 2.50% | 2.14% |
| shared_add_4 | 42 | 72 | 0 | 0.261215 | 10.71% | 2.32% | 1.79% |
| shared_multiply_4 | 42 | 72 | 8 | 0.360674 | 7.14% | 0.54% | 1.43% |
| independent_add_8 | 164 | 144 | 0 | 0.315718 | 3.57% | 2.14% | 2.50% |
| independent_multiply_8 | 164 | 144 | 16 | 0.321987 | 3.57% | 1.61% | 3.21% |
| shared_add_8 | 82 | 144 | 0 | 0.294610 | 5.00% | 1.07% | 3.39% |
| shared_multiply_8 | 82 | 144 | 16 | 0.301743 | 5.00% | 2.14% | 1.61% |

## Factorial interaction

I = outcome(A+B) − outcome(A) − outcome(B) + outcome(baseline). Negative MSE interaction or positive path-8 interaction is favorable on that scale. Report population SD, paired seed comparisons; no statistical significance claim. An interaction can be favorable even when absolute performance is poor.

| Task | Width | MSE interaction | MSE SD | Path-8 interaction | Path-8 SD | Combined lower MSE than both | Combined higher path-8 than both |
|---|---:|---:|---:|---:|---:|---:|
| local | 4 | 0.053009 | 0.023696 | -61.61 pp | 25.36 pp | 0/5 | 0/5 |
| local | 8 | 0.006258 | 0.005866 | -25.71 pp | 24.36 pp | 0/5 | 0/5 |
| coupled | 4 | 0.088134 | 0.069936 | -1.96 pp | 1.04 pp | 0/5 | 0/5 |
| coupled | 8 | 0.000864 | 0.012784 | 1.61 pp | 2.36 pp | 1/5 | 3/5 |

Local task: independent multiplicative cores reach 100% path-8 at both widths. Eight-node additive sharing reaches 99.29% with 82 weights, but shared multiplication reaches 73.75% (four-node variant 19.46%). Combined does not beat both individual mechanisms in any local paired seed on MSE or path-8. This is an unfavorable interaction in this gate design, not a universal incompatibility. The signed block ID enters the relation projection additively; it cannot freely express independent block×relation gate coefficients. This may contribute to interference. A joint block-relation encoding or small conditioned adapter is a separate proposed intervention. Full-width 82-weight product control reaches 100% path-8 and 99.82% path-16; sharing is not needed for this local result.

Coupled task: local blocks lack requisite cross-block information. Full models can see the whole input, but all tested models perform poorly at long depth; full additive12 reaches 56.43% one-hop and 1.96% path-8. No general deep association or semantic capability demonstrated. Cross-block mixing and different capacity remain future experiments.

## Reproduction and records

`node scripts/raan/experiment-0008a.mjs > raan-0008a-rerun.json`

Optional fixture (local/coupled/all) followed by model names enables deterministic batches. Executed the same campaign function in eight 20-run batches in available JS runtime; aggregate summary recomputed over all records. All eight check groups passed, max finite-difference gradient error 3.59686e-11. Standalone Node execution, real peak memory, wall time, target hardware, sub-gigabyte training limit, external confirmation and language inference not verified. Final weights rather than optimizer checkpoints. No hidden model selection based on test results.

- [Summary and paired interaction effects](experiment-0008a-results.json)
- [experiment-0008a-runs-local-block4.json](experiment-0008a-runs-local-block4.json) (20 runs)
- [experiment-0008a-runs-local-block8.json](experiment-0008a-runs-local-block8.json) (20 runs)
- [experiment-0008a-runs-local-full-small.json](experiment-0008a-runs-local-full-small.json) (20 runs)
- [experiment-0008a-runs-local-full-large.json](experiment-0008a-runs-local-full-large.json) (20 runs)
- [experiment-0008a-runs-coupled-block4.json](experiment-0008a-runs-coupled-block4.json) (20 runs)
- [experiment-0008a-runs-coupled-block8.json](experiment-0008a-runs-coupled-block8.json) (20 runs)
- [experiment-0008a-runs-coupled-full-small.json](experiment-0008a-runs-coupled-full-small.json) (20 runs)
- [experiment-0008a-runs-coupled-full-large.json](experiment-0008a-runs-coupled-full-large.json) (20 runs)

Next 0008B: multiplicative nodes × tangential projections, matched duplicate feature width and raw controls, same two fixtures. Later pairs: nested cosine × tangent; rotations × reversible stages; reverse × cross-match/refeed; gradient routing × gain; utility culling × repopulation; context recognition × adaptive hysteresis. Block-conditioned gate and cross-block mixer follow-ups remain separate; do not change completed design retroactively.
