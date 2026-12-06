# RAAN-0005 — Amplitude-driven decay, magnification and dynamic retopologization

Date: 2026-12-06 (Alaska). Owner proposes amplitude-dependent node decay or magnification and dynamic retopologization. Executed synthetic fixture; no new general intelligence or efficiency claim.

## Design: keep activation, gain, utility and topology separate

For a node i, instantaneous activation a_i may be signed. Estimate amplitude A_i(t)=sqrt(EMA(a_i²)); optionally estimate by context, normalize by layer or feature scale, and maintain rare-event maxima/counts separately. Do not equate raw activation with contribution: a small activation can be multiplied by a large downstream weight, and a large activation can be irrelevant. A node's gain g_i multiplies its output, z_i=g_i*a_i. Gain is a separate state, bounded and smoothed. Candidate decay/magnification: update log gain toward a target based on context, measured utility, and amplitude, then clamp; or use an explicit loss gradient with respect to gain. Avoid unconditional positive feedback; even bounded per-hop multipliers above one may grow exponentially across depth. Use normalization, damping, spectral/Lipschitz constraints where appropriate, and finite iteration limits. Do not claim physical amplitude or new information.

Utility can be measured by ablation Delta_i=L(mask without i)-L(mask), conditional on task/context. Maintain independent gradient magnitude, output contribution and confidence. Protect rare but high-utility routes, user locks, evidence-bearing nodes, and reachability. Low utility may suggest decay toward a dormant gain, then reversible quarantine; high utility may suggest magnification or regrowth, subject to budgets and held-out evaluation. Negative spatial retopologization is loss-based, not negative-weight pruning. Retroactive repopulation restores archived topology/weights under current validation. Distinguish transient topology (context-specific active mask) from persistent structural changes (transactional graph rewiring, new revision, reverse index update). Store only allowed candidate nodes, budget metadata and inactive archives, cap churn and use hysteresis and cooldown. No training-weight mutation as a side effect of ordinary inference. Training/maintenance can promote tested structural revisions.

Precedents: activation-based neuron pruning, e.g. Hu et al. Network Trimming (2016), https://arxiv.org/abs/1607.03250 ; learned channel scales, Liu et al. Network Slimming (2017), https://openaccess.thecvf.com/content_ICCV_2017/html/Liu_Learning_Efficient_Convolutional_ICCV_2017_paper.html ; dynamic sparse training, RigL (2020), https://proceedings.mlr.press/v119/evci20a.html . Related, not identical.

## Executed experiment — rare amplitude, gain shift and context-conditioned topology

Twelve fixed feature nodes, three supplied context labels. Two useful features per context: a common bounded tanh signal and a rare pulse of amplitude 0.06 with probability 0.125, multiplied by 12 in the teacher. Six high-amplitude distractor features. Fit one 12-coefficient readout on 384 baseline examples using normalized gradient updates, five deterministic seeds. Construct fixed or context-specific masks of two active readout terms using 288 separate calibration examples: highest RMS activation versus exact loss ablation. Test on 768 new examples per seed. This is intentionally a counterexample to raw amplitude selection, not a representative natural-language dataset.

Then introduce known teacher gain shifts (common/rare: [1.6,0.7], [0.6,1.8], [1.2,0.55]) and fit gain multipliers on shifted labeled calibration data only; freeze base coefficients and masks. Each step computes normalized gain-gradient, bounds target to [0.5,2], smooths 0.8 old + 0.2 target. Sixty updates. Use held-out test set only for reporting, including intermediate trajectory. Context switches activate/deactivate selected edges without rewriting stored coefficients; actual node bank remains resident. No full hidden-network training.

| Mask / gain policy | Baseline test MSE | Baseline rare MSE | Shifted test MSE | Shifted rare MSE | Rare routes retained |
|---|---:|---:|---:|---:|---:|
| global_amplitude | 0.1494655 | 0.5782075 | 0.2067772 | 0.7661401 | 0/15 |
| contextual_amplitude | 0.1494655 | 0.5782075 | 0.2067772 | 0.7661401 | 0/15 |
| global_utility | 0.0964971 | 0.4836997 | 0.1505936 | 0.6438786 | 2/15 |
| contextual_utility | 0.0000000 | 0.0000000 | 0.0364798 | 0.1758034 | 15/15 |
| contextual_utility_adaptive_gain | — | — | 0.0003426 | 0.0016151 | 15/15 |

Illustrative repeated scalar gain (not a trained neural model): gain 0.8/1.0/1.2 repeated 64 times yields amplitudes 6.27710e-7, 1.00000e+0, 1.16842e+5 from unit amplitude. Per-stage gain cap alone is insufficient for stable recursive dynamics.

## Reproduction, boundaries, next steps

`node scripts/raan/experiment-0005.mjs > raan-0005-rerun.json`. Same function executed in available JS runtime. [Raw results and weights](experiment-0005-results.json). Six checks passed: fixed mask budget; bounded gain; balanced topology swap; finite loss; rare utility retention fixture; gain improvement under declared shift. Gain controller uses labeled shifted calibration and supplied context; it is not an autonomous unsupervised rule. All candidate features are retained and calibration evaluates them; not a measured active compute or RAM reduction. Context masks are switched at runtime but persistent edge evolution remains to implement. Compare actual learned hidden features, automatic routing, amplitude/gain/utility ablations, rare retention and sustained feedback stability; use transactional sparse graph edits with bounded archives and held-out validation. Hardware execution and target RAM unverified.
