# Contributing

Use your own GitHub account, verified commit email and a short-lived branch.
Make substantive changes you can explain, test and maintain. Keep PRs focused on
one component; have the other maintainer review them before merging.

Recommended split: a presentation maintainer leads layout, interactions,
responsive behavior and visual QA; a research/engineering maintainer leads the
method description, Python interfaces and validation. This is a forward-looking
workflow, not a claim about historical contributions. Record actual work in PRs.

```sh
git pull --ff-only
git switch -c feature/describe-your-change
# Make and test your changes before staging.
git add docs/index.html docs/styles.css
git diff --cached
git commit -m "Improve the project presentation"
git push -u origin feature/describe-your-change
```

Open a PR, describe the real changes and verification performed, and request the
other maintainer's review. Do not invent earlier dates, use another person's
identity, split unchanged generated files into fake contribution commits, or
claim a percentage based only on commit or line counts. AI-assisted work should
be reviewed and described honestly. Use `Co-authored-by` only for actual joint
contributions and with that person's agreement.

Before a PR:

```sh
python -m unittest discover -s tests -v
python tools/check_release.py
```

Check the website at desktop and narrow mobile widths, test both sliders and the
copy button, and verify keyboard navigation. Do not add clinical files or weights.
