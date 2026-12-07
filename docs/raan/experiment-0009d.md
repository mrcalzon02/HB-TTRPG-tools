# RAAN-0009D — Modular typed inference, archive replay, compact packages and standalone CPU benchmarking

Date: 2026-12-07 Alaska. Parent checkpoint 55ee750bf8eadda97e05b876ff5c9c37097bb67c (0009C). [Prespecified protocol](experiment-0009d-protocol.md) committed at b918e5a5e308bf29a6e522f648368511c818f1b9 before execution. Research prototype only; no LCI runtime changes or deployment.

## Scope and selection

Five archive seed groups pair 0009A graph seeds [601,727,839,947,1061], 0009B categorical seeds [1201,1303,1427,1543,1699], 0009C streams [1801,1907,2011,2131,2243] and inherited predictor seeds [7,19,41,83,131]. No new fitted models, training, independent accuracy test corpus or test-driven tuning. Re-evaluation of existing held-out cases verifies packaging and implementation, not fresh scientific confirmation. All full packages exclude truth, splits, teacher rules and validation/test records. The runtime receives typed task requests and dataset keys. It chooses a model per dataset, not per instance; no natural-language task classifier or autonomous representation discovery. It eagerly decodes available models at initialization, not lazy loading. Context sessions explicitly instantiate memoryless/adaptive filters; independent session state. Model metadata is trusted research input, not a hardened untrusted-package API.

Geometric validation selection: smallest model satisfying mean bidirectional one-hop validation accuracy >= .98, otherwise highest validation accuracy (ties smaller), abstain if best < .5. Categorical selection: recompute primitive validation F1 and micro recall at archived model/direction thresholds, using validation entities and non-test candidate pool; choose best mean F1, tie smaller, abstain if best F1 < .45 or no mean positive recall. No test labels used for selection. Every group chooses affine for local graph, bilinear for shear, abstains for random. Structured categorical chooses pair in groups 0/1/2/4, conditional in group 3; permuted categorical abstains in all groups. Context uses 0009C independent Gaussian-mixture evidence and adaptive hazard or memoryless mixture. Stored model package includes comparison heads where specified by protocol, not all rejected models.

Dispatch supports continuous geometric paths, optional dense24 nearest-node snap and four-candidate opposite-head cross-match, and categorical set traversal using membership scores with existing thresholds. Reverse geometric uses independently trained reverse head, categorical uses transposed memberships. Unknown returned explicitly for unsupported evidence or no threshold-qualified categorical result; absence is not proven by empty output. Invalid request kind, negative concept ID, invalid relation and null request rejected in each group (20 tests). Input validation is limited to supported typed request shapes; no claims of security, resource limits for arbitrary lengths or universal malformed-input coverage.

## Accuracy replay (five groups, both directions)

FP64 geometric and categorical archived aggregate metrics reproduce exactly; contextual maximum MSE/recognition deviation 2.081668e-17. Runtime decodes after each continuous geometric step for current ID, but does not feed the snapped vector into the following step; this does add decoding overhead. Cross-match performs uncached candidate scoring and uses same 0.5 proposal distance + 0.5 opposite-head residual as 0009A. Geometry unknown coverage is reported separately; unanswered results count as not correct, no MSE if no response.

| Graph | Policy | Coverage | One-hop accuracy | FP64 path-16 | INT16-storage path-16 |
|---|---|---:|---:|---:|---:|
| local | selected | 100.00% | 100.00% | 100.00% | 100.00% |
| local | dense24 | 100.00% | 100.00% | 97.32% | 97.32% |
| local | snap | 100.00% | 100.00% | 100.00% | 100.00% |
| local | cross4 | 100.00% | 100.00% | 100.00% | 100.00% |
| shear | selected | 100.00% | 100.00% | 100.00% | 100.00% |
| shear | dense24 | 100.00% | 94.88% | 3.57% | 3.66% |
| shear | snap | 100.00% | 94.88% | 74.29% | 74.29% |
| shear | cross4 | 100.00% | 99.24% | 93.93% | 93.93% |
| random | selected | 0.00% | 0.00% | 0.00% | 0.00% |
| random | dense24 | 100.00% | 1.67% | 1.16% | 1.25% |
| random | snap | 100.00% | 1.67% | 1.34% | 1.43% |
| random | cross4 | 100.00% | 0.83% | 1.34% | 1.34% |

Categorical F1 credits empty/empty, even if status unknown; this is an overlap metric, not verified absence. In permuted selected mode, all queries abstain; F1 reflects empty truth fraction only. Primitive micro precision/recall averaged across defined seed-direction strata; undefined precision excluded. Set composition not trained end-to-end, union of predicted edges.

| Graph | Policy | Primitive F1 | Recall | Precision | Unknown rate | Composed F1 | Composed precision |
|---|---|---:|---:|---:|---:|---:|---:|
| structured | selected | 84.17% | 88.89% | 73.23% | 33.96% | 78.14% | 43.55% |
| structured | pair | 84.43% | 90.14% | 71.14% | 32.92% | 76.71% | 37.83% |
| structured | dense56 | 63.41% | 61.13% | 57.59% | 50.21% | 65.16% | 31.51% |
| permuted | selected | 29.38% | 0.00% | — | 100.00% | 51.94% | — |
| permuted | pair | 27.71% | 0.00% | 0.00% | 98.13% | 51.81% | 0.00% |
| permuted | dense56 | 28.74% | 1.34% | 1.17% | 85.42% | 51.15% | 1.86% |

Selection slightly lowers mean structured primitive F1 relative to always-pair (84.17% vs 84.43%) and improves composition F1 (78.14% vs 76.71%) and composed precision (43.55% vs 37.83%). This is descriptive reuse, not independent confirmation. The categorical negative controls demonstrate absence of evidence, not that all possible arbitrary graph inference fails. Both dense and pair are weak there. Learned presence/absence and calibrated unknown vs confirmed empty remain separate follow-up requirements.

| Context policy | FP64 MSE | MAP recognition | INT16-storage MSE |
|---|---:|---:|---:|
| immediate | 0.027741 | 75.16% | 0.027740 |
| adaptive | 0.022102 | 82.76% | 0.022102 |

Adaptive mixture retains its prior advantage across equal-weighted schedules but is not universally stronger (IID and correlated bias caveats in 0009C). No automatic bypass detector fitted here.

## Storage quantization and package construction

Per-tensor symmetric signed INT16 quantization, scale max absolute value / 32767 (1 for all-zero tensor); rounded int16 little-endian base64 representation, reconstructed into FP64 for actual computation. Scalar variances, mixture weights and decision thresholds remain FP64 JSON numbers. These are storage comparisons, not native INT16 arithmetic. FP64 reference packages use decimal JSON numbers. Raw JSON bytes include newline, metadata and controls; gzip size measured only for standalone representative subset. Size improvement reflects binary/base64 representation and quantization relative to verbose decimal JSON, not a fourfold arithmetic-memory guarantee.

| Seed group | FP64 JSON bytes | INT16-storage JSON bytes | Reduction |
|---|---:|---:|---:|
| 0 | 127698 | 18542 | 85.48% |
| 1 | 127735 | 18541 | 85.48% |
| 2 | 127767 | 18543 | 85.49% |
| 3 | 163911 | 23511 | 85.66% |
| 4 | 127818 | 18545 | 85.49% |
| All five | 674929 | 97682 | 85.53% |

Selected geometric one-hop and path-16 accuracy unchanged in all evaluated groups/directions. Across all geometric controls maximum absolute aggregate accuracy change for any seed/direction/policy is 1.79%; quantized categorical primitive/composed F1 change zero in all evaluated answered models; contextual MSE maximum per seed/schedule/policy change 2.752447e-6. These are aggregate metric differences, not proof of bitwise per-query prediction equality. No fresh validation recalibration after quantization. Quantization changes continuous outputs and can change individual decisions, so keep FP64 comparison. 

## Actual standalone CPU benchmark

One representative archive-derived group-0 subset: local affine (both heads), shear bilinear and dense24 (both heads), structured pair and dense56 and context mixture. It is the exact committed [representative bundle](0009d-benchmark-bundle-int16.json), Git blob 4ab3ff8cecc74e69aeacffb0e0c17effa3139f7e; local transfer verified by identical blob hash. Runtime source local blob 566e1eb7992d9143a3169385f74e95369e4e49ac matches repository. Benchmark source local blob 73c1154879befeccf329fd99c30354fd5f014ac4 matches repository. Node v22.16.0 on Linux x64 virtual container, reported AMD EPYC 9V74 80-Core Processor, 5 available logical CPUs, one JS process workload (no explicit parallelism, no affinity/load isolation). No internet access from container; repository inputs accessed via connector and exact representative file transferred manually. This is real standalone container execution, not physical user runner evidence. The complete five-group accuracy replay ran in available JS tool; separately committed standalone verifier reconstructs bundles and replay from archive files, not yet executed end-to-end in local Node because full archives were inaccessible there.

Representative package JSON 9,458 bytes, gzip level 9 6,324 bytes; selected-only subset (remove comparator heads) 3,105 JSON bytes and 1,556 gzip bytes. Runtime module 6,546 source bytes (Node executable and OS excluded). Decoded representative tensor, variance and mixture weight arrays total 25,176 bytes, excluding container overhead, metadata, codebook and work buffers. Runtime holds decoded FP64 weights. Full/slim initialization both read the full 9,458-byte file, slim then prunes controls before decode; slim size is measured serialization of pruned data, not a separate disk-read benchmark.

Seven fresh subprocess trials each for full/slim startup; external parent spawn-to-exit elapsed includes Node startup/imports, parsing, decode, result serialization and teardown. Child measured init comprises file read, parse and decode (slim clone+prune included). Each workload in separate process, one warmup batch and nine measured batches, fixed repeated request sequences; timing is p50/p95 of batch-average microseconds per request, not individual latency percentiles. Nearest-rank p95 of nine is maximum. Checksums recorded; distinct methods need not return same outputs. Mixed requests interleave identical 16-hop shear, primitive 64-candidate categorical and contextual observations (500 each per batch). Selected uses bilinear, pair, adaptive mixture; baseline dense24 direct, dense56, memoryless mixture. Context state advances across batches, so warm checksums can differ from steady-state. Isolated dense/pair workloads use prefixes of same deterministic query sequence with different batch sizes, not equal numbers of repeated queries. Cache stores predicted answer sets for all directions/relations/origins of the known codebook, not true held-out facts; reported cached query kernel returns checksum directly from stored arrays rather than full dispatch/object serialization. Cache result verified via aggregate repeated-cycle checksum; not exhaustive per-query assertion. Initial cache checksum check used unequal partial periods and failed; adjusted batch sizes to whole multiples of the 256-query repeating pattern, and reran entire benchmark. Mixed full/slim checksum identical in all nine measured batches. No external services/IO in warm kernels.

| Startup | p50 process ms | p95 process ms | p50 internal init ms | p50 peak RSS MiB |
|---|---:|---:|---:|---:|
| startup_full | 46.61 | 53.11 | 2.666 | 31.61 |
| startup_slim | 42.56 | 59.11 | 1.768 | 27.99 |

| Workload | Queries per batch | p50 µs | p95 µs | Median queries/s | Peak RSS MiB |
|---|---:|---:|---:|---:|---:|
| local16 | 1000 | 15.000 | 16.192 | 66666 | 36.74 |
| shear16 | 1000 | 15.172 | 19.442 | 65911 | 36.96 |
| dense16 | 1000 | 28.607 | 31.859 | 34957 | 35.87 |
| cross16 | 100 | 247.987 | 267.423 | 4032 | 37.23 |
| pair_query | 5120 | 2.389 | 2.618 | 418552 | 36.36 |
| dense_query | 250 | 118.746 | 129.908 | 8421 | 35.99 |
| immediate_context | 4000 | 2.767 | 5.580 | 361424 | 40.00 |
| adaptive_context | 4000 | 3.239 | 4.650 | 308695 | 37.88 |
| mixed_selected | 1500 | 7.071 | 14.784 | 141426 | 39.76 |
| mixed_baseline | 1500 | 49.099 | 50.961 | 20367 | 39.51 |
| mixed_slim | 1500 | 7.687 | 13.845 | 130091 | 40.49 |
| pair_cached | 20480 | 0.043 | 0.051 | 23449771 | 37.11 |

Mixed selected 6.94× median throughput vs mixed baseline in this one representative package; lower geometric/categorical compute dominates adaptive filter cost. No equivalent language-model token throughput or general GPU/CPU speedup claim. Mixed selected peak RSS 39.76 MiB, mixed baseline 39.51 MiB and mixed slim 40.49 MiB. Eager loaded comparator weights and JS runtime/allocator dominate at this tiny scale; slimmer serialization does not establish peak RSS savings. Startup RSS is lower in slim runs but cold elapsed has overlapping ranges. Pair cached lookup kernel p50 0.043 µs, cache build 6.084 ms, estimated compact ID+offset payload 2,654 bytes, actual typed-array and JS container overhead extra. Repeated known-codebook queries favor caching; cannot compare that kernel directly with unseen-entity inference. Cross4 adds substantial measured overhead vs direct; use only when needed and validate accuracy. Measurements are descriptive and hardware-specific. No network requests, physical LCI runner, production-sized training, model scaling curves, equal arithmetic/parameter budget or 1 GB production guarantee. This small prototype is under 1 GB in observed inference RSS and serialized size only.

## Verification and reproducibility

- [Protocol](experiment-0009d-protocol.md)
- [Typed runtime](../../scripts/raan/conditional-runtime.mjs)
- [Archive replay verifier](../../scripts/raan/verify-0009d.mjs) (full standalone invocation pending)
- [Replay results](experiment-0009d-replay-results.json)
- [Standalone benchmark source](../../scripts/raan/benchmark-0009d.mjs)
- [Measured benchmark results](experiment-0009d-benchmark-results.json) (compact transcription, all batch timings, checksums and subprocess resource samples; rounding of displayed raw times and repeated metadata omitted)
- [Representative standalone package](0009d-benchmark-bundle-int16.json)
- Group 0: [FP64](0009d-bundle-0-fp64.json) · [INT16 storage](0009d-bundle-0-int16.json)
- Group 1: [FP64](0009d-bundle-1-fp64.json) · [INT16 storage](0009d-bundle-1-int16.json)
- Group 2: [FP64](0009d-bundle-2-fp64.json) · [INT16 storage](0009d-bundle-2-int16.json)
- Group 3: [FP64](0009d-bundle-3-fp64.json) · [INT16 storage](0009d-bundle-3-int16.json)
- Group 4: [FP64](0009d-bundle-4-fp64.json) · [INT16 storage](0009d-bundle-4-int16.json)

Run from repo root: `node scripts/raan/verify-0009d.mjs` and `node scripts/raan/benchmark-0009d.mjs > raan-0009d-local.json`. Node 22+; no external packages. Optional RAAN_BUNDLE path for representative package. No user live hub changes. Initial archive creation exceeded connector call limit after some files were committed; reconstructed missing bundles from committed routing and exact archived weights, checked lengths against executed records and readback-verified each. Runtime, representative package and benchmark source verified by matching Git blobs in container and repository. Source reproducibility and full physical runner remain distinct verification requirements.

## Stage 010 proposed next

0009 staged synthetic confirmation and standalone prototype benchmarking executed; physical runner and semantic benchmark not complete. Begin 010A with validation-gated hybrid categorical reasoning: compact pair proposal + conditional/symbolic verification, explicit source existence/unknown/confirmed-empty, calibrated sparse positives, composition false-positive control, fresh held-out entities and rare strata with sufficient independent examples. Then 010B common-mode/biased context and explicit reliability/abstention; 010C mixed-task learned dispatch with task-label leakage control, calibration and lazy modules; 010D physical runner and scaling (package bytes, cold/warm latency, peak training and inference RSS separately, caches, optimizer, full integration). Keep prior negative mechanisms optional; do not promote to production or claim general intelligence. 
