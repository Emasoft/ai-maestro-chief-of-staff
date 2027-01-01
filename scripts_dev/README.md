# Development helpers

These two files are tracked on purpose; everything else in `*_dev` folders is scratch.

- `publish-gate.markdownlint.json`: the markdown rules the strict publish gate blocks on. The
  root `.markdownlint.json` turns all rules off, and `markdownlint-cli2` merges it in, so use
  `npx markdownlint-cli --config scripts_dev/publish-gate.markdownlint.json --fix <files>`.
- `ruleset_drift_probe.py`: read-only check of the live GitHub rulesets against the ratified
  baseline. Arguments: the janitor plugin folder, then this repository.
  `uv run --no-project --with pyyaml python scripts_dev/ruleset_drift_probe.py <janitor> <repo>`
