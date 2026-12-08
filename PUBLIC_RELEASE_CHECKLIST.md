# Before making this repository public

- [ ] All relevant contributors/owners approve publishing these new utilities
      and presentation assets under the stated license.
- [ ] Remove or rewrite any claim that suggests journal acceptance, clinical
      deployment or a reproduced full model if no such evidence is public.
- [ ] Keep author emails, internal paths, submission IDs, correspondence,
      manuscripts, clinical videos, DICOM/NIfTI files and checkpoints out.
- [ ] Confirm the procedural demo is still labeled as a non-neural baseline.
- [ ] Keep DAEVI attribution and independent upstream licensing visible.
- [ ] Review every staged file; run tests and `python tools/check_release.py`.
- [ ] Review screenshots at desktop/mobile widths and test keyboard controls.
- [ ] This edition includes real research imagery: confirm source dataset
      access/publication rights and de-identification before making it public.
      The images are excluded from MIT. Do not use reconstructed anatomy as real evidence.
- [ ] Run `python tools/check_visual_assets.py`; keep all six input/output/
      reference cases matched and the native example separate from controlled masks.
- [ ] Use a new repository or an explicitly reviewed branch. Never overwrite an
      existing Endo-STA/Endo-BOSR repository merely because its name is similar.
- [ ] List collaborators and their actual roles only after the work is performed.
