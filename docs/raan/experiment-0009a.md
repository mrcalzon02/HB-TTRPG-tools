# RAAN-0009A — Independent graph instances, bilinear cross-coordinate features and bidirectional verification

Date: 2026-12-07 Alaska. Parent [0008H](experiment-0008h.md), checkpoint 5b2be96a50f235e3d34f677607b68d14f2976a7f. [Prespecified protocol](experiment-0009a-protocol.md) committed before the run at c14c5b1f0507be66840e8f1be929096e243995be. Research-only, no LCI runtime or deployment change.

## Design and scope

Five new seeds [601,727,839,947,1061], three graph families per seed on a 9×9 torus (81 concepts), four relation IDs. Two relations shift x and two y, assigned in shuffled order; local relation uses randomly signed offset 1–4, shear relation uses signed other-axis index plus offset 1–4 modulo nine. Random negative-control graph uses independently shuffled permutations per relation. All maps are bijective. These are newly generated graph instances, but geometric families are similar to prior task families and deliberately favorable to the proposed features. No zero-shot transfer: each head fits observed edges of its new graph.

Split entire concept IDs into 60 training-eligible, 10 validation, 11 test. Train only on edges with both endpoints training-eligible (172–186 per graph), validation on edges incident to validation but no test node (58–68), test on all edges incident to a test node (74–86). Test concepts absent from both ends of every training and validation edge; their supplied coordinates and full concept codebook are known. Reverse training uses the same training edges reversed and original relation IDs. No supplied inverse relation map or teacher parameters in either head. Test first edges sampled with replacement, 112 path probes per graph; additional independent relation IDs, depths 4/8/16. Later path edges may have been observed during training. One-hop metrics cover all test edges. Metrics average per-seed rates rather than pooling unequal test edge counts.

Six architectures fitted in both directions: additive tanh11, multiplicative tanh11, additive tanh24 (450 full-batch Adam steps, learning rate .015, analytic gradients), relation-conditioned affine, duplicate-feature and cross-coordinate bilinear maps (per-relation ridge regression, lambda 1e-5; bias regularized). Same seed initialization for equal-width additive/product heads; different width scales and independent forward/backward seeds. Duplicate and bilinear each store 144 weights/head. No selection or hyperparameter tuning on test. Neural and ridge solvers are not equal computation.

## Why the bilinear map works here

Represent a concept by (cos a, sin a, cos b, sin b). Append four cross-products (cos a cos b, cos a sin b, sin a cos b, sin a sin b). A shear a' = a ± b + theta, b'=b (or the symmetric other-axis case) can be expressed as a linear map in these eight features using the elementary sine/cosine addition identities. For example cos(a+b) = cos a cos b − sin a sin b, sin(a+b) = sin a cos b + cos a sin b. Coefficients of the relation-conditioned affine map are fitted from observed edges; no true shear parameters are supplied. The inverse of a single shear has the same functional form. Plain duplicated features cannot represent these interaction terms. Local translations already fit the simpler 80-weight affine family. This is a structured inductive bias and conventional feature regression, not a novel proof of universal learning capacity or evidence that nested cosines alone discover relationships. More complicated compositions may require other features; arbitrary permutations are not determined by this geometry.

## Direct continuous traversal

Five-seed means. Input-test/target-test strata are queries where that endpoint is among the 11 held-out concepts; these strata overlap for edges with two held-out endpoints. Decode only at final endpoint, no intermediate snapping.

| Graph family | Model | Direction | Weights/head | One-hop MSE | One-hop acc | Unseen input acc | Unseen target acc | Path-8 | Path-16 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| local | add11 | forward | 147 | 0.006313 | 100.00% | 100.00% | 100.00% | 74.82% | 55.71% |
| local | add11 | reverse | 147 | 0.004823 | 100.00% | 100.00% | 100.00% | 79.82% | 51.25% |
| local | product11 | forward | 147 | 0.000402 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| local | product11 | reverse | 147 | 0.000358 | 100.00% | 100.00% | 100.00% | 100.00% | 99.64% |
| local | add24 | forward | 316 | 0.000904 | 100.00% | 100.00% | 100.00% | 100.00% | 96.61% |
| local | add24 | reverse | 316 | 0.000839 | 100.00% | 100.00% | 100.00% | 99.46% | 98.04% |
| local | affine | forward | 80 | 1.351e-13 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| local | affine | reverse | 80 | 1.351e-13 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| local | duplicate | forward | 144 | 3.376e-14 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| local | duplicate | reverse | 144 | 3.376e-14 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| local | bilinear | forward | 144 | 1.867e-13 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| local | bilinear | reverse | 144 | 1.867e-13 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| shear | add11 | forward | 147 | 0.120884 | 45.14% | 40.45% | 50.00% | 2.14% | 0.54% |
| shear | add11 | reverse | 147 | 0.133356 | 39.76% | 41.36% | 36.36% | 2.32% | 1.43% |
| shear | product11 | forward | 147 | 0.133961 | 44.12% | 41.36% | 47.27% | 2.32% | 1.79% |
| shear | product11 | reverse | 147 | 0.138164 | 36.17% | 39.55% | 35.45% | 2.32% | 1.61% |
| shear | add24 | forward | 316 | 0.018326 | 95.13% | 95.00% | 95.00% | 19.29% | 2.50% |
| shear | add24 | reverse | 316 | 0.020135 | 94.63% | 95.00% | 95.00% | 20.18% | 4.64% |
| shear | affine | forward | 80 | 0.306144 | 2.87% | 1.82% | 3.18% | 1.07% | 1.43% |
| shear | affine | reverse | 80 | 0.301863 | 4.41% | 3.18% | 5.45% | 1.79% | 0.89% |
| shear | duplicate | forward | 144 | 0.306144 | 2.87% | 1.82% | 3.18% | 1.07% | 1.43% |
| shear | duplicate | reverse | 144 | 0.301863 | 4.41% | 3.18% | 5.45% | 1.79% | 0.89% |
| shear | bilinear | forward | 144 | 4.140e-13 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| shear | bilinear | reverse | 144 | 4.086e-13 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| random | add11 | forward | 147 | 0.701602 | 0.95% | 1.82% | 0.00% | 0.36% | 0.89% |
| random | add11 | reverse | 147 | 0.720574 | 1.43% | 1.82% | 1.82% | 1.25% | 0.71% |
| random | product11 | forward | 147 | 0.747910 | 0.72% | 0.45% | 0.91% | 0.36% | 1.43% |
| random | product11 | reverse | 147 | 0.745067 | 0.72% | 0.45% | 0.91% | 1.61% | 1.79% |
| random | add24 | forward | 316 | 1.020623 | 1.68% | 2.27% | 0.91% | 2.68% | 0.36% |
| random | add24 | reverse | 316 | 1.043921 | 1.67% | 2.27% | 0.91% | 0.71% | 1.96% |
| random | affine | forward | 80 | 0.563887 | 1.20% | 0.91% | 1.36% | 0.89% | 1.43% |
| random | affine | reverse | 80 | 0.567680 | 1.67% | 1.36% | 1.82% | 1.25% | 2.32% |
| random | duplicate | forward | 144 | 0.563887 | 1.20% | 0.91% | 1.36% | 0.89% | 1.43% |
| random | duplicate | reverse | 144 | 0.567680 | 1.67% | 1.36% | 1.82% | 1.25% | 2.32% |
| random | bilinear | forward | 144 | 0.626371 | 0.24% | 0.45% | 0.00% | 1.61% | 1.25% |
| random | bilinear | reverse | 144 | 0.631395 | 0.96% | 0.00% | 1.82% | 1.79% | 1.79% |

All five shear graph instances: bilinear direct reaches 100% one-hop, unseen input, unseen target, eight-hop and sixteen-hop in both directions. Mean one-hop MSE forward 4.140e-13 and reverse 4.086e-13. Matched duplicate controls fail, and wider neural control has high one-hop accuracy (~95%) but poor continuous sixteen-hop (2.50% forward and 4.64% reverse). The bilinear map solves this family even without replay, so there is no measurable extra endpoint benefit from bidirectional verification on the bilinear ceiling. Do not attribute the whole success to the combined architecture. A single head suffices for one-direction direct inference; two heads are needed for learned bidirectional verification.

Local affine also reaches 100% at all depths and both directions, with fewer weights than bilinear. Product11 preserves earlier local advantage over additive11; no need for more features if the relationship is linear. Random permutation graphs remain near low chance-level endpoint accuracy (~1/81 uniform unrestricted guess, not a measured random baseline and not conditional on bijection constraints). None of these models infers arbitrary unobserved edges from unrelated coordinates. A stronger permutation-aware baseline could exclude already used outputs and apply assignment constraints; not included in this tranche. Observed-edge lookup abstains on all test edges by construction (zero coverage, not incorrect confident predictions). Nearest training-input neighbor has zero one-hop exact accuracy because, for a bijection, its observed destination cannot be the missing destination for that relation; this baseline is intentionally simple and weak. Full known graph oracle would score 100% but receives hidden target adjacency, so is not a learned comparator.

## Bidirectional candidate verification

Given proposal p=F(x,r), candidate y, reverse model B, replay ranks ||B(y,r)-x||², cross-match ranks 0.5||p-y||²+0.5||B(y,r)-x||². Symmetric reverse use. Snap selects nearest codebook coordinate. Candidate sets either nearest four to proposal or all 81, with identical scoring for bounded and exhaustive comparisons. Discrete modes snap each hop; direct remains continuous. No weight updates, no target truth in score. Cache the two heads' predictions for all known codebook inputs and build prediction-derived routing tables; the source contains no held-out true adjacency in these tables. Ground truth is used only for split generation and evaluation.

| Shear model | Direction | Policy | One hop | Top-4 proposal coverage | Path-8 | Path-16 |
|---|---|---|---:|---:|---:|---:|
| add11 | forward | snap | 45.14% | 80.06% | 5.00% | 0.89% |
| add11 | forward | replay4 | 49.58% | 80.06% | 6.79% | 2.68% |
| add11 | forward | cross4 | 54.53% | 80.06% | 11.79% | 3.75% |
| add11 | forward | replay81 | 43.24% | 80.06% | 4.11% | 2.14% |
| add11 | forward | cross81 | 56.36% | 80.06% | 12.50% | 4.64% |
| add11 | reverse | snap | 39.76% | 76.91% | 4.82% | 1.61% |
| add11 | reverse | replay4 | 51.41% | 76.91% | 7.68% | 3.04% |
| add11 | reverse | cross4 | 55.78% | 76.91% | 10.54% | 2.50% |
| add11 | reverse | replay81 | 47.33% | 76.91% | 7.14% | 2.68% |
| add11 | reverse | cross81 | 58.65% | 76.91% | 12.32% | 3.21% |
| product11 | forward | snap | 44.12% | 77.27% | 6.07% | 2.14% |
| product11 | forward | replay4 | 44.21% | 77.27% | 6.61% | 3.04% |
| product11 | forward | cross4 | 46.91% | 77.27% | 8.04% | 3.04% |
| product11 | forward | replay81 | 37.70% | 77.27% | 4.82% | 1.61% |
| product11 | forward | cross81 | 46.13% | 77.27% | 7.86% | 2.86% |
| product11 | reverse | snap | 36.17% | 72.74% | 4.46% | 1.79% |
| product11 | reverse | replay4 | 44.56% | 72.74% | 7.50% | 2.14% |
| product11 | reverse | cross4 | 42.67% | 72.74% | 6.96% | 1.79% |
| product11 | reverse | replay81 | 40.22% | 72.74% | 5.54% | 1.61% |
| product11 | reverse | cross81 | 44.24% | 72.74% | 7.86% | 2.68% |
| add24 | forward | snap | 95.13% | 99.75% | 83.04% | 73.39% |
| add24 | forward | replay4 | 98.98% | 99.75% | 95.71% | 93.04% |
| add24 | forward | cross4 | 99.24% | 99.75% | 96.43% | 94.64% |
| add24 | forward | replay81 | 97.20% | 99.75% | 88.21% | 83.21% |
| add24 | forward | cross81 | 99.24% | 99.75% | 96.43% | 94.64% |
| add24 | reverse | snap | 94.63% | 99.24% | 85.18% | 75.18% |
| add24 | reverse | replay4 | 97.44% | 99.24% | 91.43% | 86.79% |
| add24 | reverse | cross4 | 99.24% | 99.24% | 96.61% | 93.21% |
| add24 | reverse | replay81 | 95.91% | 99.24% | 86.96% | 81.07% |
| add24 | reverse | cross81 | 99.24% | 99.24% | 96.96% | 93.75% |
| bilinear | forward | snap | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | forward | replay4 | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | forward | cross4 | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | forward | replay81 | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | forward | cross81 | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | reverse | snap | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | reverse | replay4 | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | reverse | cross4 | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | reverse | replay81 | 100.00% | 100.00% | 100.00% | 100.00% |
| bilinear | reverse | cross81 | 100.00% | 100.00% | 100.00% | 100.00% |

Wider additive24: forward snap 73.39% path-16, replay4 93.04%, cross4 94.64%; reverse snap 75.18%, replay4 86.79%, cross4 93.21%. Continuous path-16 2.50%/4.64%. Both discretization and cross-match contribute; compare against snap rather than direct alone. Exhaustive cross81 equals forward cross4 and slightly exceeds reverse cross4 (93.75% vs 93.21% path-16); same-score control fixes the confounding of the earlier 0008E comparison with exhaustive forward-only replay. Bounded method scores 4 rather than 81 opposite-head candidates (95.06% fewer logical candidate scores, not a runtime ratio). Small models' low shortlist coverage and forward/reverse model errors still limit corrective inference. Bilinear needs neither snapping nor replay here, so use the simplest adequate model.

| Direction | Cross4 path-16 versus | Difference | Paired wins | Ties |
|---|---|---:|---:|---:|
| forward | snap | 21.25 pp | 4/5 | 1/5 |
| forward | replay4 | 1.61 pp | 3/5 | 2/5 |
| forward | cross81 | 0.00 pp | 0/5 | 5/5 |
| reverse | snap | 18.04 pp | 4/5 | 1/5 |
| reverse | replay4 | 6.43 pp | 2/5 | 3/5 |
| reverse | cross81 | -0.54 pp | 0/5 | 4/5 |

## Resource accounting

| Model | Weights/head | Two-head FP64 weight bytes | Dense weight products/call | Additional feature/gate products |
|---|---:|---:|---:|---:|
| add11 | 147 | 2352 | 132 | 0 |
| product11 | 147 | 2352 | 132 | 11 |
| add24 | 316 | 5056 | 288 | 0 |
| affine | 80 | 1280 | 16 | 0 |
| duplicate | 144 | 2304 | 32 | 0 |
| bilinear | 144 | 2304 | 32 | 4 |

Partial counts: affine/duplicate/bilinear count feature coefficients times input coordinates excluding bias and relation selection; code evaluates bias via multiplication by one in regression predict. Neural counts include dense one-hot relation products. Nonlinearities, adds, sorting, decoding and training solver costs excluded. Bilinear 144 weights/head vs 316 for add24, 54.43% fewer raw weights; 36 counted weight/feature products vs 288 dense products before nonlinearities. Codebook 2592 raw FP64 bytes, both-head prediction cache 20,736 bytes, compact uint16 two-direction discrete table per policy 1296 bytes if encoded (actual JS arrays not measured); candidate rank metadata and temporary buffers additional. Actual harness precomputes all policy tables, including exhaustive scores. Uncached cross4 would use one proposal and four opposite-head predictions plus codebook distance search; allcross uses 81 opposite predictions. Precomputed lookup avoids neural calls on covered codebook queries at storage/setup cost. No actual wall time, FLOPs, RSS, memory savings or sub-GB target proof.

## Verification and records

90 fitted model pairs, 180 heads total: 90 neural heads (40,500 full-batch optimizer steps), 90 ridge heads (360 per-relation matrix fits). 216 family/model/direction/policy aggregate cells, 1080 paired-seed inference evaluations of learned policies, plus observed-lookup/nearest controls. Assert bijection, split disjointness, finite outputs and run coverage. Neural gradient finite differences maximum 3.320852e-11; ridge normal-equation residual maximum 1.065814e-14. Full source executed in available JS runtime; standalone Node or physical runners not verified. Raw records include graph maps, splits, test paths, weights and metrics, not resumable optimizer moments or per-path predictions.

`node scripts/raan/experiment-0009a.mjs > raan-0009a-rerun.json`

- [Prespecified protocol](experiment-0009a-protocol.md)
- [Executable source](../../scripts/raan/experiment-0009a.mjs)
- [Summary, paired comparisons and raw manifest](experiment-0009a-results.json)
- [experiment-0009a-runs-local.json](experiment-0009a-runs-local.json)
- [experiment-0009a-runs-shear.json](experiment-0009a-runs-shear.json)
- [experiment-0009a-runs-random.json](experiment-0009a-runs-random.json)

Limitations: synthetic graphs with supplied coordinate embeddings, favorable algebraic features, per-graph retraining, fixed hyperparameters, five seeds, no significance or external semantic generalization claim. The negative permutation control exposes the boundary. No target-hardware verification. No production promotion.

## Next 0009B — Relation compositionality and semantic-like association

Prespecify fresh synthetic tasks not expressible as a single known shear: composed relations, independent categorical attributes, multi-valued associations and missing/unreachable outcomes. Test generalization to held-out combinations and entirely held-out entities, compare structured features against dense and simple symbolic/observed-graph retrieval, incorporate explicit ambiguity/abstention. Add evidence that semantic attributes and graph structure, rather than arbitrary coordinate geometry, are responsible for performance. Test candidate scoring on matched sets and confidence on validation. Subsequent 0009C: context filtering with unknown persistence/noise regimes; 0009D: conditional computation and resource benchmarks on selected candidate models. Do not combine all rejected mechanisms merely because pairwise investigation is complete.
