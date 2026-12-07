# RAAN — staged single-method and interaction testing programme (2026-12-06)

Owner requirement: standard neural association baseline first, individually introduce methods under matched conditions, then combine. Earlier RAAN-0001–0005 are small mechanism fixtures, not a common end-to-end benchmark. RAAN-0006 begins the standardized series.

## Sequence and status

| Stage | Independent intervention | Status |
|---|---|---|
| 006-A | Standard fully trained MLP, 6/8/12 hidden widths | Executed in RAAN-0006 |
| 006-B | Preferential training gradients vs random update masking | Executed |
| 006-C | Amplitude decay only; magnification only | Executed |
| 006-D | Static amplitude culling vs exact utility culling vs negative-only | Executed |
| 006-E | Dynamic random vs gradient regrowth at same active budget | Executed |
| 006-F | Retroactive archive warm-start vs matched cold regrowth | Executed |
| 007-A | Multiplicative vs additive node (matched weights), nested cosine profiles and tangential features independently (matched auxiliary width) | Executed in [RAAN-0007A](experiment-0007a.md); exact baseline replay, 50 runs. Equal-compute and fresh confirmation remain pending. |
| 007-B | Rotation/permutation, shared vs unshared cores, hard window/truncation and residual bypass, using matched controls | Executed in [RAAN-0007B](experiment-0007b.md); 70 runs, exact baseline replay. Equal-compute and fresh confirmation remain pending. |
| 007-C | Reversible coupling and inverse inference/replay separately; explicit forward/backward training, held-out non-bijective graph | Executed in [RAAN-0007C](experiment-0007c.md); 35 new training runs, group-disjoint ambiguity test, negative results retained. Fresh confirmation and hardware measurements pending. |
| 007-D | Nonuniform region-specific gradient allocation, adaptive inference-time routing, persistent typed graph edge rewiring and true node birth/death | Executed initial [RAAN-0007D](experiment-0007d.md): 65 primary runs plus 15 router heads; actual neural-edge/node records and reverse indexes. Jointly trained conditional routes, validation-gated edits and semantic-relation graph restructuring remain follow-ups. |
| 007-E | Context-aware gain, hysteresis and rare node retention with automatic context recognition, archive/optimizer-state policies | Executed initial [RAAN-0007E](experiment-0007e.md): 30 predictors plus five context heads; supervised noisy-cue recognition, persistent/rapid streams, rare strata, exact archive control replay. Adaptive hysteresis and stale-moment handling remain follow-ups. |
| 008 | Prespecified pairwise interactions with matched controls; no indiscriminate cumulative stacking | Executed: [0008A](experiment-0008a.md), [0008B](experiment-0008b.md), [0008C](experiment-0008c.md), [0008D](experiment-0008d.md), [0008E](experiment-0008e.md), [0008F](experiment-0008f.md), [0008G](experiment-0008g.md), [0008H](experiment-0008h.md); 675 newly trained runs/heads (0008E reuses 10 forward heads; 0008H reuses 10 heads and evaluates 750 policy-stream combinations) |
| 008-A | Multiplicative nodes × shared cores | Executed; unfavorable local interaction and coupled-task bottleneck |
| 008-B | Multiplicative nodes × tangential projections | Executed; 100 runs, matched duplicate/longitudinal controls, exact parent replay; no efficiency gain over local product-only |
| 008-C | Nested cosines × tangential projections | Executed; 120 runs, exact Gram reduction, mixed local interaction; no robust coupled-task advantage |
| 008-D | Rotation × reversible coupling | Executed; 60 runs, near-matched budgets; permutation impairs reversible coupling, mixed rotation results, no coupled-task benefit |
| 008-E | Reverse traversal × cross-match/refeed | Executed; 20 new heads, 10 reused; bounded replay matches exhaustive ambiguity metrics, mixed refeed, poor coupled deep accuracy |
| 008-F | Gradient routing × adaptive gain | Executed; 110 runs, exact parent replay; strong allocation-dependent interaction and update concentration; full training stronger locally |
| 008-G | Utility culling × retroactive repopulation | Executed; 100 runs, exact baseline replay, 230 rollback-verified rejected edits; archive benefits mixed, retention stronger locally |
| 008-H | Context recognition × adaptive hysteresis | Executed; 5 new heads, 750 policy-stream evaluations, fresh streams; adaptive posterior filtering and soft outputs useful, extra margin mixed, IID history bias |
| 009 | Selected combined models and independent confirmation on new seeds, unseen graphs, context/semantic tasks and hardware benchmarks | In progress; [0009A](experiment-0009a.md)–[0009D](experiment-0009d.md) executed within synthetic/standalone scope; 230 newly fitted learned models/heads plus five emission calibrations; portable typed runtime, five-group replay and standalone CPU measurements. Physical runner and production-scale training evidence remain pending |
| 009-A | Cross-coordinate features × bidirectional candidate verification, held-out concepts | Executed; prespecified protocol, 90 neural and 90 ridge heads, exact local/shear traversal, no random-graph generalization |
| 009-B | Composed relations and semantic-like attribute associations, ambiguity/abstention | Executed; 50 learned models, 10 symbolic controls, held-out entities, pair interactions improve set F1; rare recall and composition precision remain weak |
| 009-C | Context recognition under unfamiliar persistence/noise regimes | Executed; five emission fits, 300 policy evaluations, 46,080 fresh observations, parent replay and causal checks; independent mixture stronger overall than persistent joint |
| 009-D | Selected conditional architectures and resource/hardware benchmarking | Executed standalone subset; five-group archive replay, FP64/INT16 storage, measured Node CPU startup/RSS/throughput; physical runner, full standalone replay and scaling pending |
| 010-A | Validation-gated hybrid categorical inference and rare-association support | Executed; [0010A](experiment-0010a.md), 75 fitted parameter records, 63,000 optimizer steps; symbolic stack improves composition precision, rare recall harmed, gate supervision extra |
| 010-E | Owner-directed evolutionary selection of nested micro-network method stacks | Pilot executed; [0010E](experiment-0010e.md), 288 valid eight-hidden-node genotypes, 516 fits including fresh confirmation; shear gain vs equal-budget random search, local/composed/random not improved consistently |
| 010-E2 | Cross-graph evolutionary fitness and modular method library | Next evolutionary tranche; Pareto accuracy/rare recall/cost, more discovery/confirmation seeds, exact solver controls, typed proposal/replay and contextual operators |
| 010-B | Common-mode observation errors and context abstention | Planned; independently sourced cues, robust likelihoods, adequate rare-context sample |
| 010-C | Learned mixed-task dispatch and lazy runtime modules | Planned; task-label leakage control, calibrated dispatch and rejection |
| 010-D | Physical runner, scaling and integration proof | Planned; full archive replay, process startup, storage, cache cost, peak training/inference RSS separately |

## Experimental contract

Keep a single reproducible baseline fixture and independent initialization per seed; record data split, run ID, seed, operator implementation, parent revision, precision, all hyperparameters, model bytes and active counts. Hold out source–relation edges, and later unseen graphs and concepts. Explicitly identify task switches and externally supplied labels. Use train/validation for selection and keep a fresh confirmation test set for later combined trials; no selecting methods based solely on repeated test exposure. Run all methods even when results are poor. Report variability across seeds, loss, accuracy, deep traversal, reverse ambiguity/abstention, rare-sense recall, stability, forgetting, structural churn and resource counts. Match active budget and separately match total bytes and compute; include baseline width/capacity controls. Actual RSS, wall clock, process startup, inactive storage, reverse index, generated weights and optimizer states must be measured before claiming hardware efficiency. No more than 1 GB serialized package and peak training memory are separate initial engineering targets, not verified by the current experiments.

Interactions: estimate the benefit of A, B and A+B against baseline at matched budgets; compare A+B to each individual, not just baseline. Use paired seeds and a fresh held-out confirmation set, report negative interactions. Avoid promoting a combined configuration before each component's isolated behavior and failure modes are recorded. Preserve revisioned source, raw results, human-readable report and research ledger for every executed increment.
