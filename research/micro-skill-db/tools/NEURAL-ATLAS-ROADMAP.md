# Neural Atlas & Pulse Explorer — dedicated forward-development map

Version 0.1 | 2026-12-10 | Track NA (parallel to MSDB core research)
Research basis: [charter](NEURAL-ATLAS-RESEARCH.md). Scope: archived neural models, structural and execution atlas, reversible editor, controlled experiments, qualified skill extraction. This is not a replacement for the existing MSDB roadmap. No release dates implied; gates are evidence-driven.

## Workstream map

| ID | Workstream / milestone | Prerequisites | Acceptance evidence | State |
|---|---|---|---|---|
| NA-01 | Source identity and full tensor summary atlas | Exact source hash | Count conservation, verified tensor manifest, all tensor measurements, immutable provenance | Qwen specimen verified; other models unassessed |
| NA-02 | Proximal structural browser and reversible editor | NA-01 | Bounded viewport, independent upstream/downstream controls, stable tensor IDs, actual ablation/inversion materialization, headed proof | Initial Qwen implementation verified |
| NA-03 | Live input-to-output pulse instrumentation | NA-01 | Actual tokenization, full logits, stage capture, grouped reconstruction checks, headed playback | Initial Qwen implementation verified; reference equivalence open |
| NA-04 | Matched comparative pulse analysis | NA-03 | Same-position alignment, raw vectors, cosine/delta metrics, identity negative control, real input pair | Verified |
| NA-05 | Comparative 3D inspector | NA-04 | Shared coordinates/scales, signed change, edge filtering, selected voxel details, explicit zero/hidden counts, desktop/mobile headed proof | Runtime fault repaired; headed regression pending |
| NA-06 | Independent inference fidelity | NA-03 | Same exact model + token IDs in independent runtime; per-logit error/ranks, multiple prompt lengths, declared tolerances, failure records | Implemented; independent native gate pending |
| NA-07 | Raw scalar drill-down | NA-01, NA-03 | Selected row/column ranges, exact dequantized weights and activation products, reconstruction checks, bounded requests | Initial exact-slice backend and microscope implemented; native pending |
| NA-08 | Archive inventory and permanent indexing | NA-01 | Read-only inventory across available archives, content hashes, per-model coverage ledger, resumable mapping, no duplicate source copies | Planned; requires archive access |
| NA-09 | Full model 3D LOD scene | NA-05, NA-07 | Persistent object identity across LOD, independent dependency depth and geometry, cache/edge budgets, frame time benchmarks | Planned |
| NA-10 | Reversible runtime interventions | NA-02, NA-06, NA-07 | Model hash unchanged, sham=1/restore baseline, actual runtime patch application, paired output/activation records | Planned |
| NA-11 | Repeated matched causal studies | NA-06, NA-10 | Repeated baseline, matched random controls, held-out prompts, effect sizes, null/negative results | Planned |
| NA-12 | Model-agnostic adapter contracts | NA-08, NA-06 | Second architecture family independently verified, explicit unsupported operations, tokenizer/config identity | Planned |
| NA-13 | Capability extraction and MSDB integration | NA-11, NA-12 | Independently defined boundary contract, held-out qualification, cost comparison, publication gate, counterexamples | Planned |
| NA-14 | LCI workstation integration | NA-08, NA-09, NA-10 | Local-only service by default, explicit auth for remote access, sandbox paths, resource quotas, deployment and rollback evidence | Planned |

## Dependency and priority policy

Immediate lane: NA-05 comparative playback; NA-06 fidelity reference; NA-07 exact scalar drill-down. In parallel NA-08 archive manifest, source discovery and retention. NA-09 consumes the bounded raw/tile interfaces, not a precomputed dense graph. NA-10 must not be used to make causal claims before NA-06 establishes fidelity. NA-11 precedes NA-13 extraction. NA-14 integrates proven tools; do not make production deployment a substitute for validation.

Every feature must declare: input/output contract; model identity and tokenizer; relevant numerical precision; data ownership; memory/work/edge limits; test fixtures; proof artifact; known limitations; next gate. Status vocabulary: planned, implemented, fixture-tested, native verified, independently validated, blocked. A passing UI test is not inference equivalence. A source commit is not a completed native run. Failed experiments are preserved.

## Fidelity and optimization requirements

Fidelity: compare same token IDs with independent inference; test logits rather than just decoded text; explicit tolerance and top-k ranking; no implicit prompt alignment; true zero distinct from cutoff; signed means distinct from RMS; independent normalization for quantities with different units. Capture real activations and arithmetic; label illustrative views. Never infer functional connectivity from cosine alone. Capture full vectors only for selected positions by default; add selectable positions and raw-edge neighborhoods with explicit limits. Prefer append-only provenance and reproducible test cases.

Rendering: separate graph and geometric proximity; stable coordinates; far aggregates, mid tensors, near tiles, selected raw scalar points. Orbit/pan/zoom, layer/column/voxel spacing, threshold, edge cap, selection focus, shared comparison scale, keyboard navigation, mobile touch targets. Measure render latency, peak memory and artifact size before claiming performance. Move from Canvas projection to GPU instancing only when benchmarks justify it. Use local files and bounded cache, avoid loading all scalar weights into browser memory. No automatic model writes.

Archive: immutable content-addressed original, exact tokenizer/config identity, source metadata, tensor index, summary atlas, structural graph, LOD manifest, activation and overlay receipts, behavioral evidence. Distinct quantizations remain distinct identities. Do not store duplicate full float32 model. Full mapping means all stored tensors accounted for and accessible on demand; no requirement to precompute all pairwise statistical relations. CI artifacts are temporary, not durable archive copies. Permanent archive inventory requires actual filesystem access; no claim of mapping models we cannot inspect.

## Current experimental evidence and known anomalies

Original atlas run 48642667631: 291 tensors, 630167424 stored scalar values. Static viewer/editor run 48645503537 passed headed browser and actual overlay materialization. Pulse run 48648126404: 1+1= produced 2 then newline, 363 stages per pulse and 387 recorder checks per pulse, 24 browser assertions. Comparative run 48648874878: A=1+1= token IDs [16,10,16,28], B=1+2= [16,10,17,28]; position 2 changed, focus position 3. Actual A argmax 17 ('2'), B argmax 19 ('4', incorrect). A probability at A argmax 0.7710314817674527; B probability at B argmax 0.7666403975966496; JS divergence 0.5444578090984162 nats. First recorded threshold crossing 0:attention_context; identity control exactly zero, no crossing. 10 mathematical fixture checks passed. This is a descriptive result from independent dequantized implementation; do not attribute the arithmetic failure to the original model until reference runtime checked. Preserve evidence artifact 16457956405 and the run logs. No skill localization or causal claim.

## Checkpoint discipline

Update this map at each milestone with code commit, native workflow, measured output, artifact identity, failure and next step. Maintain separate core MSDB and neural atlas status. Prioritize fidelity gates over adding speculative semantic labels. No destructive changes, no automatic skill publication, no invented model inventory. Record deliberately deferred work rather than calling the entire program complete.

## Checkpoint: exact scalar inspection and independent reference gate

NA-05: initial headed run 48650744145 failed before screenshots at first-divergence navigation. Root cause: comparative draw() declared edges const, then reassigned it after filtering, causing a JavaScript runtime exception. Fixed at 783503a81c9d. No underlying comparison data changed. Requalification required.

NA-06: qwen_reference_fidelity.py (fa1418c1aafa) evaluates recorded token IDs on the identical SHA-pinned GGUF using llama-cpp-python 0.3.16 on CPU, no implicit BOS or sampling. Captures full 151936 logits for each of three existing pulses, independent top-10 and trace top-10, cosine, RMS/max error, relative L2, distribution divergence and argmax. Provisional engineering acceptance thresholds declared before execution: max absolute error ≤0.5, RMS ≤0.1, cosine ≥0.999, top-10 overlap ≥8, identical argmax. Native failure is retained as a diagnostic; it does not by itself prove a software defect, since precision and quantized accumulation differ. Do not loosen thresholds post hoc to manufacture a pass. If anomalous arithmetic persists in both engines, preserve it as model behavior; otherwise investigate rotary conventions, normalization, quantized kernels and capture alignment. Reference runtime API: https://llama-cpp-python.readthedocs.io/en/latest/api-reference/ . Wheel installation may fall back to a bounded native build.

NA-07: qwen_scalar_inspect.py (16bc492e6d0c) reads selected projection rows directly from the exact GGUF, verifies source and captured activation archive SHA, and recomputes actual w*x per selected coordinate. Up to 64 rows and 64 columns, max 4096 products. Full selected output rows are reconstructed from all input dimensions plus bias; remaining contributions outside the visible slice are recorded explicitly. Absolute/relative tolerance 5e-4/2e-4 for comparison to stored float32 activation. Supports all seven projection roles and final vocabulary logits. Exact-zero weights and exact-zero products counted separately. qwen_scalar_viewer.html (db581795c524) visualizes signed weights/products, exact-zero versus threshold-hidden cells, selected coordinate, strongest slice-row products, full-row reconstruction and error. It is a 2D microscope alongside the existing 3D views, not yet a live 3D raw-edge renderer. Headed tests and actual source fixture configured in CI. Existing evidence is used unchanged, so receipts are specific to the independent dequantized trace, not to llama.cpp. No production model modifications or MSDB fingerprint changes.
