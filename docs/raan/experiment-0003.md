# RAAN-0003 — Synthetic width, rotating multipliers, truncation and second-stage inverses

Date: 2026-12-06 (Alaska). Owner research direction: punch holes or bifurcate paths; wide input/output with narrow filtering and condensed logical operations; create synthetically larger networks from limited hardware through rotating multipliers and stage-two inverses. Proposed extensions, not claims of novelty or intelligence.

## Design distinctions

Physical parameter count, external dimensionality, resident state width, active compute width, logical depth, topology, and operations per inference are distinct. A wide interface does not imply wide independent weights. A shared narrow core may be time-multiplexed across blocks, frames or graph neighborhoods. Sparse routing, skip links and conditional branches can avoid unnecessary intermediate work; removing paths can also destroy useful connectivity. Preserve explicit forward and reverse indexes and measure connected components/reachability before pruning. A mask/truncation is not a rotation and is not invertible on arbitrary inputs if it reduces rank. Larger input sets can improve context when relevant, but do not automatically yield better inference.

## Candidate transforms

1. Rotating multipliers: for an orthogonal frame R_t and shared block matrix W, use T_t(x)=R_t^T diag(W,...,W) R_t x. Multiple frames can be summed, composed, or context-gated. R_t can be fixed/generated (signed Hadamard, permutation, Givens rotations), learned with counted parameters, or selected by a small controller. Repeating a bare cosine scalar does not recover discarded data. Multiplicative modulation by diagonal gates, low-rank adapters and structured butterfly factors are related candidates.
2. Windowed compression: split transformed coordinates into disjoint masks M_i; apply a narrow operator to one window at a time. Summing all projected windows in the original frame can reconstruct the original input if no information was lost within each window. Repeated identical masks do not increase independent rank. General overlapping measurements need a well-conditioned reconstruction, not simple addition. Partial windows are deliberately lossy. Retain residual channels, full-width external state or streamed accumulation if reconstruction is needed. A nonlinear core can process each window, but reconstruction of the *processed* signal is not recovery of the original.
3. Stage-two inverse: distinguish inverse coordinate rotation R_t^T, inverse of the learned map if it exists, and backward hypothesis/replay. (AB)^(-1)=B^(-1)A^(-1) for invertible square maps; a pseudoinverse estimates a solution but cannot restore discarded nullspace components. Additive coupling is exactly reversible in real arithmetic: a'=a+F(b), b'=b+G(a'); recover b=b'-G(a'), a=a'-F(b). F,G themselves need not be invertible. Reverse stages in reverse order. Finite precision accumulates error. Retain both state halves; activation reconstruction may reduce training memory but does not remove the need for state.
4. Investigate wider interfaces, narrow hidden operators, depth through reuse, sparse conditional routing, hierarchical resolution, residual lanes and low-rank/dense/structured baselines. Nonlinear gates may expand useful functions beyond a single fixed linear transform; they do not grant arbitrary independent weights or free information. Nested cosine/tangent profiles and reverse-replay remain RAAN's separate mechanisms. Compare matched total bytes, compute, quality, latency and actual RAM, including metadata/indexes, rather than claiming a virtual parameter count is equivalent to a dense model.

Literature leads (verified primary publication pages in discussion): Dao et al., Learning Fast Algorithms for Linear Transforms Using Butterfly Factorizations (ICML 2019), https://proceedings.mlr.press/v97/dao19a.html ; Gomez et al., The Reversible Residual Network: Backpropagation Without Storing Activations (2017), https://www.cs.toronto.edu/~mren/research/revnet/index.html . These are precedents, not validation of RAAN.

## Executed experiment A — windowing versus destructive truncation

64 input coordinates, normalized signed Hadamard rotation, 8 coordinates per window, 64 seeded test vectors. Retain disjoint windows or repeatedly retain the identical first window. Energy is measured across all test inputs. No neural learning here.

| Distinct windows | Rank | Retained energy | Repeated identical window |
|---:|---:|---:|---:|
| 1 | 8 | 11.562% | 11.562% |
| 2 | 16 | 24.769% | 11.562% |
| 4 | 32 | 51.241% | 11.562% |
| 8 | 64 | 100.000% | 11.562% |

## Executed experiment B — train a shared rotating multiplier

A single 8×8 core is applied to eight blocks in each of three fixed frames (identity and two sign/Hadamard frames). The mean of the inverse-rotated outputs is a 64-dimensional linear map. Fit the 64 core weights by regularized normal equations on 48 input/output pairs; evaluate 64 separately generated inputs. Teachers: a known randomly generated core within the exact structured family, and an independently generated arbitrary dense matrix. Core is rounded to FP32; arithmetic is JavaScript double precision.

- Core weights: 64, 256 bytes vs 4,096 dense weights, 16,384 bytes (64× ratio for weight storage alone).
- Effective matrix rank: 64; nonzero entries above 1e-9: 512/4096. These entries are dependent, not independently trainable.
- Structured teacher held-out relative L2 error: 2.171915e-8.
- Arbitrary dense teacher held-out relative L2 error: 1.004249. This negative control illustrates restricted expressivity.

## Executed experiment C — inverse stages

Use the fitted core with tanh in both additive coupling updates, rotate/unrotate around each stage, and reverse the sequence of stages. Coupling retains all 64 state coordinates. The test measures roundtrip reconstruction, not prediction.

| Stages | FP64 relative L2 error | Rounded-FP32-state relative L2 error |
|---:|---:|---:|
| 1 | 2.03261e-17 | 2.54301e-8 |
| 4 | 3.58188e-16 | 7.16471e-8 |
| 16 | 1.19339e-15 | 2.42588e-7 |
| 64 | 3.04474e-14 | 4.76308e-6 |

## Reproduction and next steps

`node scripts/raan/experiment-0003.mjs > raan-0003-rerun.json`

The same function was executed in the available JS tool runtime. Node and target hardware performance not verified. [Raw results and trained weights](experiment-0003-results.json). All five assertions/check groups passed. No end-to-end neural or semantic training in this increment; least-squares core fitting and nonlinear coupling roundtrip only. Next: train nonlinear recurrent narrow-core models with context-conditioned frame selection, compare truncation/skip-residual/butterfly/coupling and wide dense baselines on held-out associations, count every byte and operation, measure peak memory, calibrate inverse ambiguity, test path pruning and reconnection.

