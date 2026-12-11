# Proximal Qwen weight viewer and sandbox editor

## Evidence

[Original weight atlas run 48642667631](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48642667631) completed successfully. Its [atlas artifact](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48642667631/artifacts/16453929270) contains actual measured weight images and `weights.json`, derived from the SHA-256-pinned Qwen2.5-Coder-0.5B-Instruct Q4_K_M GGUF. Stored tensors: 291; stored scalar weights: 630,167,424. The stored count includes separate input/output projections and should not be confused with the nominal model parameter class. The HTML embeds all 291 tensor shapes, quantization types and measured RMS from the successful run logs; tile arrays are loaded on demand from the artifact.

## Viewer

Open `qwen_proximal_viewer.html` directly in a modern browser. No server or network requests are required. The default graph represents the 24-block residual stream, with one aggregate for earlier and later collapsed blocks, input embedding and output projection/norm boundaries. Upstream and downstream dependency radii are independent (0–23 block steps); click a block or aggregated interval to move focus. Tensor detail radius 0–3 exposes seven projection matrices per nearby block, subject to the chosen node cap (32/96/128). All block-level counts include bias and normalization tensors, not just displayed projections. Distant RMS is weighted by scalar count, not the mean of tensor RMS. Dashed links denote membership, not proven causal influence. Focused tensor selection includes biases and norms in the inspector.

Load `weights.json` from the artifact for actual 40-by-40 (or smaller) tile RMS and signed mean. The importer checks model hash, tensor identities, dimensions, quantization, measured RMS summaries and finite tile values. It does not cryptographically authenticate the JSON file itself. Keep the original artifact or a separately authenticated hash. Tile rendering is bounded to a single selected matrix; the full atlas is retained in memory after import. Current implementation is 2D SVG/canvas, not a full 3D/GPU viewer or neuron-level dependency analysis. No timing or memory performance claim until measured. No inference activation data is available.

## Editor

Select a projection tile, specify a factor in [-2,2], and add an overlay. Zero ablates, negative reverses sign, one retains. Preview updates tile statistics analytically, not actual inference. Undo individual edits or clear the draft; export a model-bound JSON overlay. Maximum 32 distinct tiles and one million affected scalar weights. Original model remains immutable. The backend independently validates schema, hash, tensor name, tile coordinates, reconstructed bounds, factors and count; reads only selected dequantized row spans; writes original and replacement float32 arrays with a receipt. A new output directory is mandatory.

```sh
python -m pip install gguf numpy
python qwen_overlay.py model.gguf qwen-weight-overlay.json experiment-001
```

The resulting `tiles.npz` and `receipt.json` are reversible experiment records, not a merged GGUF or directly runnable model. Subsequent work must implement runtime overlay injection, independent behavioral testing and bounded raw-edge drill-down before claiming capability extraction. Overlay output is not published automatically. Preserve model and reference artifacts independently; GitHub artifacts expire. The headed Chromium workflow exercises navigation, viewport budgets, exact scalar conservation, mobile layout, tile selection, export, and actual ablation/inversion on the pinned GGUF. Native qualification pending at initial commit.

## Execution pulse explorer — actual text-to-output tracing

```sh
python -m pip install gguf numpy tokenizers
python qwen_pulse_session.py model.gguf tokenizer.json sessions --serve
# Open http://127.0.0.1:8765/
# Or capture a bounded request without the server:
python qwen_pulse_session.py model.gguf tokenizer.json experiment-001 --prompt "1+1=" --steps 2
```

Use the official Qwen2.5-Coder-0.5B-Instruct tokenizer.json; the tokenizer SHA-256 is recorded for each session, and special token IDs are checked. The model file must match the existing verified GGUF hash. No external request is made by the local viewer or server. Text may be used as a raw completion prefix or wrapped in a minimal user/assistant template. The experimental engine accepts at most 32 total input-prefix tokens and generates 1–3 greedy output tokens, recomputing the entire prefix for each pulse and stopping at the documented end tokens. It stores per-pulse trace.json and the selected position's full activation vectors in activations.npz, plus a session.json with decoded input/output and provenance. Session files contain user inputs; keep them local unless explicitly authorized for sharing.

The recorder implements Qwen2 float32 dequantized prefill: embedding, RMSNorm, query/key/value projections and biases, rotary positions (split-half, theta 1e6), grouped-query causal attention (14 query / 2 KV heads, 64 dimensions/head), output projection and residual addition, feed-forward normalization, SiLU gate × up, down projection and residual addition, final normalization, full vocabulary logits and greedy choice. Configuration reference: https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct/raw/main/config.json . 363 measured stages per pulse, 168 linear projection decompositions, 24 causal attention arrays. Each projection records partial dot products for 16 input groups × 16 output groups; reconstructing the original linear output from the grouped contributions is checked numerically before bias. This represents actual input-dependent arithmetic, not weight similarity or causal necessity. Bias, rotary, nonlinear and residual stages are represented separately. Output logits are evaluated in bounded row chunks; no full vocabulary contribution matrix is recorded. No equivalence to llama.cpp or an official inference implementation has yet been verified. Floating-point/quantization effects may change outputs.

The browser uses interactive 3D coordinates projected onto a Canvas surface: orbit, zoom, separately adjustable layer/column spacing and voxel size, measured RMS and signed-mean colors, contribution threshold and edge cap, selected-group isolation, stage and block navigation, pulse selection, and output token inspection. True zero RMS groups are omitted, while nonzero edges hidden by threshold or cap are explicitly counted. Gray dashed edges denote structural parents, not quantified causal influence. The 16-group activation display is distinct from the existing 40-by-40 weight tile atlas. The playback order is pedagogical, not the timing or scheduling of physical hardware. No causal intervention, learned semantic labels, arbitrary-model support, or full raw edge rendering is claimed. The local server binds only loopback, validates request origin/size, and stores each request in a new directory; it is not a production or remote-access service. The headed CI workflow sends a real text request to the local server and captures desktop/mobile proof. Native qualification pending at initial commit.

## Paired execution comparisons and research protocol

Read [the neural atlas research charter](NEURAL-ATLAS-RESEARCH.md) for mathematical definitions, hypotheses, falsification criteria, 3D LOD semantics, archive coverage requirements, controls, intervention and extraction methodology.

```sh
python qwen_pulse_compare.py baseline/pulse-00 variant/pulse-00 comparison.json
python qwen_pulse_compare.py --selftest
```

The comparison validates source-model identity, activation archive digests, aligned stage contracts, equal prefix length and focus position. It reports per-stage and group cosine alignment, delta RMS/max and relative L2; projection summary changes, attention deltas, full-logit output divergence and first threshold crossing. Undefined cosine/relative metrics are null. Comparing a trace to itself is an arithmetic negative control, not independent repeatability evidence. Real prompt-pair qualification is configured in native CI; results pending. The 3D comparative playback interface is not yet integrated.

## Dedicated forward-development map and comparative 3D viewer

See [NEURAL-ATLAS-ROADMAP.md](NEURAL-ATLAS-ROADMAP.md) for 14 evidence-gated milestones, fidelity requirements and parallel workstreams. Core MSDB development remains independent.

Open [qwen_comparison_viewer.html](qwen_comparison_viewer.html) locally and load variant-comparison.json or identity-comparison.json from the [verified paired experiment artifact](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48648874878/artifacts/16457956405). The viewer has synchronized stage timeline and block navigation, first-divergence jump, orbit/zoom, group selection, adjustable layer and column spacing, delta-RMS and cosine views, side-by-side A/B vector norms, globally consistent scales per metric, signed differences of projection contribution summaries, threshold/edge cap and hidden/zero counts. In norm mode no cross-pulse data flow is implied. For a projection, gray input group cubes are coordinate placeholders, not measured input activation values. Output-group delta is measured from full captured vectors. Signed edge differences are changes in summary statistics, not scalar weight changes. This is Canvas-projected 3D, not a full model GPU scene. The viewer validates report metadata but does not authenticate an arbitrary JSON file. Native headed qualification pending.

Run 48648874878 passed all paired tests. A=1+1= produced token '2'; B=1+2= produced token '4' (incorrect). First recorded divergence was block 0 attention_context, JS divergence 0.5444578090984162 nats; identity control exactly zero. Preserve this anomalous output; independent runtime equivalence remains a priority before attributing the failure to the original model. No changes to MSDB runtime fingerprints.

## Local runtime intervention and exact modified scalar inspection

Export a qwen.weight-overlay@1 patch from the proximal viewer. Start the existing loopback session server, load the overlay in the live pulse viewer and explicitly enable experimental execution. The recorded execution label stays separate from the draft selection. The original GGUF remains unchanged. Each modified matrix is copied before scaling, and each applied tile is recorded with exact original/replacement hashes. In CLI use:

```sh
python qwen_pulse_session.py model.gguf tokenizer.json modified-session --prompt "1+2=" --steps 1 --overlay qwen-weight-overlay.json
python qwen_scalar_inspect.py model.gguf modified-session/pulse-00 modified-scalar.json --stage 0:attn_q --overlay qwen-weight-overlay.json
python qwen_intervention_study.py model.gguf intervention-study
```

The controlled study captures six arms (baseline/sham/ablation/inversion/random-control/restored) and compares actual activation/logit vectors. Its target is predeclared, and its independent expected output is token 18 ('3'). Missing/mismatched overlays are refused by the scalar inspector; when present, the heatmap represents effective dequantized weights, not a rewritten source file. Compare arbitrary original and intervened captures with qwen_pulse_compare.py, which retains both intervention receipts. Native study and headed live-overlay qualification pending at commit time. This is a one-prompt exploratory intervention, not proof of a localized arithmetic skill. See the [roadmap](NEURAL-ATLAS-ROADMAP.md) for fidelity limits and next gates.

## Integrated workstation and matched intervention campaign

Start the loopback server and open http://127.0.0.1:8765/workstation . Load the verified Qwen atlas (original weights.json or archive atlas.json), inspect fixed block coordinates and select a tensor. The editor accepts the same validated atlas, while preserving its own draft state. Live pulse requests can inspect a 16×16 scalar neighborhood and hand the actual receipt to the microscope. The microscope now offers 2D matrix and 3D individual connection views with exact edge-count accounting, selection scope, independent spacing and bounded edge caps.

```sh
python qwen_intervention_campaign.py model.gguf campaign-001
```

Load campaign-001/campaign.json into the Campaign results tab or standalone qwen_campaign_viewer.html. Four prespecified arithmetic cases, seven arms each; control tiles matched using discovery baseline weight/contribution energies, not treatment or holdout outcomes. View probability-point changes, JS divergence, rank and evidence hashes. The 28-trace study is exploratory, not a qualified extracted capability. Native campaign and scalar-3D results pending at initial commit; prior workstation and live intervention passed runs 48674062669 and 48673957456. See the roadmap for details and limitations.

## All-projection localization and second decoder adapter

```sh
python qwen_localization_study.py model.gguf baseline/pulse-00 variant/pulse-00 localization-study
python neural_decoder_adapter.py smollm2.gguf smollm-proof --qualify
```

The localization study accepts the verified original aligned 1+1= and 1+2= discovery pulses, measures all 168 block projections at 40×40 tile resolution, selects one descriptive target and matched control, then evaluates three fixed factors on two prespecified holdout inputs. See the roadmap for the ranking, normalization, exact reconstruction, matching and bounded 18-trace protocol. Retain null or negative effects.

The new separate decoder adapter accepts only the two source-pinned exact GGUF files in its SPECS table. Install gguf, numpy and llama-cpp-python==0.3.16 for independent qualification. The neutral trace schema captures actual operations for each supported specimen, while the independent gate retains full reference logits and all error metrics. The Qwen-specific workstation and runtime are unchanged in architecture support; neutral-schema rendering and second-family intervention support are subsequent tasks. Native qualification pending.

## Architecture-neutral inspection and numerical fidelity diagnostics

Open the existing pulse explorer, import a neutral adapter case's trace.json, then load its associated fidelity.json via the independent receipt control. The viewer checks the exact trace file digest and displays case-specific numerical acceptance or failure. Qwen neutral traces passed; SmolLM2 trace captures are inspectable but failed the RMS and max-absolute logit gates. Neutral imports cannot use the Qwen live scalar endpoint. No acceptance thresholds changed.

```sh
python qwen_localization_scan.py --selftest
python neural_fidelity_diagnostics.py smollm2.gguf smollm-diagnostics
```

The localization scanner's original activation-slicing defect has been corrected and its non-square arithmetic fixture now precedes the real-model study. Diagnostics compare prefix length, single-token positions, reference batch size and raw/centered/affine residual metrics; this does not substitute adjusted values for actual logits or prove the origin of the discrepancy. The 28-trace matched campaign passed and produced no accuracy improvement, with discovery gains reversing on holdout inputs. See the roadmap for exact results and evidence links. New regression and diagnostic runs pending.

## Measured localization atlas inspector

Download the actual [localization study evidence](https://github.com/mrcalzon02/HB-TTRPG-tools/actions/runs/48679663620/artifacts/16471083466), extract it into a directory and run:

```sh
python qwen_localization_pack.py extracted-study localization-view.json
```

Open the Localization workstation tab (or qwen_localization_viewer.html) and import localization-view.json. View all five measured metrics, global matrix maxima, selected 40×40 tile atlas, exact coordinates and target/control dose results. Export a draft overlay for the selected tile, then explicitly opt into experimental execution in the existing Qwen pulse viewer. No automatic intervention or original model edits. The packer rechecks actual archive hashes, ranking and matching arithmetic; this is not a signed external evidence service. New headed proof pending.

The actual localization scan passed and found a 92-position target in block 11 key projection. Held-out probability contrast favored the target at all three doses, but top-one correctness did not improve. SmolLM2 diagnostics showed single-token error and one reference batch-size discrepancy; the original numerical fidelity gate remains failed. See the roadmap for exact measurements and limitations.

## Frozen localization replication and attention pathway audit

The frozen 30-trace replication passed: all three new addition prompts increased correct-token probability under target inversion, while all three subtraction prompts decreased it. Top-one accuracy remained 2/6. The localization and neutral trace viewers both passed headed qualification; SmolLM2 inference itself remains numerically unqualified.

```sh
python qwen_localization_audit.py extracted-dose extracted-replication audit.json
python qwen_operator_pairs.py model.gguf tokenizer.json extracted-dose/study.json extracted-replication/replication.json operator-study
```

The audit reopens actual stored vectors, verifies stage and output metrics, overlay and comparison identities, reported aggregates, and tests same-block GQA head isolation. Import audit.json independently in the Localization inspector to view per-head measured probability changes and correct-token logit margin. The new operator-paired study freezes the same target/control/dose and changes only the operator for each of four new matched operand pairs. Both new workflows are pending native results. See the roadmap for exact historical evidence and confounds. No source model writes or capability publication.

## Position-specific key projection mechanism study

The 40-trace operator-paired study passed but did not reproduce a uniform addition-specific effect: two positive/two negative probability interactions, 0/8 correct in baseline and both modified arms, mean margin interaction near zero. The nine-check attention inspector also passed. See the roadmap for exact results.

```sh
python qwen_key_position_study.py model.gguf extracted-operator-study/operator-study.json position-study
```

The new study probes the same frozen key tile at individual token positions for two previously measured contrasting cases, not a new holdout. Load position-study/position-study.json in the Localization inspector's Token-position mechanism section. Full block-11 arrays are stored in each trace's block11.npz; the receipt identifies the selected positions, attention changes, output effects and interaction residual. Position-scoped traces are explicitly labeled and cannot use the existing global-weight scalar inspector. Native results pending; original GGUF remains immutable.

## Exact position-scoped scalar inspection

For an existing mechanism capture, explicitly select a token position:

```sh
python qwen_scalar_inspect.py model.gguf position-study/4-1-addition/position-1 scalar-position-1.json --stage 11:attn_k --row 124 --col 828 --rows 4 --cols 23 --overlay position-study/4-1-addition/position-1-overlay.json --token-position 1
python qwen_position_attention_audit.py position-study attention-audit.json
```

Import the scalar receipt in the microscope, where the inspected position and original trace focus are distinguished. Position-scoped inspection requires the exact captured block-11 archive and overlay, and uses original weights outside selected positions. Only the block-11 key projection has full-position support in this capture format. The attention audit separately reconstructs rotary, causal scores, probabilities and context; inspect its signed direct score changes and redistributed probability changes. Both new qualification gates are pending. Previously qualified global inference, intervention and Windows/Linux MSDB regressions passed after the optional scope extension.

## Attention arithmetic inspector and independent operator-position holdout

Position-specific scalar reconstruction passed 44 checks and 1104 scalar products; both headed inspectors passed 20 combined checks. All 22 captured attention arithmetic reconstructions passed their numerical limits. Import attention-audit.json from run 48700435917 in the Localization tab's Attention arithmetic section to inspect signed score differences, softmax redistribution and masked positions. New headed arithmetic-view qualification pending.

```sh
python qwen_operator_position_holdout.py model.gguf tokenizer.json extracted-position-study/position-study.json operator-position-holdout
```

Eight unused inputs, frozen operator-position inversion and controls at the same or different positions. Two pairs share an expected answer despite a changed operator; two pairs have different answers. The new 48-trace study is separate from the previously selected mechanism examples. Native results pending. See the roadmap for all assumptions, numerical gates and confounds.

## Larger Qwen models and text-mediated inference transfer

The latest 48-trace position holdout passed, with 5/8 positive target operator probability effects but 0/8 correct across all arms. The direct-score/probability viewer passed 11 headed checks. See the roadmap for measured results and limitations.

```sh
python neural_scale_transfer.py qwen-0.5b.gguf source-proof
python neural_scale_transfer.py qwen-1.5b.gguf target-proof --source source-proof/handoff.json --map-all
python neural_scale_transfer.py qwen-3b.gguf target-3b-proof --source source-proof/handoff.json --map-all
# Arrange the three proof directories as evidence/0.5b, evidence/1.5b, evidence/3b:
python neural_scale_audit.py evidence scale-comparison.json
```

Install gguf, numpy, matplotlib and llama-cpp-python==0.3.16. Exact model hashes and configurations are in the neutral adapter; 3B is research-only under the publisher's source terms. The larger specimens default to 256 decoded rows per projection chunk. Import their atlas.json into the 3D network overview and neutral trace.json into Live Execution for read-only inspection; the actual live server and overlay editor remain 0.5B-only. Import scale-comparison.json into the Scale transfer tab. Reference-generated source text is retokenized and evaluated in each target; no raw weights or activations are transferred. Native larger-model and headed evidence gates are pending. Unchanged numerical acceptance limits; no general quality or capability-transfer claim.
