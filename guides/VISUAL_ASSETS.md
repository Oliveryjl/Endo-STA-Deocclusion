# Research visuals and their provenance

The page now uses actual endoscopic image files and saved outputs from the
project archive. No generative-image tool, painting, sharpening, inpainting or
pixel retouching was used to prepare these website images. Browser scaling
changes their display size, not the original files. SHA-256 hashes are recorded
in `docs/assets/results/manifest.json`.

## Native instrument occlusion

The observations are archive frames 18 through 22. The output is the saved
`Restored_Zone5_img_22_raw.png`, paired only with observation 22. The legacy
inference entry point loads the five observations and decodes the last frame
through a DAEVI-based backend. There is no clean paired reference for this
native-occlusion example. Reconstructed content is not verified hidden anatomy.

## Controlled paired cases

| Website case | Archive sample |
|---|---|
| A | syn_0003 |
| B | syn_0008 |
| C | syn_0010 |
| D | syn_0017 |
| E | syn_0025 |
| F | syn_0047 |

Each case includes an input, binary mask, unoccluded reference and four saved
outputs. The archive generator applies black instrument-shaped masks to real
endoscopic backgrounds. These are **real source images with synthetic
occlusions**, not naturally instrument-occluded ground-truth pairs and not a
native temporal benchmark. The six cases are selected qualitative examples,
not an aggregate evaluation of all archive samples.

The project's `output_bitspine` outputs are displayed as **Endo-STA · archived
output**, following the project's naming history and the maintainer's
confirmation. The inspected execution path calls DAEVI; this label does not
claim that upstream DAEVI was authored by the portfolio maintainers. Telea,
NS and LaMa are separately labeled archive baselines. The NS label is retained
from the saved `output_ns` folder; its generating script was not located, so no
new implementation-equivalence claim is made for that baseline.

All output images are historical saved results, not newly inferred by the
public Python release. The public composition contract and AAME reference
implementation do not prove that an older run used the identical mechanism.
No new throughput, accuracy or paper-replication claim is made here.

## Publication and reuse

Research images, masks and model outputs in `docs/assets/results/` are
**excluded from the MIT license**. The repository does not grant independent
redistribution rights to the source imagery. Before public GitHub/Pages
publication, maintainers must confirm applicable dataset/image publication
permissions. Keep full datasets, identifiable overlays, private clinical
videos and patient metadata out of the repository. The current package is
prepared locally and has not been published to an external host.

Validate the copied files with:

```sh
python tools/check_visual_assets.py
```
