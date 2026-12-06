# RAAN-0001 — First executable geometric and neural experiments

Date: 2026-12-06 (Alaska). Status: executed synthetic research baseline, not a validated semantic model.
Parent specification: [RAAN v0.1](../raan-research-v0.1.md).

## Reproduction

`node scripts/raan/experiment-0001.mjs > raan-0001-rerun.json`

The dependency-free JavaScript function was actually executed in the available JavaScript tool runtime before committing. The committed script wraps that same function; Node execution on the owner's machines is not yet verified. Deterministic pseudo-random seeds, explicit assertions, source and trained float32 weights are preserved. Runtime differences in floating-point transcendental operations may produce slight variation. [Raw result and weights](experiment-0001-results.json).

## Earlier examples: reproducible replacements

The earlier conversation gave illustrative or preliminary numbers without a retained executable receipt. These new runs supersede those figures; they do not pretend to reproduce undocumented configurations exactly.

- Nested cosine profile comparisons: cat/dog 0.986235, cat/tiger 0.889415, dog/tiger 0.835515. Profiles are hand-authored and positive; high values do not establish learned semantics.
- Tangent: all three vectors have cosine 0.6 to the reference; B/C = -0.28, B/D = 0.36. Residual norm 0.8, orthogonality checked.
- Iron: three manually entered two-hop paths to electrical conductivity, oxygen transport, wrinkle removal. No learned disambiguation.
- Shared linear operator: eight-dimensional rotation, 32 training and 64 separately sampled test vectors, 64 float32 weights (256 bytes). Batch gradient descent fits a known rotation. Reuse the same weights at each step.

| Depth | Mean L2 error | Mean cosine |
|---:|---:|---:|
| 1 | 3.638488e-7 | 1.000000000000 |
| 2 | 6.588467e-7 | 1.000000000000 |
| 4 | 1.227505e-6 | 1.000000000000 |
| 8 | 2.428069e-6 | 1.000000000000 |
| 16 | 4.832568e-6 | 0.999999999999 |

## First nonlinear programmatic neural network

A synthetic 5×5 toroidal graph has 25 concepts, four sinusoidal coordinates per concept and four typed relations: east, west, north, south. Train on all 100 one-hop edges. A compact MLP maps four state coordinates plus four relation indicators to four output coordinates via one tanh hidden layer; the same MLP is reused at every hop. Full-batch Adam, 1200 updates, seed 20261206, learning rate 0.015. No GPU or external ML library. Compare widths 4, 8 and 16, keeping data and training schedule fixed. Evaluate 256 seeded length-16 relation sequences, at prefixes 1,2,4,8,16. One-step edges are not held out, so this tests composition and error accumulation, not unseen edge learning. Some paths may repeat. Nearest known concept decoding is used only at the endpoint for free-running results. A separate snap-after-each-hop ablation uses the known codebook as additional information.

| Hidden width | Parameters | FP32 weight bytes | Training MSE | Depth 1 | Depth 2 | Depth 4 | Depth 8 | Depth 16 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 56 | 224 | 0.195836 | 54.69% | 15.23% | 8.20% | 5.08% | 4.30% |
| 8 | 108 | 432 | 0.003918 | 100.00% | 100.00% | 100.00% | 97.66% | 76.17% |
| 16 | 212 | 848 | 0.000010 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |

Exact graph lookup control: 100% at all depths, as expected for a fully supplied deterministic graph. This is not evidence that a neural network beats graph traversal. Identity and untrained baselines and snap-after-hop outcomes are retained in the JSON.

The parameter count is 13H+4 (8H input weights, H hidden biases, 4H output weights, 4 output biases). The packed training-pair float32 payload is 4,800 bytes. Actual JS arrays and interpreter overhead are larger; weight bytes are not whole model memory. No peak process RSS or wall-clock timing was measured, and the <1GB target remains unverified on target hardware.

## Conclusions and next experiment

The repeated operator provides genuine learned nonlinear computation at adjustable depth without storing a separate network for each hop. Depth can accumulate errors; compare the raw tables instead of assuming width is unnecessary. This fixture supplies the geometry and all direct links, so it does not establish language capability, neural compression superiority or semantic discovery. A one-seed width comparison is exploratory only.

Next: independent seeds and train/validation/test edge splits; irregular typed graphs with ambiguous senses; learned concept embeddings; nested cosine and tangent ablations; matched total-memory/compute comparisons and process-level profiling. Preserve negative results. Do not interpret quantized raw weight storage as verified training RAM.

Checks executed: cosine invariance and orthogonality; zero vector rejection; tangential identity; two-hop graph; rotation fit; finite improved neural loss; exact graph control; parameter count.
