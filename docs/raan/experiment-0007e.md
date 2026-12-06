# RAAN-0007E — Contextual regulation, hysteresis, rare-route retention and optimizer-state restoration

Date: 2026-12-06 (Alaska). Executed final planned single-mechanism tranche. Parent [RAAN-0007D](experiment-0007d.md), commit de09ec87f9fd0cb211936632e85f5e9edef85c08. Archive experiment directly derives from [RAAN-0006](experiment-0006.md). All cross-family combined training remains deferred to 0008; contextual gain, routing hysteresis and optimizer restoration are tested against their immediate matched controls.

## E-1: new context and rare-signal fixture

Five independent seeds (7,19,41,83,131). Five continuous predictor inputs, including one rare signed pulse of magnitude 0.08, event probability 0.125. Common target is 0.7 tanh(1.3x0−0.8x1)+0.45 tanh(x2+0.4x4); rare contribution is 10x3(0.8+0.2 tanh(x0)). Target shifts multiply common/rare contributions by [1.5,0.7], [0.65,1.65], [1.15,0.55] across three contexts. The context is observable only through a noisy three-dimensional cue (one-hot plus independent uniform noise from −1.35 to +1.35). Supervised context labels are available during training/calibration but not to learned test routing. This is not unsupervised context discovery.

Per seed independently generate 480 training examples, 288 calibration examples, 768 balanced IID test examples and separate 768-example streams for persistent and rapid context changes. Train ordinary additive tanh MLPs end-to-end at widths 8 and 6, output scalar, Adam learning rate 0.012, 500 steps each, 57 and 43 trainable values respectively. All active incoming/outgoing weights train; finite-difference checks cover every predictor parameter. Train a 12-parameter three-class softmax context recognizer for 250 supervised full-batch steps. Freeze predictor weights before gain/culling experiments. Independent training, calibration and test generation, no test-directed tuning. Predictor does not receive context cues directly; the router is a separate intervention. No target-hardware timing or memory claim.

### E-1A: contextual gain

For each frozen hidden output contribution h_j, predict y=b+sum(g_j h_j). Fit either one global eight-gain vector or three context-specific eight-gain vectors using shifted labeled calibration targets. 160 normalized-gradient updates per vector; clamp proposed gain to [0.5,2] and smooth using 0.8 old + 0.2 target. Predictor weights/bias unchanged. Compare all-one gains, globally calibrated gains, true-context diagnostic and learned-context selection of the same tables. Context recognition on IID test: 68.31% mean (population SD 0.86 percentage points). Eight global or 24 contextual gain values and 12 router weights are additional to the frozen 57 weights. No equal-total-parameter or compute comparison.

| Policy | Shifted MSE | Rare MSE | Common MSE | MSE SD |
|---|---:|---:|---:|---:|
| fixed | 0.045902 | 0.143845 | 0.031924 | 0.001873 |
| global | 0.044063 | 0.145164 | 0.029617 | 0.001903 |
| oracle_context | 0.009512 | 0.062464 | 0.001939 | 0.001992 |
| learned_context | 0.038962 | 0.125561 | 0.026566 | 0.003213 |

Learned context reduces overall error versus fixed gains; global gains improve overall MSE only slightly and worsen rare MSE. The oracle demonstrates additional potential if context recognition improves, but it is not a deployable prediction policy. This test uses labeled calibration of shifted outputs rather than unsupervised learning during inference.

### E-1B: hysteresis at fixed gain tables

Identical fitted context tables and recognizer in both policies. Immediate argmax versus switching only after two consecutive cues favor a different context by probability margin at least 0.18. Persistent stream changes context every 32 observations; rapid every three. Test-only streams and fixed declared thresholds; no optimizing hysteresis on test. Context sequence starts at its first predicted context; no true context at inference.

| Schedule | Policy | Recognition | Predicted switches | True switches | Shifted MSE | Rare MSE |
|---|---|---:|---:|---:|---:|---:|
| stable | immediate | 69.06% | 374.6 | 23 | 0.035410 | 0.104144 |
| stable | hysteresis | 85.26% | 52.2 | 23 | 0.022083 | 0.081807 |
| rapid | immediate | 67.71% | 442.6 | 255 | 0.038402 | 0.125542 |
| rapid | hysteresis | 43.20% | 143.8 | 255 | 0.060601 | 0.175478 |

Persistent context benefits: fewer switches and lower MSE. Rapid context suffers lag and worse recognition/MSE despite less churn. Do not equate fewer switches with better behavior. Future adaptive hysteresis should estimate context persistence using observable cues and validate against new sequences rather than enforce fixed resistance everywhere.

### E-1C: rare-route retention under pruning

On the unshifted task, take the same frozen trained eight-node network and sequentially remove two contributions, scoring only on calibration. Compare lowest mean squared activation, least exact global loss ablation, and least utility using equally weighted rare/common ablation losses. At each removal recalculate utility on remaining active nodes. No fine-tuning; masks deactivate contributions without removing the backing weight bank. Compare against dense eight and independently trained six-node networks. No context-gain table or hysteresis in this test.

| Method | Test MSE | Rare MSE | Common MSE | MSE SD |
|---|---:|---:|---:|---:|
| dense8 | 0.000939 | 0.004871 | 0.000376 | 0.000473 |
| trained6 | 0.000711 | 0.003956 | 0.000246 | 0.000488 |
| amplitude | 0.045006 | 0.092142 | 0.038125 | 0.020403 |
| global_utility | 0.021669 | 0.034651 | 0.019754 | 0.012054 |
| rare_balanced_utility | 0.022081 | 0.034629 | 0.020228 | 0.011594 |

Loss-based selection substantially improves rare MSE versus amplitude pruning. Rare-balanced utility is nearly identical to global utility in this particular fixture; no meaningful extra benefit established. All pruning treatments are far worse than training six nodes directly. Node importance is conditional and must be measured on rare strata; post-training deletion without recovery is not established as superior to narrower training. This is one deliberately rare-signal regression task, not semantic memory.

## E-2: historical optimizer-state restoration

Reproduce the common 36-concept torus benchmark, five seeds, disjoint 112/16/16 edge splits, 64 free-running path probes, A/B/A schedule of 300 Adam steps per phase and RAAN-0006 gradient regrowth at a fixed eight-active-node budget. Twelve stored candidate nodes. Same forced swap cadence, exact training ablation removal, normalized gradient regrowth and context-keyed archive lookup with supplied task identity. Archive interventions are identical except the restored state. On deactivation record either the 13 node weights or the same weights plus Adam first moment, second moment and per-parameter update age. On regrowth compare restored weight prediction loss against zero-output cold initialization on validation, accept only if loss decreases; weight-only resets optimizer, full-state restores exact stored moments and age. A rejected restoration resets all node optimizer state. The gate measures immediate prediction loss, not future momentum quality. Archive histories diverge after accepted optimizer restorations; this is a policy comparison, not replay of the same final topology. No automatic context recognition or gain mechanism combined here.

| Model | Return-A MSE | Return A step-60 MSE | One-hop accuracy | Eight-hop accuracy | Accepted/rejected restores | Mean archive numeric bytes |
|---|---:|---:|---:|---:|---:|---:|
| standard8 | 0.028769 | 0.113741 | 93.75% | 48.13% | 0/0 | 0.0 |
| gradient_regrowth | 0.056746 | 0.244557 | 77.50% | 20.31% | 0/0 | 0.0 |
| retroactive_repopulation | 0.040081 | 0.224471 | 91.25% | 34.38% | 21/15 | 728.0 |
| retroactive_optimizer | 0.040633 | 0.232945 | 82.50% | 36.56% | 24/10 | 2693.6 |

Parent standard8, cold gradient regrowth and weight-only archive reproduce previous aggregate metrics and restoration counts exactly. Full optimizer restoration executes 24 accepted state restores. Paired mean full-minus-weights-only differences: final MSE 0.000553 (3/5 lower); early recovery MSE 0.008474 (1/5 lower); eight-hop accuracy 2.19 percentage points (2/5 higher). No statistical significance claim. Full historical Adam state does not reliably improve restoration: slight mean deep accuracy improvement, worse one-hop and early-return error, and greater archive cost. Historical moments may be stale when the rest of the network has changed. Default preference for further investigation: validate warm weights with fresh optimizer, then test decayed-moment or short-horizon validation policies separately. No automatic promotion.

Numeric archive payload per node: 13 × 8 = 104 bytes for weights, 13 × (8+8+8+4) = 364 bytes including two FP64 moments and Int32 age. Actual JS storage, keys, buffers and object overhead not counted. Active model remains a candidate bank and archives do not constitute total memory. No true node-record lifecycle claimed by this subtest.

## Reproduction and verification

```sh
node scripts/raan/experiment-0007e-context.mjs > raan-0007e-context-rerun.json
node scripts/raan/experiment-0007e-archive.mjs > raan-0007e-archive-rerun.json
```

- [Context raw results and weights](experiment-0007e-context-results.json)
- [Archive raw results and restoration events](experiment-0007e-archive-results.json)

Same executable functions run in available JavaScript runtime. Ten end-to-end regression predictors (5,000 Adam steps), 20 archive/control MLPs (18,000 Adam steps), five context-recognition heads (1,250 supervised steps), four gain vector fits per seed (3,200 gain-vector updates). Total 30 primary predictors, 23,000 Adam steps, plus separate controller/calibration updates. Seven context and nine archive check groups pass; maximum regression finite-difference discrepancy 2.39991e-11. Archive replay differences all zero. Standalone Node execution, target-hardware runtime/RSS, sub-gigabyte training limits, independent semantic or natural-language evaluation remain unverified. Five seeds per condition; report descriptive variability rather than significance.

## Next staged work

0007E concludes the initial planned single-mechanism tranches. Remaining isolated follow-ups from 0007D/E are explicitly open: jointly trained conditional routes, more responsive regional quotas, validation-gated structural edits, semantic-edge graph editing, adaptive hysteresis and stale-moment handling. Next 0008: prespecified factorial pairs using baseline, A-only, B-only, A+B with matched controls and paired seeds, not indiscriminate cumulative stacking. Candidate pairs already recorded in the staged programme; include strong multiplicative/shared-core candidates, as well as weak/null controls, and preserve negative interactions. Use fresh confirmation splits and report total parameters, operation counters and additional metadata; do not promote a configuration on the reused test set alone. No combined architecture claim in this report.
