# Endo-STA · Portfolio edition

**Causal instrument-aware restoration, presented as an inspectable engineering case study.**

This is a maintained copy of the shared [Endo-STA portfolio project](https://github.com/Reality361/Endo-STA).
The repository layout, research scope and third-party attribution are preserved;
hosting another copy does not represent a separate research result.

![Public orchestration schematic](docs/assets/pipeline.svg)

This repository adapts the Endo-STA research project into a small public code
release and a responsive GitHub Pages portfolio. It is separate from Endo-BOSR:
the boundary mechanism here is AAME's discrete 3/5/7 rule, not BRSA optimization.
No journal acceptance or clinical deployment status is claimed.

## What ships

- AAME boundary-risk computation and adaptive mask expansion.
- Strictly ordered, bounded causal FIFO and mask-constrained composition.
- A runnable **history-copy demonstration backend** and optional OpenCV Telea.
- An explicit adapter to a separately obtained DAEVI checkout and trusted weights.
- Paired masked PSNR and reference-based temporal consistency error utilities.
- Unit tests, release checks, and a build-free project page in `docs/`.
- Real endoscopic observations and archived project results, with six matched
  input/output/reference cases and switchable baseline comparisons.
- Original SVG mechanism graphics and a separate procedural CLI teaching demo.

## Quick start

Python 3.10+ is required. The demonstration requires only NumPy and Pillow.

```sh
python -m pip install -e .
python -m endosta demo --output outputs/demo
python -m unittest discover -s tests -v
python tools/check_release.py
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000`. The synthetic output folder must be new or empty;
existing files are never silently overwritten. The page's comparison assets are
copied from historical project outputs; they are separate from this procedural
CLI demo. No server-side model is involved.

## Use your own authorized sequence

Place consecutive RGB images in a frames folder and binary PNG masks with
matching stems in a masks folder. White means restore. Frames are naturally
sorted; **filenames do not establish that a folder is genuinely temporal**.
Independent still images must be processed with `--window 1`, or as separate
sequences with a reset, not mixed into an invented temporal history.

```sh
python -m endosta infer --frames data/sequence/frames --masks data/sequence/masks --output outputs/sequence --backend history --window 5
```

For the optional frame-wise baseline:

```sh
python -m pip install -e ".[opencv]"
python -m endosta infer --frames data/sequence/frames --masks data/sequence/masks --output outputs/telea --backend telea --window 1
```

For the external neural backend, see [Backend integration](guides/BACKENDS.md).

## Release boundaries

This is **not the original jointly trained ResNet-FPN / restoration checkpoint**,
and does not claim to reproduce the paper's network size, throughput or accuracy.
Instrument segmentation weights, model training code, full datasets and private
checkpoints are not redistributed. The mask input is explicit.

`history` reuses unregistered visible pixels from observed frames. It is a
teaching baseline for a static-camera synthetic example, not spatial-temporal
attention. `telea` is a frame-wise baseline. Only `daevi` calls an external neural
model; there is no silent fallback when it fails. DAEVI is independent upstream
work, not a new model authored by this repository's maintainers.

The reference AAME implementation follows the manuscript's equations and stated
parameters. Boundary discretization and first-frame conventions are documented
in `src/endosta/aame.py`; trained end-to-end equivalence has not been established.
Masked PSNR and TCE here are computed from provided paired data, not copied from
the manuscript. Synthetic tests validate engineering contracts, not clinical
effectiveness. This is not a medical device.

## Project and collaboration

- [Architecture and provenance](guides/PROVENANCE.md)
- [Backend integration](guides/BACKENDS.md)
- [GitHub upload and Pages setup (中文)](guides/UPLOAD_ZH.md)
- [Contributing](CONTRIBUTING.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md)
- [Validation results and untested scope](VALIDATION.md)
- [Real-result image provenance and publication permissions](guides/VISUAL_ASSETS.md)

The site is standalone HTML/CSS/JS: no CDN fonts, analytics, user uploads or paid
services. Publish `main` → `/docs` in GitHub Pages. Deployment does not require
putting full research datasets in the repository. This edition includes selected
research images excluded from MIT: confirm their publication permissions and
review `PUBLIC_RELEASE_CHECKLIST.md` before making the repository public.
