# RAAN-0008H — Context recognition × adaptive hysteresis

Date: 2026-12-06 (Alaska). Final planned pairwise tranche; parent [0008G](experiment-0008g.md), checkpoint dd2497494814284db6c4877de6cdab13d7775d21. Extends [0007E](experiment-0007e.md) context fixture. Research-only; no LCI runtime changes.

## Protocol

Reuse five trained eight-node scalar predictors (57 parameters), three frozen context-specific gain vectors (24 values) and inherited 12-parameter linear recognizers from 0007E. Reconstruct its original data generation and exactly reproduce both immediate and fixed two-confirmation hysteresis metrics (MSE, rare MSE, context accuracy, switch counts) on original stable/rapid streams for every seed. New recognizer: 3-input/8-tanh/3-output network, 59 weights, Adam 0.02, 300 full-batch updates, supervised cross entropy on the exact original 480 labeled training rows. Raw cue recognizer uses three cue coordinates as logits without learned weights. Linear parent and nonlinear differ in capacity and optimizer; not equal-total-parameter controls.

For each recognizer fit one temperature on fresh balanced 960-row IID labeled calibration data (grid 0.5,0.75,1,1.5,2,3,4, minimize NLL). Separate 768-row validation stream per schedule selects one fixed context-change hazard from [0.01,1/32,0.075,0.15,1/3,0.5,2/3] by equally weighted validation hard-MAP MSE over all five schedules; ties prefer smaller h. No test-based selection. All other controller settings fixed in advance. Each inherited model seed [7,19,41,83,131] receives new independent stream RNG seeds, including separate state and observation RNGs. Five test schedules each 1,536 observations per seed: stable (geometric dwell, hazard 1/32), rapid (hazard 1/3), mixed (alternating stable/rapid every 192 rows), IID (hazard 2/3, uniform next context including staying), mixed-noisy (mixed, with uniform cue noise ±2.25 in every third 48-row block of each four-block cycle instead of ±1.35). Context changes choose uniformly among other states. The actual context, regime, target, rare label and schedule are never used by test routing; only current/past cue probabilities. Original teacher common/rare coefficients retained; rare probability 0.125. Independently generated observations, not independent new trained predictor seeds or semantic corpus.

### Policies

- Immediate hard: argmax of calibrated cue probabilities. Legacy fixed: same cue probabilities, two consecutive confirmations with probability margin at least 0.18; compare to previous context. Replay of old experiment uses original uncalibrated temperature=1.
- Fixed filter: 3-state causal posterior, predicted prior q_c=(1-h)p_c + h(1-p_c)/2, multiply by current cue probability, normalize. MAP or additional fixed probability margin 0.12.
- Adaptive filter: joint 9-state distribution over three regimes and three contexts. Regime transition probability 0.02 (uniform among other regimes). Conditional context transition uses new regime hazard 1/32,1/3,2/3; joint predict, multiply by cue probability, normalize. Marginalize regime to get context posterior; marginalize context to get regime posterior and expected hazard. Uniform initial distribution. This is a Bayesian-style filter with classifier probabilities as pseudo-likelihoods under a uniform class prior, not a learned exact emission model. Hazard support matches the synthetic generator and provides an advantageous prior.
- Adaptive MAP, adaptive filter with fixed 0.12 margin, or dynamic margin 0.02+0.16(1-min(1,expected_hazard/(1/3))). Additional margin only controls hard route commitment, not filtering. Adaptive MAP already incorporates temporal resistance.
- Immediate/fixed/adaptive soft: output weighted sum of the three frozen context predictions using the corresponding posterior. No additional trained predictor. A soft-mode context argmax and switch count are diagnostic only, not actual exclusive route switches. Soft output linear combination can alternatively be implemented as weighted gain vector (not benchmarked).
- Unit and global frozen gain controls; true-context oracle uses the hidden true class solely for evaluation.

For each of 3 recognizers × 10 policies × 5 schedules × 5 seeds evaluate same test rows (750 policy-stream evaluations, not 750 trained models). 75 static/oracle baseline evaluations. Record per-stream MSE, rare/common MSE, posterior NLL/Brier, MAP/hard context accuracy, actual/diagnostic switches, wrong switches (new pick is incorrect), switch-onset accuracy, time until first correct prediction within each true post-change segment (restricted mean delay, truncated at segment end), unrecovered segment fraction, estimated hazard, regime recognition, noise strata. No future observation is needed; verify each of 750 full traces agrees exactly with a separately run 73-row prefix.

## Equal-schedule aggregate results

Five-seed means, equal weight per schedule, not optimization targets. Rare MSE is mean of per-stream rare MSE. Delays in observations, lower is better; soft accuracy/delay describe MAP diagnostic.

| Recognizer | Policy | MSE | Rare MSE | Recognition | Restricted mean delay |
|---|---|---:|---:|---:|---:|
| raw | immediate | 0.036976 | 0.107124 | 68.17% | 0.414 |
| raw | legacy_fixed | 0.042929 | 0.118500 | 62.68% | 1.583 |
| raw | fixed_map | 0.030638 | 0.095606 | 76.05% | 0.767 |
| raw | fixed_margin | 0.031374 | 0.096600 | 75.51% | 0.856 |
| raw | adaptive_map | 0.029022 | 0.092246 | 77.59% | 0.776 |
| raw | adaptive_fixed_margin | 0.029439 | 0.093695 | 77.70% | 0.853 |
| raw | adaptive_margin | 0.029055 | 0.092432 | 77.69% | 0.808 |
| raw | immediate_soft | 0.029615 | 0.103018 | 68.17% | 0.414 |
| raw | fixed_soft | 0.025839 | 0.093661 | 76.05% | 0.767 |
| raw | adaptive_soft | 0.024190 | 0.091184 | 77.59% | 0.776 |
| linear | immediate | 0.036702 | 0.107201 | 68.08% | 0.417 |
| linear | legacy_fixed | 0.042208 | 0.115663 | 62.81% | 1.537 |
| linear | fixed_map | 0.030581 | 0.095300 | 75.77% | 0.793 |
| linear | fixed_margin | 0.030972 | 0.097035 | 75.49% | 0.861 |
| linear | adaptive_map | 0.028902 | 0.092559 | 77.53% | 0.700 |
| linear | adaptive_fixed_margin | 0.029173 | 0.093664 | 77.61% | 0.774 |
| linear | adaptive_margin | 0.028938 | 0.093328 | 77.57% | 0.731 |
| linear | immediate_soft | 0.029353 | 0.101867 | 68.08% | 0.417 |
| linear | fixed_soft | 0.025800 | 0.092857 | 75.77% | 0.793 |
| linear | adaptive_soft | 0.023962 | 0.090348 | 77.53% | 0.700 |
| nonlinear | immediate | 0.037213 | 0.108232 | 67.66% | 0.416 |
| nonlinear | legacy_fixed | 0.042429 | 0.118198 | 62.46% | 1.606 |
| nonlinear | fixed_map | 0.029434 | 0.094077 | 77.36% | 0.774 |
| nonlinear | fixed_margin | 0.029842 | 0.095284 | 77.14% | 0.822 |
| nonlinear | adaptive_map | 0.028062 | 0.092237 | 78.87% | 0.688 |
| nonlinear | adaptive_fixed_margin | 0.028253 | 0.091967 | 79.09% | 0.742 |
| nonlinear | adaptive_margin | 0.028068 | 0.092040 | 78.92% | 0.713 |
| nonlinear | immediate_soft | 0.028587 | 0.100234 | 67.66% | 0.416 |
| nonlinear | fixed_soft | 0.024928 | 0.091343 | 77.36% | 0.774 |
| nonlinear | adaptive_soft | 0.023174 | 0.088446 | 78.87% | 0.688 |

Nonlinear adaptive soft has lowest descriptive aggregate MSE (0.023174) and rare MSE (0.088446) across tested configurations: 37.73% less MSE than nonlinear immediate hard, 18.94% less than nonlinear immediate soft, 7.04% less than nonlinear fixed soft. These are exploratory comparisons, not selection on independent confirmation. It beats nonlinear fixed soft in 22/25 seed-schedule comparisons; it beats nonlinear immediate soft 20/25 (wins in every non-IID stream, loses in every IID stream). Nonlinear immediate hard is slightly worse in recognition and MSE than raw/linear immediate; the larger head is not automatically better without temporal processing. Nonlinear adaptive soft has slightly lower aggregate MSE than linear adaptive soft and raw adaptive soft. This gain is modest relative to temporal filtering and probabilistic output mixing; raw untrained cue scores are a strong control. Do not claim a general nonlinear classifier advantage.

Additional hard dynamic margin gives nearly unchanged aggregate nonlinear MSE vs adaptive MAP (0.028068 vs 0.028062) and slightly worse MSE than MAP for the raw and linear recognizers. The useful adaptation is primarily estimated context persistence in the filter; extra commitment threshold has no consistent added benefit. Fixed legacy hysteresis improves stable streams but performs poorly in rapid and IID streams. Its aggregate MSE is worse than immediate hard. Adaptive filter is not optimal for IID: residual history bias leads to slightly worse recognition and error than memoryless inference. Independent contexts should not be forced to retain history.

## Nonlinear head detailed results

| Schedule | Policy | MSE | Rare MSE | Recognition | Predicted/true switches | Restricted delay | Unrecovered | Expected hazard |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| stable | immediate | 0.036401 | 0.112554 | 68.14% | 763.0/52.8 | 0.418 | 1.13% | — |
| stable | legacy_fixed | 0.022961 | 0.087357 | 84.91% | 97.4/52.8 | 2.674 | 5.16% | — |
| stable | fixed_map | 0.015926 | 0.070399 | 91.95% | 154.4/52.8 | 1.075 | 2.60% | — |
| stable | fixed_margin | 0.015116 | 0.069387 | 92.76% | 122.8/52.8 | 1.147 | 2.60% | — |
| stable | adaptive_map | 0.014514 | 0.068369 | 93.39% | 118.4/52.8 | 1.195 | 2.60% | 0.107401 |
| stable | adaptive_fixed_margin | 0.014294 | 0.068128 | 93.63% | 98.8/52.8 | 1.282 | 2.95% | 0.107401 |
| stable | adaptive_margin | 0.014459 | 0.068866 | 93.48% | 109.0/52.8 | 1.264 | 2.60% | 0.107401 |
| stable | immediate_soft | 0.027893 | 0.101446 | 68.14% | 763.0/52.8 | 0.418 | 1.13% | — |
| stable | fixed_soft | 0.015638 | 0.074362 | 91.95% | 154.4/52.8 | 1.075 | 2.60% | — |
| stable | adaptive_soft | 0.014289 | 0.070818 | 93.39% | 118.4/52.8 | 1.195 | 2.60% | 0.107401 |
| rapid | immediate | 0.037694 | 0.109659 | 68.52% | 873.2/509.4 | 0.398 | 12.51% | — |
| rapid | legacy_fixed | 0.051355 | 0.134695 | 52.86% | 212.2/509.4 | 1.393 | 44.73% | — |
| rapid | fixed_map | 0.033194 | 0.097844 | 73.91% | 443.4/509.4 | 0.693 | 23.69% | — |
| rapid | fixed_margin | 0.034364 | 0.100890 | 73.19% | 404.4/509.4 | 0.741 | 25.22% | — |
| rapid | adaptive_map | 0.033329 | 0.102942 | 74.31% | 607.6/509.4 | 0.538 | 17.40% | 0.374818 |
| rapid | adaptive_fixed_margin | 0.033433 | 0.101362 | 74.49% | 535.6/509.4 | 0.593 | 19.79% | 0.374818 |
| rapid | adaptive_margin | 0.033477 | 0.102759 | 74.24% | 594.4/509.4 | 0.551 | 17.82% | 0.374818 |
| rapid | immediate_soft | 0.028188 | 0.101619 | 68.52% | 873.2/509.4 | 0.398 | 12.51% | — |
| rapid | fixed_soft | 0.027399 | 0.096759 | 73.91% | 443.4/509.4 | 0.693 | 23.69% | — |
| rapid | adaptive_soft | 0.026643 | 0.097703 | 74.31% | 607.6/509.4 | 0.538 | 17.40% | 0.374818 |
| mixed | immediate | 0.036651 | 0.096815 | 68.44% | 821.2/275.6 | 0.423 | 12.16% | — |
| mixed | legacy_fixed | 0.037133 | 0.099540 | 69.18% | 145.8/275.6 | 1.504 | 43.46% | — |
| mixed | fixed_map | 0.025473 | 0.082197 | 82.81% | 295.8/275.6 | 0.763 | 21.37% | — |
| mixed | fixed_margin | 0.025465 | 0.080902 | 82.72% | 267.8/275.6 | 0.811 | 22.46% | — |
| mixed | adaptive_map | 0.025504 | 0.082842 | 82.89% | 364.4/275.6 | 0.648 | 17.71% | 0.239365 |
| mixed | adaptive_fixed_margin | 0.025300 | 0.082723 | 83.27% | 319.0/275.6 | 0.704 | 18.50% | 0.239365 |
| mixed | adaptive_margin | 0.025341 | 0.082153 | 83.01% | 348.8/275.6 | 0.671 | 17.93% | 0.239365 |
| mixed | immediate_soft | 0.027731 | 0.091880 | 68.44% | 821.2/275.6 | 0.423 | 12.16% | — |
| mixed | fixed_soft | 0.022090 | 0.080109 | 82.81% | 295.8/275.6 | 0.763 | 21.37% | — |
| mixed | adaptive_soft | 0.021383 | 0.079662 | 82.89% | 364.4/275.6 | 0.648 | 17.71% | 0.239365 |
| iid | immediate | 0.036065 | 0.111622 | 68.80% | 1004.4/1021.0 | 0.352 | 23.70% | — |
| iid | legacy_fixed | 0.060852 | 0.154003 | 40.44% | 198.6/1021.0 | 0.892 | 59.04% | — |
| iid | fixed_map | 0.042379 | 0.120071 | 61.50% | 588.0/1021.0 | 0.563 | 37.56% | — |
| iid | fixed_margin | 0.043624 | 0.123298 | 60.18% | 539.2/1021.0 | 0.588 | 39.01% | — |
| iid | adaptive_map | 0.037076 | 0.110040 | 67.63% | 875.6/1021.0 | 0.411 | 27.31% | 0.523642 |
| iid | adaptive_fixed_margin | 0.038457 | 0.111256 | 67.19% | 789.2/1021.0 | 0.438 | 29.17% | 0.523642 |
| iid | adaptive_margin | 0.037328 | 0.110622 | 67.49% | 863.0/1021.0 | 0.417 | 27.70% | 0.523642 |
| iid | immediate_soft | 0.027418 | 0.101372 | 68.80% | 1004.4/1021.0 | 0.352 | 23.70% | — |
| iid | fixed_soft | 0.033385 | 0.110822 | 61.50% | 588.0/1021.0 | 0.563 | 37.56% | — |
| iid | adaptive_soft | 0.028187 | 0.102081 | 67.63% | 875.6/1021.0 | 0.411 | 27.31% | 0.523642 |
| mixed_noisy | immediate | 0.039256 | 0.110510 | 64.41% | 847.4/276.6 | 0.488 | 14.55% | — |
| mixed_noisy | legacy_fixed | 0.039842 | 0.115394 | 64.88% | 178.2/276.6 | 1.566 | 42.49% | — |
| mixed_noisy | fixed_map | 0.030199 | 0.099872 | 76.61% | 390.8/276.6 | 0.775 | 20.95% | — |
| mixed_noisy | fixed_margin | 0.030640 | 0.101945 | 76.82% | 355.0/276.6 | 0.820 | 22.53% | — |
| mixed_noisy | adaptive_map | 0.029886 | 0.096990 | 76.15% | 485.0/276.6 | 0.649 | 17.68% | 0.310070 |
| mixed_noisy | adaptive_fixed_margin | 0.029780 | 0.096365 | 76.86% | 433.4/276.6 | 0.692 | 18.55% | 0.310070 |
| mixed_noisy | adaptive_margin | 0.029737 | 0.095803 | 76.38% | 471.4/276.6 | 0.663 | 18.04% | 0.310070 |
| mixed_noisy | immediate_soft | 0.031705 | 0.104853 | 64.41% | 847.4/276.6 | 0.488 | 14.55% | — |
| mixed_noisy | fixed_soft | 0.026129 | 0.094664 | 76.61% | 390.8/276.6 | 0.775 | 20.95% | — |
| mixed_noisy | adaptive_soft | 0.025366 | 0.091967 | 76.15% | 485.0/276.6 | 0.649 | 17.68% | 0.310070 |

Adaptive MAP reaches 93.39% stable, 74.31% rapid, 82.89% mixed, 67.63% IID, 76.15% mixed-noisy recognition. Stable immediate 68.14%; rapid legacy fixed 52.86%; IID legacy fixed 40.44%. Estimated average nonlinear hazard stable 0.1074, rapid 0.3748, IID 0.5236 versus true 0.03125,0.3333,0.6667; not perfectly calibrated. In noisy mixed regime, increased cue noise can be mistaken for state volatility. Linear adaptive inferred hazard averages 0.12838 in true stable blocks and 0.36827 in rapid blocks for ordinary mixed streams, versus 0.19998 and 0.40497 in noisy mixed. This suggests cue uncertainty and environmental switching should eventually be estimated separately; not causal proof.

## Baseline controls

| Schedule | Mode | MSE | Rare MSE |
|---|---|---:|---:|
| stable | unit | 0.044181 | 0.129161 |
| stable | global | 0.042272 | 0.127682 |
| stable | oracle | 0.008718 | 0.055643 |
| rapid | unit | 0.044277 | 0.135849 |
| rapid | global | 0.042383 | 0.135990 |
| rapid | oracle | 0.008787 | 0.060303 |
| mixed | unit | 0.043517 | 0.125424 |
| mixed | global | 0.040632 | 0.119791 |
| mixed | oracle | 0.009520 | 0.057586 |
| iid | unit | 0.044607 | 0.140247 |
| iid | global | 0.042580 | 0.136494 |
| iid | oracle | 0.009139 | 0.060481 |
| mixed_noisy | unit | 0.044275 | 0.136093 |
| mixed_noisy | global | 0.042621 | 0.133783 |
| mixed_noisy | oracle | 0.008857 | 0.059209 |

Oracle still materially stronger. Rare-event errors remain substantial; aggregate soft weighting may reduce overall error while worsening rare error relative to hard MAP on particular streams. Evaluate rare strata and calibration, not only average recognition.

### Factorial effects

For nonlinear vs raw cue recognition, interaction = (nonlinear policy − nonlinear immediate) − (raw policy − raw immediate); negative MSE favors complementarity. Combined beats both = lower error than nonlinear immediate and raw policy within seed. This mixes the nonlinear-head change with calibration differences, and for soft includes both temporal inference and output mixing; full separate policy controls are above and in JSON.

| Schedule | Policy | MSE interaction | Combined beats both |
|---|---|---:|---:|
| stable | adaptive_margin | -0.001315 | 5/5 |
| stable | adaptive_soft | -0.000592 | 4/5 |
| rapid | adaptive_margin | -0.002369 | 4/5 |
| rapid | adaptive_soft | -0.001922 | 5/5 |
| mixed | adaptive_margin | -0.002216 | 4/5 |
| mixed | adaptive_soft | -0.002203 | 5/5 |
| iid | adaptive_margin | -0.000020 | 1/5 |
| iid | adaptive_soft | -0.001639 | 5/5 |
| mixed_noisy | adaptive_margin | -0.000202 | 1/5 |
| mixed_noisy | adaptive_soft | 0.000083 | 1/5 |

Descriptive five-seed paired results. Independent confirmation needed. Most promising provisional design direction is calibrated context probabilities, causal adaptive temporal filter and optional uncertainty-weighted outputs, with independent-context bypass and explicit confidence tracking. Do not promote additional hysteresis margin as mandatory.

## Verification and resources

5 newly trained heads, 1,500 optimizer iterations; 5 frozen base predictors and 5 existing linear heads reused. 38,400 unique test observations, 1,152,000 policy predictions, 750 prefix causality checks. Parent replay maximum difference 0; maximum nonlinear gradient discrepancy 3.929812e-11. All posterior normalization, finite and coverage checks passed. Raw per-seed files preserve trained nonlinear weights, calibration/validation candidates, stream seeds and all metrics (not all individual predictions or optimizer states); deterministic reproduction via source. Linear recognition 12 parameters/9 dense products, nonlinear 59 parameters/48 dense products plus nonlinearities, raw recognition no learned weights. Each recognizer uses one temperature. Fixed filter 3 state values, adaptive 9; naive implementation computes 81 joint-transition contributions per observation, not optimized. Hazard/regime transition metadata, posterior calculation, normalization, mixture computations, runtime container and predictor state add cost. Shared frozen base and gain tables are not free. No equal total compute/storage or measured latency, peak RSS, physical runner or standalone Node verification.

`node scripts/raan/experiment-0008h.mjs > raan-0008h-rerun.json`

- [Executable source](../../scripts/raan/experiment-0008h.mjs)
- [Summary, per-schedule metrics, factorial and paired effects, raw manifest](experiment-0008h-results.json)
- [experiment-0008h-run-7.json](experiment-0008h-run-7.json)
- [experiment-0008h-run-19.json](experiment-0008h-run-19.json)
- [experiment-0008h-run-41.json](experiment-0008h-run-41.json)
- [experiment-0008h-run-83.json](experiment-0008h-run-83.json)
- [experiment-0008h-run-131.json](experiment-0008h-run-131.json)

Limitations: supervised synthetic cue model, favorable known hazard support, fixed controller priors and hyperparameters, five inherited model seeds, fresh streams not fresh graph/semantic benchmarks, no actual hardware tests or statistical significance. Separate environmental volatility from observation noise, investigate learned persistence on mismatched regimes and unknown dwell distributions, and preserve immediate soft as independent-context control.

## Transition to 0009

All eight prespecified pairwise tranches now executed: 675 newly trained models/heads (including 5 in this tranche; policy evaluations not counted as training). Do not indiscriminately stack every mechanism. Plan selected candidate architectures with explicit matched controls, fresh seeds and unseen graph structures, independent semantic/context tasks, calibration and resource measurements. Revisit earlier negative results and compare against standard dense, multiplicative, lookup/graph and probabilistic controls as applicable. No full-model promotion or 1 GB performance claim.
