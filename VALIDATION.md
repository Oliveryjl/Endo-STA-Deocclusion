# Public release validation

Checked on 8 December 2026 with Python 3.12.14 and Node.js 24.22.1.

Copy preparation: exported from shared repository main at `0433a0a` and
revalidated locally. The README adds the shared-source link; no algorithm or
research result image is changed for the second-owner repository.

| Check | Result |
|---|---|
| Python unit tests | 30 passed |
| AAME thresholds, degenerate evidence and input validation | Passed |
| FIFO ordering, reset, history bounds and state isolation | Passed |
| Pixel equality outside expanded mask | Passed |
| Synthetic generation and explicit history-backend CLI | 14 frames generated and processed |
| Python wheel build and installation into a local target | Passed; CLI smoke test used the installed wheel |
| JavaScript syntax and DOM-contract tests | Passed, including all 24 case/method combinations |
| Research archive file identity | 48 SHA-256 hashes passed; selected originals copied byte-for-byte |
| Controlled input/reference correspondence | All 6 selected pairs passed outside-mask identity and black-hole checks |
| Local site assets, forbidden artifact types, private-path and token scan | Passed |
| Edge desktop visual and interaction check | Real-result page inspected at medium and wide window sizes; case and baseline switching checked |
| Edge responsive preview | Inspected at 400 x 680 CSS pixels; home, six case cards, method controls and single-column result panels |

Run the repeatable checks from the repository root:

```sh
python -m unittest discover -s tests -v
python tools/check_release.py
python tools/check_visual_assets.py
node --check docs/app.js
node tools/test_site.cjs
```

The Node checks need no npm packages. The browser inspection is manual, not a
cross-browser accessibility certification. The test environment already had
NumPy and Pillow; a new isolated dependency installation was not tested.
The revised page was inspected via a local file URL; the environment blocked
the loopback HTTP readiness request. No remote Pages deployment was tested.

The wheel/install and 14-frame procedural smoke checks above were performed
on the unchanged Python utilities in the first portfolio edition. This revision
reran all 30 Python tests and added the image and gallery checks; it did not
rerun a neural model to manufacture the archive visuals.

No DAEVI checkpoint inference, training, GPU throughput, Telea runtime or
clinical/benchmark evaluation was executed for this public release. No synthetic
score is presented as paper performance. The GitHub workflow is prepared but
has not yet run on a remote repository, and Pages has not been published.
