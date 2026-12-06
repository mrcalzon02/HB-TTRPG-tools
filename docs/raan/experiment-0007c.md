# RAAN-0007C — Learned reversible stages, backward associations and candidate replay

Date: 2026-12-06 (Alaska). Status: executed isolated inversion/reverse-association tranche; parent [RAAN-0007B](experiment-0007b.md), commit 38a7cf83becc774731844cb6f94ef26dfe60705f.

## Distinct hypotheses

1. A reversible internal transformation can reconstruct the state it actually computed, but this does not guarantee that its learned mapping is correct relative to external targets.
2. An explicitly trained backward association can estimate predecessors independently of a supplied inverse relation. A many-to-one relation needs a candidate set and may have no valid predecessor.
3. Candidate forward replay can improve ranking of reverse proposals without adding new weights to existing heads, at additional computation and codebook cost. Agreement is internal consistency, not new independent evidence.

All variants use ordinary additive tanh subnets. No multiplicative, tangent, gain, or topology interventions from previous tranches are stacked here. Reversible stages, independent inverse heads and replay are evaluated separately or against matched direct-inference controls.

## C-1: trainable reversible stages

Same 36-concept torus, 4D fixed concept coordinates, four relation indicators, five seeds [7,19,41,83,131], 112/16/16 disjoint train/validation/test source-relation pairs, 64 path probes, A/B/A schedule, 300 Adam updates per phase, learning rate 0.015 as parent. Parent standard 6/8/12 control results are copied, not newly retrained in C-1.

Split state into a=(x0,x2), b=(x1,x3). Alternate a←a+F_s(b,r), b←b+G_s(a,r); each stage has its own 6-input, 4-hidden-unit tanh, 2-output subnetwork (38 independent parameters). Reverse stages in reverse order by subtracting the same computed output. The other half is unchanged at each operation. Forward targets alone train all stage weights through analytic backpropagation. The fixed cross-plane split is appropriate to rotational geometry; it is an architectural choice, not learned. Near-zero output initialization limits initial perturbation. No reverse loss or semantic labels are supplied. This implementation retains a backpropagation tape; reversible activation memory optimization is not implemented.

| Configuration | Parameters | Forward weight products/query | Return A MSE | One-hop forward | One-hop reverse | Eight-hop forward | Eight-hop reverse | Sixteen-hop reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Standard 6 (parent) | 82 | 72 | 0.096976 | 63.75% | — | 11.88% | — | — |
| Standard 8 (parent) | 108 | 96 | 0.028769 | 93.75% | — | 48.13% | — | — |
| Standard 12 (parent) | 160 | 144 | 0.005937 | 100% | — | 93.13% | — | — |
| 2 reversible stages | 76 | 64 | 0.091880 | 71.25% | 61.25% | 7.81% | 8.75% | 5.31% |
| 3 reversible stages | 114 | 96 | 0.051698 | 85.00% | 80.00% | 31.56% | 25.94% | 11.88% |
| 4 reversible stages | 152 | 128 | 0.006897 | 100% | 98.75% | 82.50% | 82.50% | 67.19% |

Five-seed means on return A. Sixteen-hop paths repeat the original eight-hop relation pattern; they are not independent path samples. All runs pass finite-difference gradient verification. Maximum gradient discrepancy across C-1 is 6.1193e-12. Maximum 16-hop roundtrip L2 error on return A: 7.352e-14, 3.469e-14 and 4.990e-15 for 2/3/4 stages respectively. Inverting predicted states reconstructs their original inputs almost exactly; inverse prediction from the actual target state is a separate and less accurate task. The four-stage configuration approaches but does not surpass the parent 12-node forward control; three stages lose accuracy versus standard8 at equal approximate forward products. Parameter counts and initialization differ. No general invertible-network superiority or reduced training-memory claim.

## C-2A: independently train backward associations on the bijective fixture

Reuse each seed's final standard8 forward weights from RAAN-0007B. Replay parent test MSE to 1e-9. Train a separate 108-parameter standard8 inverse MLP on only reversed training examples (input = destination vector and original relation ID; output = source vector), same A/B/A phases. Compare supplied inverse-relation mapping with forward weights, learned inverse head with original IDs, top-4 nearest inverse proposals scored by forward replay, and exhaustive forward replay over 36 concepts. Reverse paths in reverse relation order. No snapping between hops. One-step withheld edge tests comprise 80 queries over five seeds; 54 have their inverse counterpart included in the parent forward training data. Thus the supplied-inverse comparison has that advantage, not a wholly unseen reverse relation. The explicitly trained inverse is evaluated on reversals of the withheld original edges.

| Depth | Supplied inverse IDs | Learned inverse | Top-4 shortlist recall | Top-4 replay | All-36 replay |
|---:|---:|---:|---:|---:|---:|
| 1 | 98.75% | 93.75% | 100% | 100% | 98.75% |
| 2 | 89.38% | 85.94% | 99.69% | 92.50% | 91.56% |
| 4 | 72.19% | 75.31% | 96.88% | 83.75% | 81.56% |
| 8 | 51.88% | 45.94% | 82.81% | 62.81% | 60.31% |

At depth eight, direct inference costs eight model calls; bounded top-4 replay costs 40 calls (eight backward plus 32 forward), while all-36 replay costs 288 forward calls. Actual harness scores all candidates to enable comparison. Ranking/decoding costs are additional. Backward head plus forward head stores 216 weights vs 108 for supplied-inverse reuse. Top-4 replay improves over the direct learned reverse by 16.875 percentage points at depth eight, but uses extra compute; it cannot recover a correct candidate outside its shortlist. More replay candidates need not improve accuracy because the learned forward function can rank a wrong origin highest.

## C-2B: group-disjoint ambiguous reverse associations

New synthetic fixture within the same 36-coordinate codebook. r0/r1 are opposite horizontal shifts; r2 shifts y and collapses neighboring x pairs to their even lower coordinate; r3 shifts x and collapses neighboring y pairs. 144 possible (relation, destination) queries, 108 reachable, including 36 with two predecessors, and 36 unreachable. Split whole reverse-query groups rather than individual edges. Per seed: 76 reachable training groups containing 96 forward edges; 16 validation and 16 test reachable groups (24 edges each); 18 separate unreachable validation and 18 unreachable test groups. All group IDs disjoint. Train 300 steps independently on reachable training groups only. Forward model 108 parameters, backward regression head 108 parameters trained on mean predecessor coordinates, set-aware softmax classifier 396 parameters trained against uniform probability over all true predecessors. The centroid is not a unique predecessor. No unreachable training examples, so none-of-the-above is not learned directly.

Compare reverse centroid distance, classifier negative probabilities, top-4 centroid shortlist followed by forward replay, and all-36 forward replay. For each method and seed, choose a single threshold using only validation groups (maximize macro F1, then exact set accuracy, then prefer smaller threshold). Empty set is abstention. Test never selects threshold. Report positive exact-set accuracy, recall, precision, ambiguous exactness, unreachable abstention, ranking recall and macro F1 (empty/empty = 1). Full known reverse adjacency gives exact sets on all queries as an oracle, not a learned baseline.

| Method | Valid top-1 (reachable) | Recall@4 (reachable) | Reachable exact set | Two-origin exact set | Unreachable abstention | Macro F1 (all) |
|---|---:|---:|---:|---:|---:|---:|
| Backward centroid | 76.25% | 87.50% | 36.25% | 0% | 83.33% | 0.61961 |
| Softmax classifier | 6.25% | 15.00% | 0% | 0% | 100% | 0.52941 |
| Top-4 replay | 91.25% | 87.50% | 47.50% | 15.00% | 88.89% | 0.70980 |
| All-36 replay | 92.50% | 97.50% | 48.75% | 17.50% | 88.89% | 0.71176 |
| Complete graph oracle | 100% | 100% | 100% | 100% | 100% | 1 |

Forward model held-out accuracy 63.33%, MSE 0.113463. The classifier chose thresholds that abstained on every test query, even though it could score candidate labels. Its apparent 52.94% exact/F1 is entirely due to 18/34 unreachable queries; zero useful reachable predictions. Explicitly retain this negative result. Full replay ranks at least one valid origin in 92.50% of reachable queries but returns the exact two-origin set only 17.50% of the time after calibration. High ranking scores are not enough to solve inverse ambiguity. Compare future set-aware geometry/scoring, calibrated cardinality, negative training examples, graph evidence, independent cross-observation and explicit abstention. Do not select a single false origin for many-to-one mappings. The exact graph provides a strong baseline for known links.

## Reproduction and limits

```sh
node scripts/raan/experiment-0007c-coupling.mjs > raan-0007c-coupling-rerun.json
node scripts/raan/experiment-0007c-reverse.mjs > raan-0007c-reverse-rerun.json
```

- [C-1 raw results and weights](experiment-0007c-coupling-results.json)
- [C-2 raw results, split records and weights](experiment-0007c-reverse-results.json)

Executed the same campaign functions in the available JavaScript runtime before committing. 15 reversible-stage training runs (13,500 updates), five bijective inverse runs (4,500 updates), 15 nonbijective training runs (4,500 updates): 35 newly trained models, 22,500 full-batch optimizer iterations. Parent forward weights are reused. Five + eight check groups passed, including numerical gradient checks and state reconstruction. Full records preserve per-seed spread; no significance test or fresh confirmation claim for the reused torus. All weights and arithmetic are FP64. Weight products are partial operation counts, not FLOPs or timing. No process RSS, actual sub-gigabyte training verification, target hardware or standalone Node execution. No natural-language inference established.

Next staged tranche 007-D: nonuniform regional training-gradient allocation and adaptive inference routing, then persistent typed edge edits and node birth/death with resource and reverse-index accounting. Keep combined cross-family interventions until individual tests are recorded.
