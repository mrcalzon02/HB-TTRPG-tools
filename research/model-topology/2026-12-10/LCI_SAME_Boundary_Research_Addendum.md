# LCI SAME — Boundary-preserving execution and adaptive compute
Date: 2026-12-10 (Alaska). Addendum to SAME/FMU registration. Provisional terminology; no production deployment.

## Owner extension
Preserve the computational edge topology of a model across serialized spatial/weight partitions. Each tile contributes to unresolved interactions, later tiles complete the shared state, and the resulting layer output feeds the next layer. Investigate whether the same execution substrate can support efficient inference on frontier-scale models, conditional computation, sequential reasoning and parallel resolution of conflicting inference. Preserve “exponent manifolds” as an open owner term: one proposed operational interpretation is recursively branching candidate inference with selective expansion and verification; not an established definition.

## Boundary contract
Use a logical graph, not physical proximity of indices: dense layers have nonlocal edges. A tile describes tensor coordinates, source/destination dependencies, partial accumulator, expected contributions, precision and completion state. For linear maps, sum all input-block contributions before bias/nonlinearity (bias exactly once). For attention merge running maxima, exponent sums and weighted value sums using a stable online softmax; masked-out blocks contribute zero. For normalization maintain full required statistics; for gated MLP preserve matched gate/up values, nonlinearity and reduction before next residual. Preserve positions, KV cache and layer dependencies. Release outputs when their dependencies are resolved, not merely when neighboring regions have run. Exact tiled execution is independent of weight precision and does not intrinsically reduce arithmetic; avoid confusing it with conditional activation or learned pruning.

## Executed smoke test SAME-BND-001
Reproduce: `OPENBLAS_NUM_THREADS=1 python same_boundary_smoke.py` (NumPy). Seed 20261210; 3 synthetic pre-norm transformer-like blocks, 23 tokens, hidden 32, FFN 64, single-head causal attention, RMS normalization, gated SiLU MLP and residuals, float64. Random weights; no trained checkpoint, positional encoding, cache, actual weight streaming or memory cap. All weights resident in this test. Compare final hidden states with dense reference. Maximum absolute errors: tile width 1: 4.440892098500626e-15; 4: 4.884981308350689e-15; 7: 4.6629367034256575e-15; 16: 4.440892098500626e-15. Negative control (independently normalized attention blocks averaged across valid blocks, tile width 4): 2.485971683522321. Assertions: correct path error <1e-10; negative control error >1e-3. Both pass. This is algebraic correctness evidence only, not memory, speed or intelligence evidence.

## Next gates
SAME-BND-002: randomized tile order, uneven dimensions, extreme logits, masks, quantization-aligned tiles, and incomplete/duplicated tile detection. SAME-BND-003: real checkpoint logits, token generation and measured capped RSS/VRAM, KV cache, cold/warm I/O and bytes moved. SAME-BND-004: distributed reduction, deterministic fault/retry tests and communication cost. SAME-ADAPT-001: exact full execution vs predictor-controlled sparse execution, confidence bounds and fallback. SAME-ADAPT-002: shared-prefix candidate branching, independent inference states, verifier and adaptive branch budget; compare fixed-width, best-of-N and sequential revision at matched compute. Evaluate quality, latency, energy, bytes moved, and failure rates. Keep separate from FMU weight transformations. No claim of new capability without trained-model benchmarks.

## Related primary research
- FlashAttention: https://arxiv.org/abs/2205.14135
- Blockwise Parallel Transformers: https://proceedings.neurips.cc/paper_files/paper/2023/hash/1bfd87d2d92f0556819467dc08034f76-Abstract.html
- FlexGen: https://proceedings.mlr.press/v202/sheng23a.html
- Switch Transformers: https://arxiv.org/abs/2101.03961
- Adaptive test-time compute: https://arxiv.org/abs/2408.03314
