# RAAN-0010E2-C3 — Direct neural intervention and circuit transplantation

Date: 2026-12-07 Alaska. Parent modular architecture e021a0c8ff8bdaab43ddbdfdf7c53a915caa0d15. Owner-directed research extension; no production mutation. C3 follows C/C2 and supplies D1/D2/D3. A/B remain prerequisites for full evolutionary experiments.

## Operational design
- Inspect an accessible model's typed graph, checkpoint, activation distributions, incoming/outgoing weight blocks, biases, normalization, residual and attention connections; record provenance, input and task context. A stored tensor coordinate is not inherently a semantic neuron.
- Discover candidate regional circuits by task-conditioned activations, gradients, attribution, covariance and repeated motifs. Establish causal utility by held-out ablation, replacement and restoration. Include random and matched-size control edits.
- Describe ports, input/output representation, tensor layout, dtype, nonlinearities, normalization, recurrent state, vocabulary and modality encoder/decoder. Align by known transforms or fit an adapter from training-only paired activations. Verify alignment on fresh paired data. Do not assume coordinate matching from similar activation distributions.
- For donor preactivation W_d d+b_d and d=A x+c, exact affine input transplant is W'=W_d A, b'=b_d+W_d c. Transfer compatible activation and downstream readout. Permutations of hidden nodes require corresponding inverse downstream permutation. Nonlinear/basis-changing alignment generally requires a learned adapter or distillation.
- Insert in free slots or expanded graph first, or use constrained low-rank/delta updates with protected old-task regression checks. Compare replacement, masked fine tuning, adapter-only, frozen transplantation, fresh training and joint training. Count all changed weights, structural and adapter bytes, active compute and transfer costs.
- Create immutable parent and child hashes, reversible sparse weight diffs where applicable, exact shape validation, numerical finite checks, bounded edit norms, provenance and independent held-out task and retention tests. Quantized models require explicit dequantization/requantization error accounting. Do not automatically overwrite live model weights.
- LCI Editor operates on sandboxed candidate artifacts; Viewer/inspection and Warden/qualification functions may supply evidence when implemented. Candidate cannot change evaluator, authorization or runtime policy. Use accessible weights and permitted licenses/data. LCI model registry can activate qualified versions through atomic manifest replacement and rollback, not unsupervised in-place edits.

## Pilot executed (algebraic sanity check)
Five seeds, 256 fresh numeric inputs per seed, four controlled transplant modes. Two existing tanh units operate on visual-labeled numeric features; two donor units operate on audio-labeled numeric features in a known affine coordinate frame. Outputs are two scalars. No training and no actual media. In aligned mode use two additional nodes and the appropriate donor readout, preserving old region. Unaligned mode ignores known transform; no-readout removes donor output; overwrite-active replaces original units and retains original output coefficients, demonstrating interference. Mean RMSE across seeds:
| Mode | Original output | Added output |
|---|---:|---:|
| aligned | 0 | 9.3051e-17 |
| unaligned | 0 | 1.17598 |
| no-readout | 0 | 0.99020 |
| overwrite-active | 1.93429 | 9.3051e-17 |

Aligned maximum error 8.8818e-16, original exact. All assertions passed. 1,280 unique seeded input instances, 5,120 mode evaluations. This is an exact affine mapping control on fixed randomly generated circuits, not discovery of meaningful learned nodes, proof of real multimodal transfer, compression, or faster execution. Adding nodes increases storage/compute in this simple representation. Source executed in JS tool; standalone Node and target hardware not tested.

[Executable](../../scripts/raan/experiment-0010e2-c3-pilot.mjs) · [Raw results](experiment-0010e2-c3-pilot-results.json)
Reproduce: node scripts/raan/experiment-0010e2-c3-pilot.mjs

## Remaining C3 progression
C3a: learned donor circuits and protected recipient tasks, controlled ablation and activation-based selection; compare matched random regions.
C3b: recover unknown permutations and affine mappings from training-only paired activations; compare held-out function retention and adapter costs.
C3c: transplant into existing active regions using constrained direct weight edits; sweep interference and edit norms, compare adapter/fine-tuning and fresh-training controls.
C3d: real typed text/image/audio feature adapters, multi-task evaluation and composition; include missing modality and negative control.
C3e: reversible editor package, hash/diff receipts and isolated LCI qualification, followed by hardware measurement and owner-controlled promotion.
No C3 stage beyond the algebraic pilot is represented as complete. Direct edits are an additional evolutionary operator, not a replacement for evidence-based evaluation.
