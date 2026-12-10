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
