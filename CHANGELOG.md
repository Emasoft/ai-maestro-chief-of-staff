# Changelog

All notable changes to this project will be documented in this file.

## [2.36.0] - 2026-09-29

### Fixed

- Surface silent script failures to the operator (TRDD-MFLFDHF5): 9 sites across 4 scripts (`amcos_bump_version.py`, `amcos_download.py`, `amcos_notify_agent.py`, `amcos_team_registry.py`) logged a failure and exited non-zero with zero stdout AND zero stderr, making a real fault indistinguishable from a working no-op. Failure paths now print the error like their sibling success paths. Pinned by `tests/test_silent_failure_surfacing.py` (4 real-subprocess tests).
- `hooks/README.md`: corrected every timeout in the registered-hooks table and pinned the stdout rule (since Claude Code 2.1.248 a non-JSON stdout `{...}` is reported as a HOOK ERROR instead of being silently treated as plain text) (TRDD-Y1NH9153).
- `docs/ROLE_BOUNDARIES.md`: R6 prose aligned with the corrected fleet model against Claude Code 2.1.243-2.1.248 (TRDD-Y1NH9153).
- Re-pointed 3 dead citations to `design/specs/governance-spec.md` (the file never existed in this repo) to the normative upstream spec on `Emasoft/ai-maestro@governance-rules`.
- `commands/amcos-configure-plugins.md`: restart note narrowed — plugin changes made through a terminal CLI command still need a session restart, but interactive `/plugin` dialog changes apply when the menu closes (Claude Code 2.1.268+), no restart needed.

### Changed

- Governance adoption of the trddgrep read layer: `amcos-prrd-trdd-kanban` skill gains trddgrep as the board/read layer (Prerequisites + read-verb `allowed-tools` allowlist, memgrep read verbs, scoped `Skill(ai-maestro-plugin:ama-trdd-update)` grant); the main persona gains the whole-card-read rule (`trddgrep find`, read the WHOLE card, STATE block wins); 5 sub-agent prompts gain governance blocks.
- README.md and CLAUDE.md document this repo's own TRDD board (`design/` corpus via `trddgrep`, rules via `prrdgrep`).
- Claude Code 2.1.249-2.1.284 adoption: `omitClaudeMd: true` on 6 executor sub-agents (2.1.271); `PreModelSwitch`/`PostModelSwitch` added to the pre-push validator event list (2.1.251); restart-requirement prose narrowed for the `/plugin` menu-close behavior (2.1.268).
- Skill-validation reference: UTF-8 BOM check documented as the FIRST check (until 2.1.239 a BOM made a skill/agent/command silently ignored; until 2.1.246 a BOM in plugin.json failed installation outright) (TRDD-Y1NH9153).
- Memory: `publish-globally: true` restored on the PROJECT hub page and the amp-send CLI-contract reference; `architecture.md` description enriched as a recall surface.

### Added

- `tests/test_silent_failure_surfacing.py`: 4 real-subprocess tests pinning that failure paths reach stdout.

### Security

- bandit B108 (medium) in `scripts/amcos_spawn_agent.py`: the `--add-dir` scratch dir was the literal `/tmp` (predictable path); now resolved at runtime via `tempfile.gettempdir()`, which honors `TMPDIR`.
- RC-164 CRITICAL in `scripts/amcos_pre_push_hook.py`: docstring shell shape judged as an executable path; reworded.

### Pipeline

- Migrated to the CPV 5.21.1 canonical pipeline: consolidated `.github/workflows/ci.yml` (Lint / commitlint / zizmor / Validate / Test matrix / test-gate) replaces `validate.yml`; CPV refs pinned `@v5.21.1` in ci.yml, release.yml and `scripts/publish.py`.
- release.yml validate step: fail-closed `CRITICAL=` verdict check (a uvx 127/OOM no longer greens the step), `PLUGIN_SKIP_GITHUB_INTEGRITY=1` (hang risk on fresh runners, no security loss), tee'd report.
- Actions SHA-pinned and bumped: checkout v6→v7.0.1, setup-python v6→v7.0.0, setup-uv v8.2.0→v10.2.0; notify-marketplace checkout bumped and its extract step's grouped redirect fixed (actionlint SC2129).
- New CI config files: `.commitlintrc.json`, `.cspell.json`, `.jscpd.json`, `.mega-linter.yml`.
- jscpd ignore-list covers the load-bearing AMCOS protocol prose (agent prompts and amcos-* skills restate the full protocol text inline because sub-agents inherit nothing — duplication by design; rationale documented in-config; threshold raised nowhere).

    ## [2.35.1] - 2026-08-25

### Tests

- Pin the repointed CLI argvs via stub-CLI contract tests (TRDD-8E8D6618)    


