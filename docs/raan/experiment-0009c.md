# RAAN-0009C — Context regulation under mismatched dwell and observation distributions

Date: 2026-12-07 Alaska. Parent [0009B](experiment-0009b.md), checkpoint f39167c2eba46db1d5004dc05e854c679c57f9cc. [Prespecified protocol](experiment-0009c-protocol.md) committed at ead5b0b6c229f34fb702d33d09c1eddff833ac7a before execution. Research-only; no LCI runtime changes.

## Design

Reuse five frozen 0007E eight-node scalar predictors, context gain tables, and five 0008H nonlinear 59-weight cue recognizers; no new neural optimization. Pair inherited seeds [7,19,41,83,131] with fresh stream seeds [1801,1907,2011,2131,2243]. Original 0008H stable/rapid one-cue nonlinear adaptive-soft scores replay within 1.38778e-17 for MSE and MAP accuracy. New observations provide two three-dimensional cue channels to ALL policies (not a one-sensor vs two-sensor comparison). Same teacher target and frozen context outputs for every policy. Each input contains an independent 0.125-probability rare scalar pulse, distinct from rare context identity. Test controllers receive only prepared cue evidence, with no access to true context/noise, schedule, input features, target or loss. Evaluation occurs after the causal decisions. Context labels supplied during calibration, not inference.

Fit shared class-specific cue means (nine values) and pooled isotropic single variance, or a two-component Gaussian residual variance mixture. Each calibration row has two conditionally independent three-dimensional cues; residual sum of squares over six coordinates. Mixture EM uses labeled context but not noise labels, 1800 independent balanced rows/seed, calibration standard deviations .5/1.5, weights .65/.35, 40 iterations, fixed initial variances .25/2.25 and weights .5/.5. Variance floor .01, cap16. Gaussian likelihood includes normalization term: log L = -3 log(2π variance) - residual/(2 variance). Monotonic EM checks passed. Independent mixture marginalizes reliability for each observation; persistent mixture propagates a two-state noise posterior. Both use the same fitted means/variances/mixture weights. Prior controls combine the two frozen nonlinear logits by summing and calibrating one temperature on fresh calibration NLL; this is an adaptation of the original single-cue method, not a literal old one-cue comparison. Common fixed hazard selected by mean validation NLL over 3 fixed Gaussian-emission policies and separate 768-row streams with geometric hazards .05,.25,.6 and noise renewal .06, std .55/1.6. Every seed selects .3. No test tuning.

Six fresh 1536-observation schedules per seed: long uniform dwell 40–110; mixed alternating blocks of 192 with dwell sampled 3–9 / 18–55 when a new segment starts (segment may cross block boundary); IID; rare short context with entry probability .06 on common-context departure, rare duration 2–4 vs common 10–40; long shared misleading bias during noisy periods; mixed heavy-tail contamination. Independently alternate quiet/noisy blocks (20–80/9–33), test sd .7/1.9, not calibration levels. Shared-bias rows shift both cue means 1.5 times the difference of a randomly chosen wrong one-hot and true one-hot; wrong context selected independently per observation, not a persistent identity. Heavy-tail rows independently triple channel scale with .12 probability. These violate centered isotropic, conditionally independent sensor assumptions. True noise label tracks underlying block, not actual per-channel outlier. Rare context prior intentionally mismatched (model symmetric). No known dwell schedule or noise labels at test.

## Controller variants

- Prior immediate / prior adaptive: frozen discriminative probabilities from summed logits and calibrated temperature. Old three-hazard filter [1/32,1/3,2/3] and .02 off-diagonal regime transition. 
- Single Gaussian / observation-specific mixture: identical class means, either pooled variance or two variance components marginalized independently for each row. Immediate inference uses uniform context prior; fixed or adaptive temporal state then multiplies by current observation likelihood.
- Fixed joint / adaptive joint: additional persistent reliability state. Fixed hazard h from validation; adaptive hazard grid [.015,.12,.4,2/3], renewal probability .02 to uniform states (includes possible same-state renewal); noise renewal .06 to fitted mixture proportions. Joint prediction first mixes hazard and noise state and then symmetric context transition, followed by likelihood and normalization. Context posterior is marginal over latent hazard and noise. The reliability model does not assume independent noise and volatility posteriors; coupling emerges through observations. Both controllers receive same evidence. Each context posterior weights the same three frozen output predictions. Model does not know true context frequencies or transition durations.
- Oracle uses true context only for diagnosis; global gain is context-free control. All classification and switch metrics for soft outputs are MAP diagnostics, not hard routing behavior.

This factorial separates adaptive hazard from Gaussian mixture reliability handling; comparisons between independent mixture and persistent mixture specifically isolate noise persistence while keeping emissions fixed. Comparison with inherited discriminative filter also changes observation model and hazard grid, so not a pure single-factor comparison. All fresh test results retained.

## Calibration

| Stream seed | Predictor seed | Fitted noise SDs | Fitted mixture weights | Temperature | Fixed hazard | Rare-context test rows in rare schedule |
|---|---:|---|---|---:|---:|---:|
| 1801 | 7 | 0.5012 / 1.4966 | 0.6592 / 0.3408 | 2 | 0.3 | 7 |
| 1907 | 19 | 0.4953 / 1.4821 | 0.6627 / 0.3373 | 2 | 0.3 | 24 |
| 2011 | 41 | 0.4949 / 1.5130 | 0.6480 / 0.3520 | 2 | 0.3 | 0 |
| 2131 | 83 | 0.5001 / 1.4920 | 0.6636 / 0.3364 | 2 | 0.3 | 14 |
| 2243 | 131 | 0.5005 / 1.5104 | 0.6759 / 0.3241 | 1.5 | 0.3 | 11 |

Rare schedule only 56 context-2 rows across all five seeds, one seed has none; missing recall strata null and excluded, not counted zero. Mean rare-context recall across all schedules is not a rare-specific measure because other schedules have ordinary class-2 prevalence.

## Equal-schedule aggregate

Five-seed means of equally weighted schedules; missing strata excluded. MSE and rare-input MSE distinct; high-noise accuracy conditional on true noisy block. Noise accuracy measures thresholded inferred high-noise posterior against block labels where available; not proof of correct context.

| Policy | MSE | Rare input MSE | Recognition | Macro class recall | Context NLL | High-noise accuracy | Noise-state accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| prior_immediate | 0.030993 | 0.105580 | 71.39% | 71.39% | 0.902478 | 46.71% | — |
| prior_adaptive | 0.024860 | 0.092011 | 79.74% | 78.18% | 0.696645 | 52.43% | — |
| immediate_gaussian | 0.029616 | 0.103088 | 75.16% | 74.94% | 0.942431 | 48.07% | — |
| immediate_mixture | 0.027741 | 0.098384 | 75.16% | 74.94% | 0.678256 | 48.07% | 81.63% |
| fixed_gaussian | 0.025771 | 0.094781 | 79.95% | 79.47% | 0.820739 | 50.52% | — |
| fixed_mixture | 0.024505 | 0.091968 | 79.39% | 78.75% | 0.567605 | 53.83% | 82.31% |
| fixed_joint | 0.024575 | 0.091945 | 79.42% | 79.07% | 0.575230 | 53.87% | 83.93% |
| adaptive_gaussian | 0.024139 | 0.090748 | 81.41% | 79.77% | 0.753181 | 53.28% | — |
| adaptive_mixture | 0.022102 | 0.086753 | 82.76% | 81.63% | 0.491336 | 60.01% | 82.28% |
| adaptive_joint | 0.022364 | 0.087056 | 82.46% | 81.28% | 0.502381 | 60.18% | 83.95% |

Adaptive independent mixture best descriptive aggregate MSE (0.022102), rare-input MSE (0.086753), context recognition (82.76%), macro recall (81.63%) and NLL (0.491336) among tested policies. MSE 11.09% below prior adaptive (0.024860), 8.44% below adaptive single Gaussian, 9.81% below fixed independent mixture. Joint persistent model mean MSE 0.022364 and recognition 82.46%, with better overall noise-state classification 83.95% vs 82.28% but not better context/target inference. No justification for mandatory persistent noise states. Stronger context NLL/target error does not establish a general real-world calibration claim. All ten policies were evaluated without selecting one on test for deployment.

## Per-schedule results

| Schedule | Policy | MSE | Recognition | Class-2 recall | High-noise acc | Low-noise acc | Restricted mean delay | Unrecovered segments | NLL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| long | prior_immediate | 0.028551 | 74.26% | 73.78% | 53.55% | 82.58% | 0.458038 | 0.00% | 0.765300 |
| long | prior_adaptive | 0.018506 | 87.59% | 86.60% | 65.33% | 96.53% | 1.181962 | 0.00% | 0.398475 |
| long | immediate_gaussian | 0.026696 | 78.06% | 78.01% | 54.85% | 87.39% | 0.370239 | 0.00% | 0.727028 |
| long | immediate_mixture | 0.025248 | 78.06% | 78.01% | 54.85% | 87.39% | 0.370239 | 0.00% | 0.585391 |
| long | fixed_gaussian | 0.020808 | 86.09% | 85.98% | 60.58% | 96.34% | 0.632871 | 0.00% | 0.505217 |
| long | fixed_mixture | 0.020002 | 85.43% | 84.61% | 67.02% | 92.85% | 0.504258 | 0.00% | 0.384703 |
| long | fixed_joint | 0.020111 | 85.29% | 84.37% | 67.43% | 92.49% | 0.487129 | 0.00% | 0.391612 |
| long | adaptive_gaussian | 0.017733 | 88.89% | 88.40% | 66.95% | 97.74% | 1.114641 | 0.00% | 0.379391 |
| long | adaptive_mixture | 0.014575 | 92.60% | 91.87% | 83.29% | 96.36% | 1.247177 | 0.00% | 0.202409 |
| long | adaptive_joint | 0.014715 | 92.30% | 91.59% | 83.81% | 95.74% | 1.284067 | 0.00% | 0.207901 |
| mixed | prior_immediate | 0.027531 | 73.91% | 73.99% | 52.57% | 82.71% | 0.416182 | 0.86% | 0.760954 |
| mixed | prior_adaptive | 0.021749 | 82.16% | 82.97% | 59.40% | 91.54% | 0.787675 | 2.16% | 0.545227 |
| mixed | immediate_gaussian | 0.025517 | 77.97% | 78.44% | 55.31% | 87.32% | 0.360138 | 0.72% | 0.706992 |
| mixed | immediate_mixture | 0.023877 | 77.97% | 78.44% | 55.31% | 87.32% | 0.360138 | 0.72% | 0.570876 |
| mixed | fixed_gaussian | 0.020952 | 84.40% | 85.88% | 60.30% | 94.32% | 0.543095 | 0.86% | 0.534422 |
| mixed | fixed_mixture | 0.019712 | 83.93% | 84.51% | 65.26% | 91.62% | 0.531552 | 1.15% | 0.414721 |
| mixed | fixed_joint | 0.019688 | 83.82% | 84.32% | 65.06% | 91.53% | 0.527267 | 1.29% | 0.421268 |
| mixed | adaptive_gaussian | 0.020197 | 84.30% | 85.51% | 62.30% | 93.35% | 0.735958 | 0.72% | 0.503304 |
| mixed | adaptive_mixture | 0.018461 | 85.92% | 86.18% | 70.36% | 92.32% | 0.799569 | 1.73% | 0.365718 |
| mixed | adaptive_joint | 0.018432 | 86.25% | 86.42% | 70.39% | 92.77% | 0.729022 | 1.73% | 0.367923 |
| iid | prior_immediate | 0.028235 | 73.58% | 74.07% | 54.38% | 81.42% | 0.301523 | 19.57% | 0.743779 |
| iid | prior_adaptive | 0.028556 | 72.84% | 72.87% | 54.61% | 80.28% | 0.332080 | 21.46% | 0.753832 |
| iid | immediate_gaussian | 0.026969 | 77.49% | 78.34% | 56.14% | 86.21% | 0.254405 | 16.53% | 0.717125 |
| iid | immediate_mixture | 0.025573 | 77.49% | 78.34% | 56.14% | 86.21% | 0.254405 | 16.53% | 0.592319 |
| iid | fixed_gaussian | 0.029182 | 73.37% | 74.03% | 54.71% | 81.00% | 0.356969 | 23.93% | 0.785022 |
| iid | fixed_mixture | 0.027841 | 73.92% | 75.65% | 53.42% | 82.30% | 0.345355 | 23.07% | 0.649693 |
| iid | fixed_joint | 0.027167 | 75.30% | 76.62% | 53.64% | 84.16% | 0.322343 | 21.56% | 0.638247 |
| iid | adaptive_gaussian | 0.027250 | 77.11% | 78.37% | 56.01% | 85.73% | 0.275998 | 18.06% | 0.725527 |
| iid | adaptive_mixture | 0.025919 | 77.08% | 78.35% | 55.43% | 85.93% | 0.274112 | 17.85% | 0.598937 |
| iid | adaptive_joint | 0.025577 | 77.17% | 78.36% | 55.74% | 85.93% | 0.272134 | 17.76% | 0.598085 |
| rare | prior_immediate | 0.034895 | 74.69% | 72.58% | 54.99% | 83.28% | 0.468816 | 0.60% | 0.729804 |
| rare | prior_adaptive | 0.025159 | 85.38% | 48.61% | 65.74% | 93.97% | 1.146965 | 1.52% | 0.437926 |
| rare | immediate_gaussian | 0.032764 | 78.58% | 72.35% | 58.05% | 87.44% | 0.358885 | 0.29% | 0.695654 |
| rare | immediate_mixture | 0.031225 | 78.58% | 72.35% | 58.05% | 87.44% | 0.358885 | 0.29% | 0.574883 |
| rare | fixed_gaussian | 0.025622 | 85.68% | 74.32% | 62.52% | 95.68% | 0.533177 | 0.29% | 0.490013 |
| rare | fixed_mixture | 0.024952 | 85.39% | 70.01% | 70.31% | 91.92% | 0.546174 | 0.60% | 0.390371 |
| rare | fixed_joint | 0.024976 | 85.29% | 76.41% | 70.32% | 91.75% | 0.504883 | 0.60% | 0.395525 |
| rare | adaptive_gaussian | 0.024117 | 86.45% | 49.09% | 67.17% | 94.82% | 1.096860 | 1.24% | 0.426501 |
| rare | adaptive_mixture | 0.022664 | 88.41% | 64.02% | 77.57% | 93.14% | 1.099095 | 1.19% | 0.308491 |
| rare | adaptive_joint | 0.022925 | 88.52% | 62.82% | 78.29% | 92.98% | 1.093724 | 1.21% | 0.316415 |
| shared_bias | prior_immediate | 0.036148 | 62.46% | 63.77% | 12.48% | 81.43% | 1.874185 | 0.00% | 1.512464 |
| shared_bias | prior_adaptive | 0.029840 | 73.13% | 74.45% | 12.05% | 96.31% | 3.095238 | 0.00% | 1.342373 |
| shared_bias | immediate_gaussian | 0.035986 | 65.73% | 66.96% | 10.27% | 86.79% | 1.266165 | 0.00% | 1.771319 |
| shared_bias | immediate_mixture | 0.032562 | 65.73% | 66.96% | 10.27% | 86.79% | 1.266165 | 0.00% | 1.008810 |
| shared_bias | fixed_gaussian | 0.032144 | 72.08% | 73.48% | 8.93% | 96.05% | 1.780952 | 0.00% | 1.744320 |
| shared_bias | fixed_mixture | 0.030776 | 68.98% | 70.60% | 7.89% | 92.18% | 1.935338 | 0.00% | 0.990673 |
| shared_bias | fixed_joint | 0.031076 | 68.40% | 69.89% | 7.52% | 91.51% | 1.874185 | 0.00% | 1.008024 |
| shared_bias | adaptive_gaussian | 0.030346 | 73.29% | 75.16% | 10.33% | 97.20% | 2.686717 | 0.00% | 1.644897 |
| shared_bias | adaptive_mixture | 0.028714 | 72.37% | 73.92% | 11.91% | 95.31% | 2.325313 | 0.00% | 0.943758 |
| shared_bias | adaptive_joint | 0.029496 | 71.08% | 72.71% | 10.91% | 93.91% | 2.422055 | 0.00% | 0.972094 |
| heavy_tail | prior_immediate | 0.030601 | 69.47% | 69.12% | 52.30% | 76.38% | 0.465023 | 0.72% | 0.902566 |
| heavy_tail | prior_adaptive | 0.025350 | 77.37% | 76.58% | 57.45% | 85.36% | 0.781832 | 1.40% | 0.702035 |
| heavy_tail | immediate_gaussian | 0.029762 | 73.15% | 73.53% | 53.78% | 80.95% | 0.417432 | 0.71% | 1.036470 |
| heavy_tail | immediate_mixture | 0.027959 | 73.15% | 73.53% | 53.78% | 80.95% | 0.417432 | 0.71% | 0.737256 |
| heavy_tail | fixed_gaussian | 0.025918 | 78.05% | 78.51% | 56.09% | 86.87% | 0.621480 | 1.14% | 0.865439 |
| heavy_tail | fixed_mixture | 0.023745 | 78.71% | 78.74% | 59.08% | 86.63% | 0.635055 | 1.01% | 0.575466 |
| heavy_tail | fixed_joint | 0.024430 | 78.42% | 78.76% | 59.23% | 86.17% | 0.645290 | 1.01% | 0.596701 |
| heavy_tail | adaptive_gaussian | 0.025192 | 78.45% | 79.06% | 56.93% | 87.09% | 0.712174 | 0.85% | 0.839464 |
| heavy_tail | adaptive_mixture | 0.022278 | 80.17% | 79.96% | 61.51% | 87.68% | 0.805773 | 1.16% | 0.528706 |
| heavy_tail | adaptive_joint | 0.023040 | 79.43% | 79.68% | 61.95% | 86.46% | 0.859611 | 1.15% | 0.551867 |

Long: independent mixture achieves 92.60% context recognition, 83.29% high-noise recognition, and MSE .014575 vs prior adaptive .018506. Joint improves high-noise recognition marginally (83.81%), but increases overall error. Mixed: joint narrowly best MSE .018432 versus independent .018461; small and mixed paired wins. IID: memoryless mixture .025573 vs adaptive mixture .025919 and joint .025577, essentially matched MSE between immediate and joint but lower MAP accuracy with history. Memoryless bypass remains important. Rare: adaptive mixture/joint improves average overall recognition relative to fixed controls but misses short rare segments; prior adaptive 48.61% class-2 recall, adaptive Gaussian 49.09%, adaptive mixture 64.02%, adaptive joint 62.82%, fixed joint 76.41%. Only four seeds with rare context in rare schedule, so no strong generalization claim. Rare context detection and rare-input pulse accuracy are not interchangeable.

Shared bias: high-noise context recognition remains only 11.91% adaptive mixture and 10.91% joint, despite high-noise state classification. Prior adaptive high-noise accuracy 12.05%; latent noise does not repair common-mode false evidence. Adaptive mixture lowers MSE relative to prior but loses some MAP accuracy. Heavy tails: independent mixture improves MSE over persistent joint (.022278 vs .023040); joint noise-state accuracy falls to 66.28% vs independent 73.02%, because isolated outliers contaminate the persistent estimate. Noise block labels are not full observation-quality ground truth in this control. Persistent filtering is not universally beneficial.

## Volatility versus noise

| Schedule | Policy | True switch rate | Inferred hazard | Quiet-block hazard | Noisy-block hazard | Quiet p(high noise) | Noisy p(high noise) | Noise-state acc |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| long | prior_adaptive | 0.013029 | 0.167859 | 0.109481 | 0.312822 | — | — | — |
| long | adaptive_gaussian | 0.013029 | 0.147888 | 0.087983 | 0.296014 | — | — | — |
| long | adaptive_mixture | 0.013029 | 0.092758 | 0.071239 | 0.145457 | 25.15% | 97.46% | 84.00% |
| long | adaptive_joint | 0.013029 | 0.098328 | 0.079996 | 0.143167 | 20.28% | 99.35% | 86.67% |
| mixed | prior_adaptive | 0.090423 | 0.254318 | 0.215182 | 0.349195 | — | — | — |
| mixed | adaptive_gaussian | 0.090423 | 0.220076 | 0.179926 | 0.317647 | — | — | — |
| mixed | adaptive_mixture | 0.090423 | 0.180757 | 0.168482 | 0.210489 | 25.33% | 97.00% | 83.84% |
| mixed | adaptive_joint | 0.090423 | 0.186688 | 0.177803 | 0.208095 | 19.55% | 99.26% | 87.40% |
| iid | prior_adaptive | 0.660326 | 0.553341 | 0.550008 | 0.561403 | — | — | — |
| iid | adaptive_gaussian | 0.660326 | 0.566605 | 0.563479 | 0.574128 | — | — | — |
| iid | adaptive_mixture | 0.660326 | 0.575689 | 0.582481 | 0.558874 | 25.81% | 97.10% | 83.87% |
| iid | adaptive_joint | 0.660326 | 0.581249 | 0.590007 | 0.559646 | 20.90% | 99.39% | 86.43% |
| rare | prior_adaptive | 0.041564 | 0.184159 | 0.133830 | 0.299706 | — | — | — |
| rare | adaptive_gaussian | 0.041564 | 0.167790 | 0.121535 | 0.274348 | — | — | — |
| rare | adaptive_mixture | 0.041564 | 0.127292 | 0.111369 | 0.163398 | 24.95% | 97.01% | 84.28% |
| rare | adaptive_joint | 0.041564 | 0.133773 | 0.122412 | 0.159594 | 18.37% | 99.42% | 88.76% |
| shared_bias | prior_adaptive | 0.013160 | 0.203442 | 0.134768 | 0.384873 | — | — | — |
| shared_bias | adaptive_gaussian | 0.013160 | 0.186863 | 0.117626 | 0.369154 | — | — | — |
| shared_bias | adaptive_mixture | 0.013160 | 0.155839 | 0.120428 | 0.249397 | 24.29% | 98.13% | 84.66% |
| shared_bias | adaptive_joint | 0.013160 | 0.161979 | 0.130106 | 0.246124 | 18.49% | 99.65% | 88.15% |
| heavy_tail | prior_adaptive | 0.093160 | 0.293167 | 0.255318 | 0.387601 | — | — | — |
| heavy_tail | adaptive_gaussian | 0.093160 | 0.280331 | 0.236928 | 0.388723 | — | — | — |
| heavy_tail | adaptive_mixture | 0.093160 | 0.233816 | 0.209289 | 0.294935 | 39.77% | 97.93% | 73.02% |
| heavy_tail | adaptive_joint | 0.093160 | 0.230505 | 0.208525 | 0.285346 | 47.79% | 99.44% | 66.28% |

Long dwell example: prior adaptive inferred h .10948 quiet and .31282 noisy; adaptive Gaussian .08798/.29601; adaptive independent mixture .07124/.14546; adaptive joint .08000/.14317. Separate emission reliability reduces sensitivity of inferred hazard to noise, but not completely and does not recover exact underlying change rate. Estimated hazard is posterior expectation over support, not measured physical switch probability. Joint noise inferred high posterior .99354 in noisy blocks vs .20278 quiet, but same model overcalls high noise on quiet heavy-tail blocks (.47789). Common-mode bias remains unresolved. A third independently sourced observation, robust contamination likelihood and explicit unknown context/abstention are future controls, not tested fixes.

### Factorial interactions

MSE interaction = joint − adaptive-only − reliability-only + baseline; negative favorable. Same fixed hazard for all fixed policies. Single Gaussian baseline compares added mixture+persistence together; independent mixture baseline isolates persistence. Both wins means combined strictly beats both one-factor alternatives in the paired seed.

| Schedule | Baseline | MSE interaction | Both wins | Recognition interaction | Both wins |
|---|---|---:|---:|---:|---:|
| long | fixed_gaussian | -0.002321 | 5/5 | 4.22 pp | 5/5 |
| long | fixed_mixture | 0.000032 | 1/5 | -0.16 pp | 1/5 |
| mixed | fixed_gaussian | -0.000500 | 5/5 | 2.54 pp | 5/5 |
| mixed | fixed_mixture | -0.000005 | 3/5 | 0.44 pp | 4/5 |
| iid | fixed_gaussian | 0.000342 | 5/5 | -1.86 pp | 2/5 |
| iid | fixed_mixture | 0.000331 | 4/5 | -1.29 pp | 3/5 |
| rare | fixed_gaussian | -0.000547 | 4/5 | 2.46 pp | 5/5 |
| rare | fixed_mixture | 0.000236 | 3/5 | 0.21 pp | 3/5 |
| shared_bias | fixed_gaussian | 0.000218 | 4/5 | 1.47 pp | 0/5 |
| shared_bias | fixed_mixture | 0.000483 | 0/5 | -0.70 pp | 0/5 |
| heavy_tail | fixed_gaussian | -0.000664 | 5/5 | 0.60 pp | 5/5 |
| heavy_tail | fixed_mixture | 0.000077 | 0/5 | -0.46 pp | 1/5 |

### Paired joint comparisons

| Schedule | Control | MSE difference | Joint lower-MSE wins | Recognition difference |
|---|---|---:|---:|---:|
| long | prior_adaptive | -0.003792 | 5/5 | 4.71 pp |
| long | prior_immediate | -0.013836 | 5/5 | 18.05 pp |
| long | immediate_mixture | -0.010533 | 5/5 | 14.24 pp |
| long | adaptive_mixture | 0.000140 | 1/5 | -0.30 pp |
| long | adaptive_gaussian | -0.003018 | 5/5 | 3.41 pp |
| long | fixed_joint | -0.005396 | 5/5 | 7.02 pp |
| mixed | prior_adaptive | -0.003317 | 5/5 | 4.09 pp |
| mixed | prior_immediate | -0.009099 | 5/5 | 12.34 pp |
| mixed | immediate_mixture | -0.005445 | 5/5 | 8.28 pp |
| mixed | adaptive_mixture | -0.000029 | 3/5 | 0.33 pp |
| mixed | adaptive_gaussian | -0.001764 | 5/5 | 1.95 pp |
| mixed | fixed_joint | -0.001256 | 5/5 | 2.43 pp |
| iid | prior_adaptive | -0.002979 | 5/5 | 4.34 pp |
| iid | prior_immediate | -0.002658 | 5/5 | 3.59 pp |
| iid | immediate_mixture | 0.000004 | 3/5 | -0.31 pp |
| iid | adaptive_mixture | -0.000342 | 4/5 | 0.09 pp |
| iid | adaptive_gaussian | -0.001673 | 5/5 | 0.07 pp |
| iid | fixed_joint | -0.001590 | 5/5 | 1.87 pp |
| rare | prior_adaptive | -0.002234 | 5/5 | 3.14 pp |
| rare | prior_immediate | -0.011970 | 5/5 | 13.83 pp |
| rare | immediate_mixture | -0.008300 | 5/5 | 9.93 pp |
| rare | adaptive_mixture | 0.000260 | 3/5 | 0.10 pp |
| rare | adaptive_gaussian | -0.001193 | 4/5 | 2.07 pp |
| rare | fixed_joint | -0.002052 | 5/5 | 3.23 pp |
| shared_bias | prior_adaptive | -0.000344 | 4/5 | -2.04 pp |
| shared_bias | prior_immediate | -0.006652 | 5/5 | 8.62 pp |
| shared_bias | immediate_mixture | -0.003066 | 5/5 | 5.35 pp |
| shared_bias | adaptive_mixture | 0.000782 | 0/5 | -1.29 pp |
| shared_bias | adaptive_gaussian | -0.000850 | 4/5 | -2.21 pp |
| shared_bias | fixed_joint | -0.001580 | 5/5 | 2.68 pp |
| heavy_tail | prior_adaptive | -0.002310 | 5/5 | 2.06 pp |
| heavy_tail | prior_immediate | -0.007561 | 5/5 | 9.96 pp |
| heavy_tail | immediate_mixture | -0.004919 | 5/5 | 6.28 pp |
| heavy_tail | adaptive_mixture | 0.000762 | 0/5 | -0.74 pp |
| heavy_tail | adaptive_gaussian | -0.002152 | 5/5 | 0.98 pp |
| heavy_tail | fixed_joint | -0.001390 | 5/5 | 1.00 pp |

Joint beats prior adaptive in 29/30 seed/schedule MSE comparisons, but comparison changes emission model and hazard support. Joint vs independent adaptive mixture wins only 11/30 (1 long,3 mixed,4 IID,3 rare,0 bias,0 heavy tails). Both persistent and observation-specific policies useful when calibrated; retain simpler and robust alternatives. No statistical significance claim.

## Diagnostic baselines

| Schedule | Control | MSE | Rare input MSE |
|---|---|---:|---:|
| long | oracle | 0.009213 | 0.057061 |
| long | global | 0.041739 | 0.127366 |
| mixed | oracle | 0.008706 | 0.057627 |
| mixed | global | 0.042388 | 0.139795 |
| iid | oracle | 0.009165 | 0.059005 |
| iid | global | 0.042763 | 0.133178 |
| rare | oracle | 0.010643 | 0.071620 |
| rare | global | 0.058122 | 0.160872 |
| shared_bias | oracle | 0.008654 | 0.057500 |
| shared_bias | global | 0.040994 | 0.130921 |
| heavy_tail | oracle | 0.009099 | 0.056759 |
| heavy_tail | global | 0.041542 | 0.130903 |

## Verification and resources

5 newly fitted emission calibrations (40 EM iterations each), 5 reused predictors and 5 reused nonlinear recognition heads, 300 policy-stream evaluations and 60 baseline evaluations, 46,080 unique test observations, 460,800 policy predictions. 300 causal prefix checks: all 73-row independently processed prefixes agree exactly with full stream output. Parent replay maximum discrepancy 1.387779e-17, EM monotonicity and finite/normalized outputs verified. No test adaptation with labels/targets. Fresh stream observations, not new predictor weights or independent real-world data.

Raw parameter counts: frozen base57 plus context gains24 and global8 where used; nonlinear cue head59 plus one temperature (two cue calls). Gaussian emission model nine means and one variance; mixture nine means, two variances and two stored weights (one redundant under normalization). Harness stores both variance alternatives. Fixed context state3, adaptive context×hazard state12, fixed context×noise state6, adaptive joint state24; prior adaptive state9. Joint naive hazard/noise mixing computes 4²×2²×3=192 scalar weighted contributions per row plus context transitions, observation likelihood, normalizations and output mix. Adaptive independent mixture uses 48 such contributions; fixed joint 12. Likelihood evaluation shares residual computation, then component likelihood calculations. These are partial arithmetic counts, not FLOPs or measured runtime. Raw arrays/state values exclude JS overhead, EM workspace, cached cue evidence and inherited model storage. No target hardware RSS, latency, standalone Node or equal total compute proof.

`node scripts/raan/experiment-0009c.mjs > raan-0009c-rerun.json`

- [Prespecified protocol](experiment-0009c-protocol.md)
- [Executable source](../../scripts/raan/experiment-0009c.mjs)
- [Summary, factorial/paired comparisons, raw manifest](experiment-0009c-results.json)
- [experiment-0009c-run-1801.json](experiment-0009c-run-1801.json)
- [experiment-0009c-run-1907.json](experiment-0009c-run-1907.json)
- [experiment-0009c-run-2011.json](experiment-0009c-run-2011.json)
- [experiment-0009c-run-2131.json](experiment-0009c-run-2131.json)
- [experiment-0009c-run-2243.json](experiment-0009c-run-2243.json)

Limitations: synthetic known cues with two channels, supervised class means, fitted variance mixtures and chosen hazard support/renewal priors; unseen dwell distributions are still generated, not natural-language context. Rare-context sample very small and absent in one seed; separate rare-positive support experiment required. Prior recognizer adapted to same two channels. Models use shared symmetric context transition; correlated bias violates emission assumptions. Five inherited model seeds, new streams only. No performance or deployment claim. Raw metrics, parameters, seeds and parent files suffice to reproduce; per-row traces not archived.

## Next 0009D — Conditional architecture and measured resources

Prespecify candidate implementations (simple relation affine, bilinear geometric, categorical pair and conditional scorer, optional bounded verification and context mixture), explicit task-dependent dispatch with held-out validation, standard dense/retrieval baselines, measured standalone CPU runtime and peak RSS and serialized package size, cold startup, cache overhead, and accuracy/latency tradeoffs. Separate synthetic evaluation from physical-runner proof. Continue targeted rare association and common-mode bias follow-ups; no mandatory persistence, pruning, gradient starvation or all-mechanism stacking.
