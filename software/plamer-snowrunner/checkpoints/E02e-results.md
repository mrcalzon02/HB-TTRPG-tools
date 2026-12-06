# E02e verified — stock root layout and authored calibration textures

Physical [run 47616459825](https://github.com/mrcalzon02/Dens-Mortis/actions/runs/47616459825) / job 145977593905 completed successfully. Receipt SHA-256: 3af02372d29ff7b2721554b7d1ba7b0c2dbf68eb379d416197b5f85ab3478af7.

- 429 stock source descriptors matched their height files. Of 745 stock material-layout files, 429 were matched to these reference parents; all 429 are root-level `mtrl_layout.tga`, not `data/<tile>/mtrl_layout.tga`.
- The 159 matched 2x2-block reference roots all have a 2x2, 32-bit material layout mask. Other reference dimensions also establish useful comparative structure. This is reference-source evidence, not proof that a full playable level accepts the same root layout.
- Among all 159 observed 2x2 height sources: 85 legacy R16F DDS 97x97; 72 RGBA16 PNG 97x97; 2 legacy R16F DDS 49x49. The prior generated 24x24 R32F DDS differs from these reference examples. DDS content under the .png extension is legitimate; the file extension is not the defect. R16F ranges sampled locally are finite and normalized; actual world-space scale remains unverified.
- Both independently authored 97x97 calibration textures were written and hash-verified in the private report folder: grayscale 16-bit PNG and legacy R16F DDS. PNG round-trip verified all 9,409 samples. They are not interchangeable in world height without native testing, and R16F introduces a different quantization than uint16 PNG.
- E02d did not stage a corrected tile tree because same-path per-tile consensus was absent. E02c native opening was blocked; no warning suppression, stock asset export, original map modification, or gameplay acceptance.

Next: E02f isolated root-layout source experiment, with native opening, actual Terrain tree, save/reopen and rebuild evidence. Preserve the original recovered R16_UNORM elevation samples and original scene packages; do not use the experiment to replace either map.
