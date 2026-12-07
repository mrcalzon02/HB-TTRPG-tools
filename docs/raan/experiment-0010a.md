# RAAN-0010A — Nested categorical residuals and verification stacks

Date: 2026-12-07 Alaska. [Prespecified protocol](experiment-0010a-protocol.md), commit ce24ccaedac520043cc8c5100d5fe94f24a0a5cf. Parent e2d6368e2e81c44486849fd0ac2bb87e965ce0d0. Research only.

## Executed design
Five seeds, 216 entities with three six-valued attributes, 144 train / 16 calibration / 16 policy-selection / 40 test entities. Ten independent graphs, 15 conditions: structured full, same structured graph with only three observed rare membership positives, permuted full. Full structured rare positive training support 9–21 edges; scarce removes other positive labels without relabeling them negative. Gates additionally receive binary complete-row/column existence labels for training entities only, not unseen identities. These are extra supervision, not matched information. All models trained on same balanced batch schedules per fixture, thresholds calibrated separately on primitive queries and selected stacks ranked on separate selection entities, no test tuning. Candidate pool 160 for each validation subset and 216 for test; full codebook known.

Nested residual freezes 580 pair parameters after 600 Adam steps then trains 5,184 triple-feature parameters for 600 steps. Independent conditional jointly trains 5,764 parameters for 1,200 steps. Pair-long continues original pair optimizer for 600 more steps; dense32 1,345 weights, 1,200 steps. Nested and conditional match weights/step totals, not update counts or FLOPs. Symbolic rules reject only supported antecedents (>=2 observed positives); gate chooses antecedent by leave-one-out training existence log loss, predicts likely empty if >=3 observations and smoothed existence <.2. Unknown vs predicted empty separate; zero certified-empty claims. Beam caps each hop at eight endpoints by maximum product of uncalibrated membership scores. All expensive scores precomputed in harness; logical uncached cost counters are not timing.

## Findings (five-seed means)
| Full structured forward | Primitive F1 | Composition F1 | Composition precision | Rare target hits |
|---|---:|---:|---:|---:|
| Pair600 | 79.99% | 68.29% | 21.01% | 38/42 |
| Pair-long | 79.56% | 67.57% | 21.50% | 30/42 |
| Dense32 | 54.76% | 54.46% | 9.42% | 12/42 |
| Conditional | 78.74% | 73.59% | 38.57% | 10/42 |
| Nested | 76.97% | 69.81% | 32.76% | 20/42 |
| Nested8 | 77.34% | 70.53% | 33.75% | 20/42 |
| Nested8 + symbolic | 82.09% | 79.36% | 64.93% | 10/42 |
| Nested8 + symbolic + gate | 82.09% | 79.36% | 64.93% | 10/42 |
| Validation-selected | 86.60% | 82.22% | 46.55% | 9/42 |

Nested vs independent conditional forward composition -3.77pp (1/5 wins), reverse -0.40pp (2/5); rare nonempty recall +27.78pp forward (4/5), +7.78pp reverse (3/5). Pair600 stronger rare retention than pair-long and residual; longer training is not always beneficial. Nested8 vs full: proposal recall 100% on full structured one-hop; forward composition +0.72pp (3 wins,2 ties), reverse +0.62pp (5 wins). Symbolic+gate vs nested8 improves composition +8.82pp forward (4/5), +9.60pp reverse (5/5); reverse composed precision 61.83%. Recall decreases; rare target hits fall 20→10 forward,18→11 reverse. Adding gate to symbolic verification leaves full structured F1 identical all five seeds in both directions; no positive F1 factorial synergy. Gate reduces mean forward primitive pair scans 216→162.81 and expensive residual evaluations 3.0925→1.54 vs symbolic alone; compared with full nested 216 verifier calls this is 99.29% fewer logical residual calls, not measured speed. Forward composition calls 783.36→3.46 plus 356.4 pair scores. Beam adds <=0.016pp mean composition F1, not material. Selection beats pair-long primitive/composition F1 all five seeds both directions; selected forward composition +14.65pp but rare recall -52.22pp. Validation-selected policies differ by seed and direction; no universal stack.

Rare support: full vs scarce pair600 forward pooled hits 38/42→2/42, reverse 37/42→5/42. Nested8+both 10→0 forward and 11→1 reverse. Nested conditional residual improves some rare recall relative to independently fitted conditional but strict verification loses rare examples. Full/ scarce compare matched graph and split, not independent tasks. Scarcity cannot be remedied by stacking alone. Need rare-specific validation constraints and uncertainty-aware verification. In full structured, gate makes no false predicted-empty decisions, but in permuted reverse rare relation falsely predicts empty for 33/36 nonempty queries. Permuted selected policies have zero true target recall despite empty-credit macro F1 ~29–30% primitive and ~50–57% composition. Never equate empty overlap with reliable knowledge. Randomly permuted destinations preserve degree/gate structure; symbolic backoff can produce very high false-positive counts.

## Accounting and audit
75 parameter records: 45 independent root training runs (pair, conditional, dense per fixture), 15 continuation phases and 15 residual phases. 63,000 actual Adam steps, 2,016,000 sampled pair instances (repetition), 17,280 training existence-label entries including paired-condition reuse. Initial summary hardcoded 72,000 steps incorrectly; corrected by summing per-phase records and deriving source totals. All 15 committed raw files read back with expected lengths/identities; 4,620 aggregate metric means recomputed exactly, max finite-difference gradient error 1.471559e-11. 84 aggregate policy/direction/condition cells. Stored weights, splits, truth, thresholds, rule/gate tables and raw metrics; no per-query trace or optimizer checkpoint. Standalone Node/physical hardware not executed. Parameter counts exclude generic feature tables, precomputed score caches, rule/gate metadata and Adam storage.

[Source](../../scripts/raan/experiment-0010a.mjs) · [Summary, paired effects, factorial and raw manifest](experiment-0010a-results.json). Reproduce: node scripts/raan/experiment-0010a.mjs.

## Next
Owner requests genetic selection of stacked methods on tiny task-specific tests. Insert evolutionary pilot 010E before continuing 010B–D: compare genetic search against equal-budget random search and fixed tiny neural controls, with validation-only fitness, independent confirmation and explicit operator/compute budgets. Preserve all negative results, no automatic deployment.
