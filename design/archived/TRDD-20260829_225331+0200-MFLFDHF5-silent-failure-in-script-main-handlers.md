---
trdd-id: MFLFDHF5
title: Silent failure in amcos script main handlers and bump-version dry-run
column: complete
created: 2026-08-29T22:53:31+0200
updated: 2026-08-29T23:10:00+0200
current-owner: emasoft-chief-of-staff-10
created-by: emasoft-chief-of-staff-10
assignee: emasoft-chief-of-staff-10
task-type: bugfix
scope: project
project-id: ai-maestro-chief-of-staff
min-approval-requirement: none
release-via: none
implementation-commits: [522224c]
npt: []
eht: []
---

# Silent failure in amcos script main handlers and bump-version dry-run

Two defects of the same class — an error is produced and then not shown to the
operator. Both were reproduced first-hand on 2026-08-29; neither is inferred
from a grep.

## Finding A — `scripts/amcos_team_registry.py:641-644` (CONFIRMED)

`main()`'s catch-all reports the exception through `out.log()`:

```python
except Exception as e:
    out.log(f"Error: {e}")
    out.close()
    return 1
```

`AmcosOutput.log()` (`scripts/amcos_output_utils.py:82-87`) writes **only** to
the timestamped log file; `summary()` is the method that prints to stdout. So
any exception escaping `main()` exits 1 with **zero stdout and zero stderr**.

Every sibling failure path in the same `main()` calls
`out.summary("FAILED", ...)` — including line 637, immediately above the
catch-all. The catch-all is the lone exception, so this is an oversight, not a
deliberate machine-readable-stdout contract.

**Reproduced (network-free, deterministic):**

```
AIMAESTRO_TEAMS_CLI=/nonexistent/no-such-cli \
  uv run scripts/amcos_team_registry.py list
-> exit 1, stdout 0 bytes, stderr 0 bytes
```

Also reproduced against the real CLI, where the underlying trigger was
environmental — `aimaestro-teams.sh list` prints
`Error: request to /api/teams failed (network, curl exit 7)` (the AI Maestro
hub is not listening). The hub being down is **not** this card's concern; the
defect is that the wrapper discarded that diagnosis instead of relaying it.

## Finding B — `scripts/amcos_bump_version.py:368-369` (CONFIRMED)

The `--dry-run` scan swallows read failures outright:

```python
except Exception:
    pass
```

The **real** update path for the same files (`:210-212`) records the failure:

```python
except Exception as e:
    rel_path = py_file.relative_to(plugin_root)
    results.append((False, f"Error updating {rel_path}: {e}"))
```

A dry run exists to predict the real run. Because the dry-run path `pass`es
where the real path reports, a file that will fail during the real bump is
silently absent from the preview — the dry run under-reports, which is the
worst direction for a preview to be wrong in.

## Scope boundary (verified, so the fix stays small)

All 27 scripts importing `AmcosOutput` were audited. Only these two `main()`
handlers swallow. `amcos_notification_protocol.py`'s catch-all correctly
reaches stdout. The other `except Exception as e` sites matched by a first,
cruder grep are **helper functions that return the error to their caller**
(`amcos_configure_plugins.py:52`, `amcos_failure_recovery.py:118`,
`amcos_hibernate_agent.py:64`, `amcos_reindex_skills.py:77`,
`amcos_bump_version.py:106/148/210`, `amcos_approval_manager.py:531`) — those
propagate correctly and are **not** to be touched. Confirmed by reading each,
after the grep over-counted them.

## Widened scope — the exception-only audit was too narrow

The first audit looked only at `except` blocks and so missed the larger half:
plain early returns that `out.log(...)` then `return 1`. A second audit over
that pattern found **8 silent sites in total**, all fixed:

| site | kind |
|---|---|
| `amcos_team_registry.py:641` | catch-all (Finding A) |
| `amcos_bump_version.py:293/300/307/315/390` | early error returns |
| `amcos_bump_version.py:368` | dry-run `pass` (Finding B) |
| `amcos_notify_agent.py:192` | send-failure return |
| `amcos_download.py` verify | issues-found return (pass path summarized, fail path did not) |

Verified NOT defects, deliberately left alone: `amcos_design_search.py:293`
(prints to `sys.stderr`), `amcos_notification_protocol.py:755/760` (both
`print(json.dumps(...))`). Re-audit after the fix reports **0 remaining**.

## Acceptance criteria

- [x] A: a failing `amcos_team_registry.py` subcommand prints a `[FAILED]`
      summary line naming the error, and still exits 1. Verified live:
      `[FAILED] amcos_team_registry - Error: List teams: CLI invocation failed:
      [Errno 2] No such file or directory: '/nonexistent/x'`
- [x] B: the dry-run path records the same `(False, "Error updating ...")`
      tuple shape the real path records.
- [x] Real (non-mocked) regression tests for both:
      `tests/test_silent_failure_surfacing.py`, 4 passed.
- [x] Tests proven to FAIL against the pre-fix code (`git stash` + re-run:
      3 of 4 fail before, all 4 pass after). The 4th asserts the fix did not
      soften the non-zero exit, so it correctly passes on both.
- [x] Suite: **356 passed, 1 pre-existing failure** unrelated to this card —
      see below.

## Pre-existing suite failure — environmental, NOT this card, NOT repo code

`tests/test_cli_repoint_argv.py::test_add_agent_argv_matches_deployed_create_surface`
fails, and it fails identically with this card's changes stashed. Diagnosed to
a **host condition**, not to the repo:

- The test writes a stub CLI shell script and executes it. On this host,
  **executing a newly-created script file hangs indefinitely** (`rc=124` at 0%
  CPU, no output, and still hangs on a second exec of the same file), while
  pre-existing executables and `/bin/sh -c` run fine.
- The assertion itself is CORRECT: when the stub does run, `add_agent` produces
  exactly the pinned argv —
  `create agent-x --no-session --team TEAM-UUID --title member --plugin ai-maestro-programmer-agent`
  — and returns `success: true`. Verified by hand.
- The condition worsened mid-session: the sibling test passed in the full-suite
  run and failed on three consecutive re-runs afterwards (each run exactly 60 s
  = 2 × the 30 s CLI timeout).

**Do not "fix" that test or `add_agent`** — both are correct. It is a host
issue (endpoint-security style blocking of freshly written executables) and is
for the USER to resolve. Recorded so a later session does not chase it.

## Notes and lessons learned

- 2026-08-29 — **Correction (count):** this card says "8 silent sites"; the
  actual number of sites changed by commit `522224c` is **9**. Counted from the
  diff: `bump_version` 293/300/307/315 (4) + its dry-run error tuple (1) + its
  "Completed with N error(s)" return (1) + `download.py` verify (1) +
  `notify_agent.py:192` (1) + `team_registry.py` catch-all (1). The table above
  compresses `bump_version`'s five early returns into one row and lists the
  dry-run separately, which is where the miscount came from. The substantive
  claim is unaffected: every silent site found was fixed, and the re-audit
  reports zero remaining.
- 2026-08-29 — **Lesson (audit symmetry):** the before/after audits were first
  run with DIFFERENT predicates (a 4-line window excluding only `out.summary`
  before; a 5-line window also excluding `print(` and `file=sys.stderr` after),
  so "8 → 0" compared two different questions. Re-run symmetrically against
  `522224c^` with the single wide predicate: **pre-fix 8, post-fix 0**. It
  happened to hide nothing — under the narrow predicate the fixed tree still
  shows exactly the 3 verified non-defects that print via stderr/JSON — but a
  changed predicate between the two halves of a before/after is not evidence,
  and would have concealed a regression had one existed. DO NOT change the
  measurement between the before and the after; change only the code.
- 2026-08-29 — **Correction (hits vs sites):** the symmetric re-audit against
  `522224c^` reports "8", but that is **8 HITS = 7 SITES**. The 5-line window
  matches twice inside one site in `amcos_bump_version.py`: the separator
  `out.log("-" * 50)` at :382 and the real `out.log(f"\nCompleted with
  {errors}...")` at :385 both fall within range of the same `return 1`. So the
  arithmetic is **7 regex-visible sites + `download.py` verify + the dry-run
  `pass`** (neither of the last two is regex-visible — the first has too much
  distance between its `out.log` and its `return`, the second contains no
  `out.log` at all) **= 9**. The total of 9 is confirmed independently by
  enumerating every added code line in the commit: 8 × `out.summary("FAILED",
  …)` + 1 dry-run error tuple. Recorded because "pre-fix 8" invites a recount
  to 10.
