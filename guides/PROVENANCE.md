# Architecture and provenance

The local research source is an Endo-STA manuscript snapshot dated 13 July 2026.
Its method describes instrument perception, Adaptive Artifact-Aware Mask
Expansion (AAME), and causal spatial-temporal retrieval. The public case study
preserves this high-level identity without posting the submission PDF, author
contact details, full clinical datasets or journal-review correspondence.

The inspected legacy execution path calls a DAEVI wrapper, resizes inputs to
288 x 288, runs its two inference stages in FP32 and decodes the last frame.
Some legacy entry points use manual masks or fixed dilation. That directory alone
is not evidence of the complete jointly trained network described in the paper.

## Public components

| Component | What this release provides | What it does not assert |
|---|---|---|
| Perception | External binary-mask input contract | Released segmentation weights or a shared trained encoder |
| AAME | New reference implementation of stated risk fusion and kernel thresholds | Recovered original training/validation run |
| Temporal context | New bounded FIFO, order checks, sequence reset | Generic motion compensation or clinical temporal validation |
| Neural restoration | Newly refactored adapter to an external DAEVI API | Ownership of upstream DAEVI or paper-specific weights |
| Demo restoration | New latest-valid-history-copy baseline | A neural attention implementation |
| Composition | New explicit preservation outside expanded mask | Proof that the old whole-frame wrapper used identical composition |
| Metrics | Paired masked PSNR and temporal error utilities | A full replication of the manuscript's statistical analysis |
| Website visuals | Selected real observations, saved project outputs and matched controlled-occlusion cases | Verified hidden anatomy for the native-occlusion example or new benchmark results |
| Mechanism visuals | New SVG schematics and a separate procedural CLI demo | A generated texture standing in for an actual research result |

No old Git history is imported. No historical contributions or percentage claims
are invented. Publication status is intentionally not advertised. This case
study can be expanded with authorized material after all relevant owners approve.
See `VISUAL_ASSETS.md` for the selected archive image provenance, licensing
boundary and distinction between native occlusion and imposed test masks.

## AAME conventions

RGB luminance uses 0.299/0.587/0.114 coefficients; Sobel magnitude and current vs.
previous intensity difference are min-max normalized over the defined band.
The band is dilation(7) minus erosion(7), i.e. three pixels on each side.
Constant evidence becomes zero. At sequence start, the temporal cue is zero.
Risk = 0.6 spatial + 0.4 temporal; thresholds 0.18 and 0.35 choose 3/5/7 kernels.
There is no learned confidence optimizer or BRSA in this release.
