# Third-party notices

- **DAEVI**: Zhang, Chen, Xie and Shum, *Depth-Aware Endoscopic Video Inpainting*,
  MICCAI 2024. Upstream: https://github.com/FrancisXZhang/DAEVI .
  Paper: https://arxiv.org/abs/2407.02675 . No upstream model files, source tree or
  pretrained weights are bundled. Review upstream licensing/access terms before
  obtaining, modifying or redistributing them. The absence of an observed license
  in the inspected local copy is not permission to redistribute it.
- **NumPy** and **Pillow** are installed as dependencies, not vendored. Their
  respective licenses apply to their own distributions.
- **OpenCV** is an optional dependency for the Telea baseline, not a neural
  Endo-STA implementation. Its licensing applies to its own distribution.

- **Archived research visuals**: selected observations, masks, saved model
  outputs and baseline outputs are included under `docs/assets/results/` for
  the project presentation. They are excluded from the MIT license. This
  repository grants no independent dataset/image redistribution rights;
  maintainers must confirm the source permissions before making the package
  public. See `guides/VISUAL_ASSETS.md` and the SHA-256 manifest.
- **LaMa**: the archive contains baseline output images from a local SimpleLama
  execution path. No LaMa implementation or weights are bundled.

The portfolio's code, SVG diagrams and procedural texture assets are newly
authored. The research manuscript is not bundled. AI assistance was used to prepare this portfolio
adaptation and reference utilities; maintainers should review changes before
publication. Neither an upload nor a commit by itself establishes research
authorship or original model ownership.
