# LCI research registration — model topology and execution

Date: 2026-12-10 (Alaska). Status: hypotheses registered; synthetic algebraic smoke test only. Names provisional. Preserve separately; neither requires modification of archived source weights.

## A — Serialized Atomic Model Execution (SAME)

Owner proposal: execute a 32 GB weight model on a machine with approximately 5 GB available memory, deliberately exchanging speed for capacity. Partition layer graphs and tensor matrices into individually addressable segments (1 GB down to roughly 1,000 parameters); serialize loading and execution, or distribute stages across small nodes. Investigate sparse neuron activation as a separate approximate or architecture-dependent mode.

### Exact execution hypothesis
A dense linear operator can be evaluated with tiles: y_j = b_j + sum_i W_ji x_i. Accumulate all required contributions before applying nonlinearities or normalization. Full transformer execution must preserve residuals, attention reductions, softmax, positional encoding, KV caches, and original layer dependencies. A physical tile is not necessarily an independently functioning neural region. Quantization changes numerical precision, whereas tiling changes residency and scheduling; compare to the same quantized reference. Memory-mapping alone does not enforce a strict RAM cap; measure OS page cache and allocator behavior. Keep dequantization workspace bounded.

### Runtime design
- Read-only source checkpoint and versioned manifest: tensor name, layer, shape, dtype, offsets, quantization group alignment, checksum, dependency edges, logical tile coordinates.
- Budget scheduler accounts for resident weights, activations, KV cache, accumulators, scratch buffers, runtime overhead and page cache. Distinguish system RAM and VRAM budgets.
- Stream/prefetch/evict tiles; checkpoint safe boundaries, preserve token/session state. Do not assume prefetch has no memory cost.
- First local layer streaming, then sublayer and tensor tiling, then distributed pipeline; only subsequently investigate predictive sparse activation and on-demand reads. Preserve exact fallback and quality audit.
- Bandwidth illustration: if all 32 GB must be read each generated token, sustained 0.5 GB/s implies 64 s/token; 2 GB/s implies 16 s/token; 7 GB/s implies 4.57 s/token, before computation, assuming no overlap, using decimal units. Caching and batching alter actual traffic. No hardware benchmark inferred from these numbers.

### Laboratory gates
A0: synthetic dense/MLP tile equivalence and error tolerance. A1: real tiny transformer resident vs layer-streamed logits, token sequences, memory high-water marks. A2: same quantized checkpoint, 1 GB/256 MB/64 MB tiles and finer legal quantization-aligned tiles; measure I/O and kernel overhead. A3: hard budget sweep down to 5 GB, explicit host/GPU accounting, context-length sweeps, short generation and cold/warm runs. A4: 32 GB checkpoint under budget if feasible; report OOM or unacceptable latency honestly. A5: distributed stage partitioning with network latency, recovery and deterministic checkpoints. A6: sparse neuron routing vs exact reference, measure quality regressions and skipped computation. Track wall time, prefill/decoding latency, tokens/s, peak RAM/VRAM, bytes read/transferred, cache hits, power where measurable, perplexity/task scores and errors.

## B — Fractal Model Unfolding (FMU)

Owner proposal: expand a 5 GB small model into four parallel structural branches: original, inverted, reversed/mirrored, and inverted+reversed. Bisect and recursively reflect model grids into discrete segments, examining whether differently transformed activation paths can support richer inference, and whether distributed hardware can evaluate them. Four full independently stored copies would be 20 GB of weight storage; shared views may avoid duplication but not necessarily runtime costs.

### Distinct transformation classes
- Function-preserving hidden-neuron permutation: W_in' = P W_in, b' = P b, W_out' = W_out P^-1. Coordinate changes preserve function when all relevant tensor dependencies are transformed. Mirroring a hidden layer under this rule is a negative control, not added intelligence.
- Uncompensated index reversal or sign inversion: generally changes the function, often destructively. Test in sandbox only. Inversion here initially means weight sign negation, not matrix inverse, reciprocal, or bitwise complement. Define reversal as within eligible hidden dimensions, not reversal of transformer layer order or token order; these are distinct experiments.
- Widened block-diagonal replication: equivalent independent paths until fusion; baseline can be function preserving with normalized output fusion. Learn cross-branch mixing, routing, or residual corrections to exploit additional capacity; identity-compatible initialization is an option. A learned router or adapters introduce new learned information and must be counted.
- Recursive unfolding: k levels create 4^k logical branches if all retained. Explore pruning, weight tying, conditional branch routing, segment-specific activation, and communication between branches. Do not assume self-similar visual geometry implies useful computation.

### Controls and gates
B0: exact permutation equivalence and raw transformation divergence; test hidden tensors, not just sampled outputs. B1: single small model, four identical deterministic branches, four symmetry-compensated branches, four raw transformed branches. B2: compare standard diversity controls (sampling, independent adapters or models), logit averaging and learned fusion; evaluate held-out quality, calibration, diversity and correlation. B3: train small cross-branch adapters/routing, compare to equally resourced widened model, ordinary ensembles, and additional single-model inference compute. B4: recursively unfold to 16 branches only if 4-branch gains justify it; sparse routing and ablation. Use equal token budgets, compute and parameter/storage accounting where possible; record non-matched comparisons separately. Track multiple seeds, held-out reasoning and factual tasks, latency, memory, energy, throughput, accuracy and negative results. Success requires repeatable quality gains over compute-matched controls, not simply a larger parameter count.

## Initial executed synthetic smoke test (not an LLM benchmark)
NumPy float64, seed 20261210, batch 16, input 64, hidden 128 ReLU, output 32; random weights and bias. Compared full MLP vs tiled linear accumulation (8, 16, 32 tile widths); max absolute errors 1.332e-15, 1.332e-15, 1.110e-15 respectively. Compensated hidden reversal error 2.220e-15; uncompensated hidden reversal error 3.678889; raw sign inversion of both weight matrices and bias error 5.920184. These measurements show the algebraic distinction only; no LLM, quality, throughput, disk-streaming or low-RAM proof. No actual 32 GB model or physical LCI hub was tested.

## LCI integration proposal
Use Warden for manifest verification, Viewer for graph and tile inspection, Editor for sandboxed transformations, and worker scheduling for budget-aware execution and multi-node handoff. Keep source archive immutable. Shared research artifact schema should record source hash, graph/manifest versions, transformation definitions, seed, hardware, run commands, raw metrics and failure details. No live deployment or repository update claimed.

## Prior work / reading
- FlexGen (2023): https://proceedings.mlr.press/v202/sheng23a.html — memory hierarchy offloading and batching.
- LLM in a Flash (2024): https://aclanthology.org/2024.acl-long.678/ — on-demand flash-to-DRAM loading.
- PowerInfer: https://arxiv.org/abs/2312.12456 — activation locality and sparse offloading.
- Petals: https://arxiv.org/abs/2209.01188 — distributed transformer execution.
- Git Re-Basin: https://arxiv.org/abs/2209.04836 — hidden-unit permutation symmetry.
- Net2Net: https://research.google/pubs/net2net-accelerating-learning-via-knowledge-transfer/ — function-preserving widening/deepening.

Prior art establishes related mechanisms, not novelty or efficacy of the proposed combination. Research status: preserve both hypotheses for later dedicated laboratory testing.
