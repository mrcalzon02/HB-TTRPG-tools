# Q-Plane — copper electrical reference: numerical control

Research continuation, 2026-12-06. [Target-relative influence](target-centered-relative-influence.md) · [Cross-system influence](cross-system-influence-and-electrical-response.md).

Status: arithmetic exercise with published ordinary electrical reference values, a hypothetical electrical reading, and an independent abstract probability partition. Not a radiation–copper interaction calculation, radiological experiment, predicted particle response or physical validation.

## Published reference and units

Standard annealed copper at 20 C: resistance 1/58 ohm for a uniform conductor of length 1 m and cross-section 1 square mm; resistivity approximately 1.72414e-8 ohm m, temperature coefficient 0.00393 per C. Source: [US Bureau of Standards Circular 31, second edition, printed p. 14](https://www.govinfo.gov/content/pkg/GOVPUB-C13-065d941b3da85fca6b466966977f1cb1/pdf/GOVPUB-C13-065d941b3da85fca6b466966977f1cb1.pdf#page=18). Actual copper samples vary. Resistance is a collective conductor property, not an individual atomic property.

The exact electronvolt-to-joule conversion is 1.602176634e-19 J per eV ([NIST CODATA](https://physics.nist.gov/cgi-bin/cuu/Value?Revj)). This conversion does not determine a target response, energy deposited, or power.

## Ordinary electrical control

For an ideal unirradiated reference conductor of the dimensions above, R0=0.017241379310344827 ohm. With the approximate linear temperature law near 20 C, delta R_T=R0*0.00393*delta T. This is a standard electrical relationship independent of Q geometry.

| Temperature difference (C) | Resistance difference (microohm) |
|---:|---:|
| 0.1 | 6.77586 |
| 0.5 | 33.87931 |
| 1 | 67.75862 |
| 2 | 135.51724 |

Hypothetical measurement, not observed laboratory data: delta R=100 microohm, delta T=1 C. Predicted ordinary thermal contribution 67.75862 microohm. Residual 32.24138 microohm. Assuming exact baseline and temperature coefficient, and declared deterministic errors of +/-5 microohm and +/-0.1 C, the conservative residual interval is [20.46552, 44.01724] microohm. Unknown baseline, coefficient, strain, contacts and other conditions may contribute further uncertainty. An unexplained residual does not establish a radiological cause.

## Independent abstract prime-range bookkeeping example

For 20 equally weighted abstract observations with arbitrary dimensionless scalar range labels, the following counts demonstrate the difference between disjoint interval mass and cumulative remaining tail. The values are fabricated teaching fixtures, unrelated to the copper control, and do not describe distances, incident particle energies, or physical response.

| Range | Count | Probability mass | Tail beyond upper boundary |
|---|---:|---:|---:|
| 0–2 | 5 | 25% | 75% |
| 2–3 | 4 | 20% | 55% |
| 3–5 | 6 | 30% | 25% |
| 5–7 | 3 | 15% | 10% |
| 7–11 | 1 | 5% | 5% |
| >11 | 1 | 5% | 0% (full support) |

The tail must decrease (or stay constant) because the events are nested. Individual cell masses need not decrease. No physical falloff law or prime-specific advantage is inferred. Preserve independently established response data and their provenance instead of inventing a coupling between the two examples.

Arithmetic executed in session. No experiment, interaction model, new calibrated physical relationship or live page deployment performed. The reference geometry, hypothetical readings and error bounds are provisional illustrative choices.
