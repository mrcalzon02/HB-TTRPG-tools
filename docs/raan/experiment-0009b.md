# RAAN-0009B — Categorical associations, composed relations and ambiguous answer sets

Date: 2026-12-07 Alaska. Parent [0009A](experiment-0009a.md), checkpoint 64f1b1cfde29b009368c708352f1c1c7fb05afb8. [Prespecified protocol](experiment-0009b-protocol.md) committed at 940acb317800096883338d615fad58611b2b24fd before execution. Research-only, no LCI runtime changes.

## Fixture and methods

Five new seeds [1201,1303,1427,1543,1699], 64 entities (all combinations of three independent four-valued categorical attributes); 44 training entities, 8 validation, 12 test. All individual categorical values present in training. Train on all labels of train×train pairs for four directed relations, not any labels involving unseen entities; 7,744 eligible labeled pairs per graph, sampled with replacement. Both positive and negative labels observed within that submatrix. Relation 0 permutes first attribute, retains other attributes. Relation 1 conditionally permutes second attribute given first. Relation 2 branches to two third-attribute values, permutes second, retains first, with one first-attribute category blocked. Relation 3 maps third attribute conditionally on first and second, with one first-attribute and two second-attribute values eligible (eight source entities in full graph). Rule parameters generated per seed, hidden from learners. Permuted negative-control family independently permutes each relation's target IDs, preserving outgoing cardinalities and source gates while destroying meaningful target-attribute structure. This may leave predictable degrees, not necessarily fully random presence. All ten graph instances fit independently.

Fit five binary membership scorers per graph. Sparse relation-specific logistic models use one-hot source and target attributes and intercept (25 values/relation); add three same-attribute source/target conjunctions (48 possible indicators/relation); add six ordered distinct source attribute plus source/target second-attribute triple conjunctions (384 possible indicators/relation). Actual per-query active binary features 7,10,16 respectively. Generic feature definitions do not supply actual relation permutations, but match some synthetic teacher structures. Dense tanh 16 and 56 heads use 28 one-hot input values (24 attributes+4 relation ID), sigmoid output, seven active input indicators. All use balanced minibatches of 32 (four positives and four negatives per relation), 1200 Adam steps at .02, same sampled schedule across models in each seed/fixture. Sparse models zero initialize, dense random fan-scaled initialization. All use FP64. Balanced sampling does not yield naturally calibrated probability estimates; threshold is decision policy, not truth probability. Training positive counts for rare relation range 3–7 across graphs (4–6 structured). Repeated sampling cannot create new positive evidence.

Symbolic baseline learns allowed target-attribute sets independently using zero, one or two source attributes. For each relation and target attribute, select subset minimizing number of negative training pairs allowed while allowing all observed positives; ties favor smaller subset then deterministic order. Unknown antecedents allow all values. This simple rule inducer has no explicit source-eligibility gate, so not a strong general symbolic baseline; it is not given hidden teacher parameters. Observed-edge lookup uses train×train positive edges only and abstains at every unseen query start. Full graph oracle diagnostic has hidden truth. Reverse uses transposed membership scores, not a separately trained backward head.

Validation calibrates a common threshold per model and direction over the prespecified twelve values maximizing primitive macro set F1 (empty/empty=1), then exact and higher threshold. Only validation query entities and non-test candidate pool (52). Test queries are 12 entirely unseen attribute combinations; candidate pool all 64. Calibration has different candidate pool and true set sizes than test; no threshold selection on test. For each direction, 48 primitive queries and 72 composition queries per graph. Compose predicted adjacency by union of reachable candidate sets (no true intermediate edges), sequences [0,1], [1,2], [2,3], [3,0], [0,1,2], [2,1,3]; reverse uses transposed edges and reverse relation order. Composition not trained or calibrated separately.

## Results

Five-seed mean rates, not pooled queries. F1 is mean per-query set overlap; empty/empty is scored 1. Precision/recall micro within each seed then averaged; undefined if denominator zero (raw records retain counts and null). Exact set requires all and only true endpoints; empty specificity = fraction of true-empty queries returning empty. Thresholded empty output is not proof of absence. Lookup raw empty-set agreement is not actual knowledge or answer coverage; its abstention-aware answered_exact is zero in all cases. Oracle is diagnostic, not a learned comparator.

| Family | Model | Direction | Weights | Primitive F1 | Exact | Precision | Recall | Empty specificity | Multi exact | Composed F1 | Composed exact |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| structured | additive | forward | 100 | 31.40% | 29.58% | 5.38% | 12.08% | 100.00% | 0.00% | 50.02% | 49.44% |
| structured | additive | reverse | 100 | 30.35% | 29.58% | 4.00% | 7.45% | 100.00% | 0.00% | 55.26% | 54.72% |
| structured | pair | forward | 292 | 84.78% | 75.42% | 71.27% | 90.83% | 100.00% | 100.00% | 77.19% | 61.11% |
| structured | pair | reverse | 292 | 84.08% | 72.92% | 71.00% | 89.45% | 100.00% | 92.22% | 76.22% | 57.50% |
| structured | conditional | forward | 1828 | 79.17% | 67.50% | 72.45% | 83.79% | 100.00% | 76.84% | 75.25% | 66.11% |
| structured | conditional | reverse | 1828 | 78.65% | 67.92% | 70.62% | 85.08% | 90.91% | 76.22% | 78.32% | 60.83% |
| structured | dense16 | forward | 481 | 51.63% | 33.75% | 35.55% | 57.85% | 89.07% | 2.86% | 50.58% | 42.50% |
| structured | dense16 | reverse | 481 | 53.57% | 38.75% | 37.60% | 51.87% | 96.67% | 0.00% | 62.16% | 55.00% |
| structured | dense56 | forward | 1681 | 64.11% | 51.67% | 58.64% | 61.63% | 98.75% | 28.93% | 64.17% | 54.72% |
| structured | dense56 | reverse | 1681 | 62.72% | 50.42% | 56.55% | 60.62% | 96.25% | 16.67% | 66.16% | 56.11% |
| structured | symbolic | forward | — | 64.60% | 59.17% | 40.78% | 92.58% | 0.00% | 58.82% | 39.70% | 34.72% |
| structured | symbolic | reverse | — | 79.53% | 70.42% | 57.43% | 84.30% | 73.66% | 0.00% | 71.01% | 59.72% |
| structured | lookup | forward | — | 29.58% | 29.58% | — | 0.00% | 100.00% | 0.00% | 55.00% | 55.00% |
| structured | lookup | reverse | — | 29.58% | 29.58% | — | 0.00% | 100.00% | 0.00% | 55.00% | 55.00% |
| structured | oracle | forward | — | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| structured | oracle | reverse | — | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| permuted | additive | forward | 100 | 29.86% | 29.58% | 7.69% | 0.48% | 100.00% | 0.00% | 49.72% | 49.72% |
| permuted | additive | reverse | 100 | 26.67% | 26.67% | 0.00% | 0.00% | 91.35% | 0.00% | 54.17% | 54.17% |
| permuted | pair | forward | 292 | 29.58% | 29.58% | 0.00% | 0.00% | 100.00% | 0.00% | 49.72% | 49.72% |
| permuted | pair | reverse | 292 | 25.83% | 25.83% | 0.00% | 0.00% | 88.49% | 0.00% | 53.89% | 53.89% |
| permuted | conditional | forward | 1828 | 29.95% | 29.58% | 10.23% | 0.98% | 100.00% | 0.00% | 47.34% | 46.67% |
| permuted | conditional | reverse | 1828 | 28.54% | 28.33% | 5.00% | 0.53% | 97.03% | 0.00% | 54.17% | 54.17% |
| permuted | dense16 | forward | 481 | 29.78% | 28.75% | 1.53% | 3.93% | 97.08% | 0.00% | 46.77% | 46.39% |
| permuted | dense16 | reverse | 481 | 26.79% | 26.67% | 2.00% | 0.45% | 92.09% | 0.00% | 52.68% | 52.50% |
| permuted | dense56 | forward | 1681 | 30.81% | 29.58% | 2.63% | 2.69% | 100.00% | 0.00% | 48.42% | 47.78% |
| permuted | dense56 | reverse | 1681 | 26.67% | 26.67% | 0.00% | 0.00% | 91.86% | 0.00% | 53.89% | 53.89% |
| permuted | symbolic | forward | — | 1.51% | 0.00% | 0.90% | 12.35% | 0.00% | 0.00% | 1.73% | 0.00% |
| permuted | symbolic | reverse | — | 7.45% | 5.00% | 1.32% | 13.69% | 17.36% | 0.00% | 10.13% | 7.78% |
| permuted | lookup | forward | — | 29.58% | 29.58% | — | 0.00% | 100.00% | 0.00% | 49.72% | 49.72% |
| permuted | lookup | reverse | — | 29.17% | 29.17% | — | 0.00% | 100.00% | 0.00% | 54.17% | 54.17% |
| permuted | oracle | forward | — | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| permuted | oracle | reverse | — | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |

Structured forward pair model reaches 84.78% primitive F1, 75.42% exact, 90.83% recall, 71.27% precision, 77.19% composition F1. It outperforms additive on both primitive and composition F1 in all five seeds in both directions. Pair model has 292 weights (2,336 raw FP64 bytes), 82.63% fewer than 1,681-weight dense56; no equal-compute or process-memory claim. Conditional model has more features/weights (1,828) and lower mean primitive F1 than pair in both directions. Conditional versus dense56 wins primitive and composition F1 in all five seeds in both directions. Conditional forward composition has higher exact set (66.11% vs pair 61.11%) and precision (54.97% vs 40.89%) but lower recall and F1. Reverse conditional composition F1 78.32% vs pair 76.22%, only 2/5 paired wins; no universal preference. Added capacity can help represent conditional rules, but limited training examples and common thresholds can limit generalization. No causal claim that parameter count alone explains performance.

### Relation-specific evidence and rare associations

| Model | Direction | Relation | Nonempty queries pooled | Exact set | Precision | Mean nonempty recall | Pooled true hits / targets | Empty specificity |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| additive | forward | 0 | 60 | 0.00% | 0.00% | 0.00% | 0/60 | — |
| additive | forward | 1 | 60 | 0.00% | 16.67% | 1.67% | 1/60 | — |
| additive | forward | 2 | 42 | 30.00% | 5.21% | 24.52% | 21/84 | 100.00% |
| additive | forward | 3 | 7 | 88.33% | 9.72% | 50.00% | 4/7 | 100.00% |
| additive | reverse | 0 | 60 | 0.00% | 0.00% | 0.00% | 0/60 | — |
| additive | reverse | 1 | 60 | 0.00% | 2.17% | 1.67% | 1/60 | — |
| additive | reverse | 2 | 42 | 30.00% | 3.43% | 11.07% | 12/84 | 100.00% |
| additive | reverse | 3 | 7 | 88.33% | 11.67% | 37.50% | 3/7 | 100.00% |
| pair | forward | 0 | 60 | 100.00% | 100.00% | 100.00% | 60/60 | — |
| pair | forward | 1 | 60 | 13.33% | 39.19% | 76.67% | 46/60 | — |
| pair | forward | 2 | 42 | 100.00% | 100.00% | 100.00% | 84/84 | 100.00% |
| pair | forward | 3 | 7 | 88.33% | 11.11% | 12.50% | 1/7 | 100.00% |
| pair | reverse | 0 | 60 | 100.00% | 100.00% | 100.00% | 60/60 | — |
| pair | reverse | 1 | 60 | 8.33% | 36.02% | 75.00% | 45/60 | — |
| pair | reverse | 2 | 42 | 95.00% | 98.26% | 99.05% | 83/84 | 100.00% |
| pair | reverse | 3 | 7 | 88.33% | 16.67% | 12.50% | 1/7 | 100.00% |
| conditional | forward | 0 | 60 | 73.33% | 85.64% | 81.67% | 49/60 | — |
| conditional | forward | 1 | 60 | 25.00% | 51.39% | 78.33% | 47/60 | — |
| conditional | forward | 2 | 42 | 83.33% | 90.64% | 96.21% | 81/84 | 100.00% |
| conditional | forward | 3 | 7 | 88.33% | 0.00% | 0.00% | 0/7 | 100.00% |
| conditional | reverse | 0 | 60 | 76.67% | 94.18% | 83.33% | 50/60 | — |
| conditional | reverse | 1 | 60 | 31.67% | 50.54% | 78.33% | 47/60 | — |
| conditional | reverse | 2 | 42 | 85.00% | 91.02% | 97.94% | 82/84 | 100.00% |
| conditional | reverse | 3 | 7 | 78.33% | 0.00% | 0.00% | 0/7 | 88.18% |
| dense16 | forward | 0 | 60 | 20.00% | 47.78% | 71.67% | 43/60 | — |
| dense16 | forward | 1 | 60 | 8.33% | 21.84% | 41.67% | 25/60 | — |
| dense16 | forward | 2 | 42 | 26.67% | 41.99% | 64.27% | 54/84 | 81.67% |
| dense16 | forward | 3 | 7 | 80.00% | 0.00% | 0.00% | 0/7 | 91.00% |
| dense16 | reverse | 0 | 60 | 26.67% | 45.72% | 63.33% | 38/60 | — |
| dense16 | reverse | 1 | 60 | 10.00% | 27.02% | 41.67% | 25/60 | — |
| dense16 | reverse | 2 | 42 | 31.67% | 41.86% | 57.28% | 48/84 | 90.00% |
| dense16 | reverse | 3 | 7 | 86.67% | 0.00% | 0.00% | 0/7 | 98.00% |
| dense56 | forward | 0 | 60 | 46.67% | 76.60% | 63.33% | 38/60 | — |
| dense56 | forward | 1 | 60 | 25.00% | 47.45% | 51.67% | 31/60 | — |
| dense56 | forward | 2 | 42 | 48.33% | 62.71% | 74.31% | 61/84 | 100.00% |
| dense56 | forward | 3 | 7 | 86.67% | 0.00% | 0.00% | 0/7 | 98.18% |
| dense56 | reverse | 0 | 60 | 50.00% | 76.70% | 65.00% | 39/60 | — |
| dense56 | reverse | 1 | 60 | 23.33% | 44.20% | 45.00% | 27/60 | — |
| dense56 | reverse | 2 | 42 | 45.00% | 57.60% | 75.34% | 61/84 | 100.00% |
| dense56 | reverse | 3 | 7 | 83.33% | 0.00% | 0.00% | 0/7 | 94.70% |
| symbolic | forward | 0 | 60 | 100.00% | 100.00% | 100.00% | 60/60 | — |
| symbolic | forward | 1 | 60 | 96.67% | 93.33% | 100.00% | 60/60 | — |
| symbolic | forward | 2 | 42 | 40.00% | 33.90% | 87.17% | 73/84 | 0.00% |
| symbolic | forward | 3 | 7 | 0.00% | 0.39% | 25.00% | 2/7 | 0.00% |
| symbolic | reverse | 0 | 60 | 100.00% | 100.00% | 100.00% | 60/60 | — |
| symbolic | reverse | 1 | 60 | 95.00% | 96.00% | 100.00% | 60/60 | — |
| symbolic | reverse | 2 | 42 | 0.00% | 36.54% | 69.89% | 57/84 | 0.00% |
| symbolic | reverse | 3 | 7 | 86.67% | 0.00% | 0.00% | 0/7 | 98.00% |

Pair reaches exact forward sets for every relation-0 and relation-2 query, including all forward two-answer sets; reverse multi-answer exact 92.22% overall. Conditional relation 1 remains difficult: pair forward exact 13.33%, conditional 25.00%, while simple symbolic induction 96.67%. Symbolic model recovers independent conditional mappings but overpredicts for gated relations; its forward empty specificity is zero. A learned gate or source-existence rule is an important separate control, not a reason to claim symbolic inference generally inferior. Rare relation 3 contributes seven nonempty test queries pooled across seeds per direction. Pair forward mean nonempty recall 12.5% (1/7 pooled true target hits); conditional and dense56 zero. High rare-relation aggregate F1 is primarily empty-query credit, not rare knowledge. Preserve rare-positive support and evaluate recall separately, consider more independently observed rare examples and explicitly calibrated existence/answer-size policies in next experiments.

### Compositions

| Model | Direction | Depth-2 F1 | Depth-3 F1 | Precision | Recall | Multi recall | Empty specificity |
|---|---|---:|---:|---:|---:|---:|---:|
| additive | forward | 46.19% | 57.66% | 5.33% | 4.56% | 6.16% | 89.72% |
| additive | reverse | 52.27% | 61.25% | 6.30% | 5.53% | 6.67% | 99.51% |
| pair | forward | 76.67% | 78.25% | 40.89% | 75.58% | 75.75% | 98.97% |
| pair | reverse | 75.15% | 78.36% | 34.78% | 73.90% | 71.96% | 100.00% |
| conditional | forward | 76.00% | 73.76% | 54.97% | 70.45% | 73.13% | 94.83% |
| conditional | reverse | 76.64% | 81.68% | 45.87% | 80.38% | 85.29% | 94.14% |
| dense16 | forward | 53.07% | 45.59% | 19.33% | 52.70% | 52.87% | 75.61% |
| dense16 | reverse | 60.02% | 66.45% | 16.62% | 43.69% | 42.67% | 97.22% |
| dense56 | forward | 64.51% | 63.48% | 34.37% | 46.91% | 49.26% | 92.50% |
| dense56 | reverse | 63.78% | 70.91% | 28.65% | 48.79% | 52.90% | 95.70% |
| symbolic | forward | 42.03% | 35.03% | 22.15% | 88.66% | 87.29% | 0.00% |
| symbolic | reverse | 76.14% | 60.75% | 31.26% | 70.20% | 58.98% | 79.87% |
| lookup | forward | 52.50% | 60.00% | — | 0.00% | 0.00% | 100.00% |
| lookup | reverse | 52.08% | 60.83% | — | 0.00% | 0.00% | 100.00% |
| oracle | forward | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| oracle | reverse | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |

Pair forward composed F1 77.19% with 40.89% precision and 75.58% recall. Additional spurious intermediate edges accumulate into many possible endpoints. Symbolic model forward composed recall 88.66% but precision 22.15% and zero empty specificity; unrestricted backoff is especially damaging to composition. Raw observed-edge lookup F1 55% for structured composed queries because 55% have empty truth, yet no query is answered and no nonempty target recovered. Do not confuse F1 for empty sets with verified abstention or absence. Evaluate known missing data, confirmed no-answer and model uncertainty as distinct states in a later benchmark.

Permuted family destroys target structure; learned models have near-zero nonempty recall despite sometimes respectable macro F1 due empty sets. Pair forward/reverse micro recall zero; conditional ~0.98%/0.53%; dense56 ~2.69%/0%. This is not recoverable arbitrary information. A true context-dependent missing-evidence baseline and permutation-aware negative control would be useful extensions.

### Paired comparisons and candidate truncation

| Direction | Variant | Control | Primitive F1 change | Wins | Composed F1 change | Wins |
|---|---|---|---:|---:|---:|---:|
| forward | pair | additive | 53.38 pp | 5/5 | 27.18 pp | 5/5 |
| forward | conditional | pair | -5.60 pp | 1/5 | -1.94 pp | 2/5 |
| forward | conditional | dense56 | 15.06 pp | 5/5 | 11.08 pp | 5/5 |
| forward | conditional | symbolic | 14.58 pp | 5/5 | 35.56 pp | 5/5 |
| forward | dense56 | dense16 | 12.49 pp | 5/5 | 13.59 pp | 4/5 |
| reverse | pair | additive | 53.73 pp | 5/5 | 20.95 pp | 5/5 |
| reverse | conditional | pair | -5.43 pp | 2/5 | 2.10 pp | 2/5 |
| reverse | conditional | dense56 | 15.94 pp | 5/5 | 12.16 pp | 5/5 |
| reverse | conditional | symbolic | -0.87 pp | 3/5 | 7.31 pp | 5/5 |
| reverse | dense56 | dense16 | 9.14 pp | 4/5 | 3.99 pp | 4/5 |

Top-eight truncation uses the identical calibrated threshold and scores but retains at most eight candidates per primitive step. Structured pair, conditional, and dense56 have exactly the same mean primitive and composition F1 under full and top8 (see raw per-seed metrics and paired results); other models show minor changes. This is an output fanout cap, not a proposal shortlist computation benefit: all 64 candidates are scored in harness. Not an independent opposite-head replay experiment. All metrics and paired variances recorded; no significance claim.

## Cost, verification and reproduction

50 trained membership models, 10 symbolic models, 10 lookup and 10 oracle records; 60,000 optimizer steps, 1,920,000 sampled pair instances (repetitions), 52 aggregate model/direction/fixture/policy cells, 260 seed-level cells. Dense weight counts: 481 and 1681; sparse 100,292,1828. Per candidate sparse 7/10/16 weight additions plus sigmoid; dense computes seven active input weight adds, bias, activation and output product per hidden node; generic dense arithmetic would be more. Training updates all stored weights via Adam. Full prediction score table 4×64×64 FP64 values (131072 raw bytes) if encoded compactly; actual JS nested arrays, feature cache, graph traversal sets, learned symbolic maps, metadata, optimizer moments and workspace additional. No measured runtime, RSS, peak memory or target-hardware throughput. Symbolic mean stored masks 66.2 in structured fixture, excluding key and subset metadata; not directly comparable to learned weight count.

All finite-difference checks passed (max 1.661449e-11), split and coverage assertions, finite metrics, and oracle exactness. Initial harness attempt failed to parse before training; corrected harness executed successfully under the same committed protocol. Executable source and raw weights, seed/split/rule definitions, threshold search outcomes and metrics preserved. No full optimizer checkpoint or per-query predictions stored; deterministic reproduction. Standalone Node and physical runners not verified.

`node scripts/raan/experiment-0009b.mjs > raan-0009b-rerun.json`

- [Protocol](experiment-0009b-protocol.md)
- [Source](../../scripts/raan/experiment-0009b.mjs)
- [Summary and paired comparisons](experiment-0009b-results.json)
- [experiment-0009b-runs-structured.json](experiment-0009b-runs-structured.json)
- [experiment-0009b-runs-permuted.json](experiment-0009b-runs-permuted.json)

Limitations: synthetic known attributes, favorable interaction features, per-graph fitting, complete training-submatrix labels, balanced sampling, small validation pool and differing candidate pool sizes, repeated validation threshold selection, limited rare support, five seeds, no unseen attribute values, no real language grounding or independent hardware benchmarks. Direct pair-versus-conditional is not matched width; compare resource costs and use fresh confirmation before selecting architecture. No promotion.

## Next

0009C: context recognition and temporal regulation under unfamiliar dwell distributions and observation-noise regimes. Compare memoryless calibrated inference, fixed filtering, prior adaptive filter and independently estimated cue reliability/change rate; include mismatched persistence and nonstationary noise, explicit rare context recall and causal prefix checks. Retain 0009B follow-ups: more rare-positive evidence, gated symbolic baselines, calibrated unknown/empty separation and compositional false-positive suppression. 0009D: selected conditional architectures and measured resource/hardware tests.
