# RAAN-0008C — Nested cosine × tangential differentiation

Date: 2026-12-06 (Alaska). Third pairwise study. Parent [RAAN-0008B](experiment-0008b.md), commit b9c5fe30e04b0319e51cf88798907648bed17979. Geometry antecedent [RAAN-0007A](experiment-0007a.md). Additive predictors only; no multiplicative gates, weight sharing, routing, gain or topology changes.

## 1. Exact reduction of fixed linear anchor-profile cosine

Let A contain normalized anchor vectors as rows, and define the profile of a nonzero concept x by its cosines to the anchors: Ax/||x||. Normalizing this profile again for cosine comparison cancels the positive input norm. For nondegenerate profiles,

    cosine(Ax, Ay) = (x^T G y) / sqrt((x^T G x)(y^T G y)),  G = A^T A.

Thus nesting fixed linear anchor cosines is equivalent to cosine under a positive semidefinite Gram metric, not a source of independent information or additional rank. If G is positive definite this is a cosine in transformed coordinates; if singular it can collapse distinctions. If G=cI, c>0, the comparison equals ordinary cosine. Zero and near-zero profiles are guarded in code; mathematical identity concerns nondegenerate profiles. Nonlinear learned association functions, different anchor sets, and general recursive profile operations are outside this identity. This is elementary linear algebra, not a claim of mathematical novelty.

Four-dimensional concept codebook, nine normalized anchors (IDs 0, 1, 4, 7, 11, 14, 19, 27, 34), four normalized landmarks (IDs 0, 7, 19, 34). Precompute G and normalized metric landmark vectors G*l/sqrt(l^T G l). Calculate Gx once per input, x^T Gx once, and four dot products. Verify against explicit profiles on 82 vectors including zero, known concepts and seeded off-codebook vectors; 6724 pair comparisons. Maximum absolute metric discrepancy 5.55112e-16; fast fixed-landmark discrepancy 5.55112e-16. Balanced all-49 anchors yield G≈12.25I (max discrepancy 1.95399e-14); direct-cosine equivalence max error 1.11022e-15. Unbalanced anchor choice changes the similarity by up to 0.736304 on these probes. Fixed references are not fitted to any relation targets.

Approximate product count for four normalized, standardized landmark comparisons: explicit profile route 89 (36 anchor dots + 9 norm squares + 36 landmark-profile dots + 4 rescaling + 4 standardization); Gram route 44 (16 Gx + 4 quadratic-form + 16 landmark dots + 4 rescaling + 4 standardization). Cached landmark profiles and cached metric vectors assumed. 50.56% fewer counted multiplications for this fixture; excludes additions, divisions, sqrt, indexing, guard checks, setup and storage. Not a measured runtime improvement; in other dimensional/anchor regimes the tradeoff may differ. Store metric/landmark metadata as well as weights.

## 2. Controlled training protocol

Reuse parent 7×7 torus, 49 concepts with four supplied sinusoidal coordinates and four relation IDs. Two tasks: local ±1 coordinate shifts, and cross-block-dependent ±(other coordinate index+1) shifts modulo 7. Five seeds 103,211,307,419,523; disjoint 140/28/28 train/validation/test source–relation pairs. A/B/A schedule with B swapping relation-label axes; 300 full-batch Adam steps per phase, learning rate .015, FP64. 112 held-out-first-edge free-running paths at depths 2,4,8,16; nearest-known-vector endpoint decode, no intermediate snapping. Test does not select training updates. Reused splits are controlled comparisons, not fresh confirmation.

Raw inputs always retained. Each appended auxiliary slot has four features: duplicate coordinates, direct cosine to landmarks, nested cosine using the equivalent Gram metric, or tangent residual t=x−(a·x)a with unit reference a selected by relation ID from codebook indices 0,8,17,25. Verify tangent orthogonality and reconstruction. Standardize auxiliary channels using all known source coordinates and relation IDs, not relation targets, to centered RMS sqrt(.5); transductive. Eight-hidden-node variants start with matched raw/input-output weights and zero auxiliary weights; wider control uses width-dependent initialization. Full analytic gradients checked numerically per parameter. Two-slot factorial: duplicate/duplicate, nested/duplicate, duplicate/tangent, nested/tangent. Separate direct-cosine factorial substitutes direct for first duplicate slot. All two-slot models have 172 weights. Single-slot models have 140; raw8 108; raw13 173. Duplicates add parameter capacity but not independent features. No cross-family method stacking.

12 configurations × 2 tasks × 5 seeds = 120 runs, 108,000 optimizer steps. Feature transforms are computed on continuous predicted states; training features precomputed. All six matched parent aggregate controls (raw8, duplicate8, tangent8 for both tasks) reproduce exactly.

## 3. Measured results

Return-A five-seed means. MSE per output coordinate. Affine and feature products are partial estimates, not FLOPs or timing. Duplicate slot 4, direct 28, nested 44, tangent 12 counted products; duplicate slots counted independently. Raw FP64 weights 8×parameter count, fixed metric/reference metadata, optimizer and workspace extra.

### Local shift task

| Model | Weights | Affine products/hop | Feature products/hop | Return-A MSE | One-hop | Path-8 | Path-16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| full_add_8 | 108 | 96 | 0 | 0.019122 | 97.14% | 53.75% | 24.82% |
| full_add_13 | 173 | 156 | 0 | 0.003232 | 100.00% | 96.79% | 79.82% |
| duplicate_add_8 | 140 | 128 | 4 | 0.022131 | 92.14% | 36.43% | 13.93% |
| direct_add_8 | 140 | 128 | 28 | 0.021749 | 96.43% | 27.50% | 12.32% |
| nested_add_8 | 140 | 128 | 44 | 0.017899 | 97.86% | 37.68% | 17.32% |
| tangent_add_8 | 140 | 128 | 12 | 0.008285 | 100.00% | 81.96% | 54.64% |
| duplicate_duplicate_add_8 | 172 | 160 | 8 | 0.015943 | 96.43% | 54.46% | 33.04% |
| duplicate_tangent_add_8 | 172 | 160 | 16 | 0.007624 | 100.00% | 84.82% | 61.61% |
| direct_duplicate_add_8 | 172 | 160 | 32 | 0.024285 | 91.43% | 30.00% | 12.86% |
| direct_tangent_add_8 | 172 | 160 | 40 | 0.007820 | 100.00% | 47.14% | 15.00% |
| nested_duplicate_add_8 | 172 | 160 | 48 | 0.015042 | 98.57% | 53.39% | 23.04% |
| nested_tangent_add_8 | 172 | 160 | 56 | 0.006879 | 100.00% | 80.89% | 54.46% |

### Cross-block-dependent task

| Model | Weights | Affine products/hop | Feature products/hop | Return-A MSE | One-hop | Path-8 | Path-16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| full_add_8 | 108 | 96 | 0 | 0.235570 | 22.86% | 3.04% | 2.86% |
| full_add_13 | 173 | 156 | 0 | 0.133417 | 55.71% | 4.29% | 2.86% |
| duplicate_add_8 | 140 | 128 | 4 | 0.241196 | 22.14% | 1.43% | 1.43% |
| direct_add_8 | 140 | 128 | 28 | 0.226067 | 24.29% | 2.68% | 2.32% |
| nested_add_8 | 140 | 128 | 44 | 0.271826 | 19.29% | 3.57% | 1.79% |
| tangent_add_8 | 140 | 128 | 12 | 0.243195 | 30.71% | 3.04% | 2.32% |
| duplicate_duplicate_add_8 | 172 | 160 | 8 | 0.236516 | 24.29% | 1.43% | 1.79% |
| duplicate_tangent_add_8 | 172 | 160 | 16 | 0.249661 | 25.00% | 2.32% | 2.86% |
| direct_duplicate_add_8 | 172 | 160 | 32 | 0.240933 | 24.29% | 3.21% | 3.57% |
| direct_tangent_add_8 | 172 | 160 | 40 | 0.250321 | 22.86% | 1.79% | 2.86% |
| nested_duplicate_add_8 | 172 | 160 | 48 | 0.237665 | 30.71% | 1.43% | 2.32% |
| nested_tangent_add_8 | 172 | 160 | 56 | 0.256929 | 23.57% | 2.14% | 2.50% |

## 4. Factorial interactions

I = outcome(A+B) − outcome(A) − outcome(B) + outcome(baseline). Negative MSE interaction or positive accuracy interaction favors combination on its chosen scale. No significance claim; five paired seeds, descriptive population SD. Report paired wins versus both single-feature cells, not just the duplicate baseline.

| Task | First-slot control | MSE interaction | MSE SD | Path-8 interaction | Path-16 interaction | Combined MSE wins vs both | Path-8 wins vs both | Path-16 wins vs both |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| local | duplicate | 0.000156 | 0.007299 | -2.86 pp | 2.86 pp | 4/5 | 2/5 | 2/5 |
| local | direct | 0.008302 | 0.012339 | 10.36 pp | 29.29 pp | 4/5 | 5/5 | 5/5 |
| coupled | duplicate | 0.006120 | 0.039046 | -0.18 pp | -0.89 pp | 1/5 | 0/5 | 2/5 |
| coupled | direct | 0.009877 | 0.075082 | 2.14 pp | 0.89 pp | 1/5 | 1/5 | 1/5 |

### Paired comparisons

| Task | Variant | Control | MSE difference | MSE wins | Path-8 difference | Path-8 wins |
|---|---|---|---:|---:|---:|---:|
| local | nested_add_8 | direct_add_8 | -0.003850 | 3/5 | 10.18 pp | 4/5 |
| local | nested_add_8 | duplicate_add_8 | -0.004232 | 4/5 | 1.25 pp | 3/5 |
| local | tangent_add_8 | duplicate_add_8 | -0.013845 | 4/5 | 45.54 pp | 5/5 |
| local | nested_tangent_add_8 | nested_duplicate_add_8 | -0.008163 | 5/5 | 27.50 pp | 5/5 |
| local | nested_tangent_add_8 | duplicate_tangent_add_8 | -0.000745 | 4/5 | -3.93 pp | 2/5 |
| local | nested_tangent_add_8 | direct_tangent_add_8 | -0.000940 | 4/5 | 33.75 pp | 5/5 |
| local | nested_tangent_add_8 | duplicate_duplicate_add_8 | -0.009064 | 5/5 | 26.43 pp | 4/5 |
| local | nested_tangent_add_8 | full_add_13 | 0.003647 | 1/5 | -15.89 pp | 0/5 |
| coupled | nested_add_8 | direct_add_8 | 0.045759 | 1/5 | 0.89 pp | 3/5 |
| coupled | nested_add_8 | duplicate_add_8 | 0.030630 | 2/5 | 2.14 pp | 4/5 |
| coupled | tangent_add_8 | duplicate_add_8 | 0.001998 | 3/5 | 1.61 pp | 4/5 |
| coupled | nested_tangent_add_8 | nested_duplicate_add_8 | 0.019265 | 2/5 | 0.71 pp | 2/5 |
| coupled | nested_tangent_add_8 | duplicate_tangent_add_8 | 0.007268 | 3/5 | -0.18 pp | 1/5 |
| coupled | nested_tangent_add_8 | direct_tangent_add_8 | 0.006609 | 2/5 | 0.36 pp | 4/5 |
| coupled | nested_tangent_add_8 | duplicate_duplicate_add_8 | 0.020413 | 1/5 | 0.71 pp | 2/5 |
| coupled | nested_tangent_add_8 | full_add_13 | 0.123513 | 0/5 | -2.14 pp | 1/5 |

Local: nested+tangent lowers MSE from 0.015943 to 0.006879 against equal-width duplicate/duplicate, and from 0.007624 to 0.006879 against duplicate+tangent. The latter comparison favors combined MSE in 4/5 paired seeds, but mean path-8 and path-16 accuracy decline (84.82→80.89%, 61.61→54.46%). The nearly budget-matched raw13 (173 weights) reaches 96.79% path-8, 79.82% path-16 and lower mean MSE. Combined does outperform direct+tangent in path-8 across all five seeds, but direct cosine is a weak reference feature here. Against duplicate controls, the MSE interaction is near zero and path gains mixed; no convincing complementary interaction or efficiency advantage.

Coupled: no tested architecture reaches useful long-horizon accuracy. Nested+tangent one-hop 23.57%, path-8 2.14%, path-16 2.50%; raw13 one-hop 55.71%, path-8 4.29%. These results do not show robust improvement in cross-coordinate transformations. Uniform random endpoint guess probability is 1/49≈2.04% (illustrative, not a measured random baseline). The Gram identity is the principal useful result, independent of these negative model comparisons. A learned or context-dependent metric could be tested later; do not infer new knowledge from a deterministic coordinate transform.

## 5. Reproduction and archive

`node scripts/raan/experiment-0008c.mjs > raan-0008c-rerun.json`

Optional fixture (local/coupled/all) followed by mode names permits batches. Source derived from parent 0008B source blob 89e13c78c0778bb212eec89401e622e5c59917ac. Same campaign function executed in available JS runtime across four 30-run batches; aggregate recomputed from complete records. Eleven check groups passed; maximum finite-difference discrepancy 3.48601e-11. Six parent aggregate replays exact. Raw files preserve per-seed weights, phase metrics, checkpoints and resource counters; summary contains geometry verification, factorial effects, paired comparisons and manifest.

- [Summary and raw-run manifest](experiment-0008c-results.json)
- [experiment-0008c-runs-local-single.json](experiment-0008c-runs-local-single.json) (30 runs)
- [experiment-0008c-runs-local-double.json](experiment-0008c-runs-local-double.json) (30 runs)
- [experiment-0008c-runs-coupled-single.json](experiment-0008c-runs-coupled-single.json) (30 runs)
- [experiment-0008c-runs-coupled-double.json](experiment-0008c-runs-coupled-double.json) (30 runs)

Limitations: fixed known coordinate codebook, synthetic related tasks, five seeds, no learned embeddings or natural-language evaluation, no independent confirmation, no significance claim. Numeric weight counts and estimated products are not peak memory or measured throughput. Standalone Node and owner hardware execution unverified. Final weights, not optimizer checkpoints. Next 0008D: rotations × reversible stages, matched controls and independent treatment of frame transformation versus inversion. Other pairwise studies remain pending.
