# Chief of Staff hooks

Hook registrations live in [`hooks.json`](hooks.json). Hook input arrives via
**stdin as JSON** — the scripts read stdin, not env vars. All registrations use
the `args` exec form (Claude Code v2.1.139+) for path-safe invocation; the
scripts themselves live in [`../scripts/`](../scripts/).

This file documents what each registered hook does. Keep it in sync with
`hooks.json` when adding, removing, or repointing a hook.

## Registered hooks

| Event | Script | Timeout | Purpose |
|---|---|---|---|
| `SessionStart` | `amcos_session_start.py` | 30s | Load session memory, initialize agent tracking, check system resources |
| `SessionEnd` | `amcos_session_end.py` | 30s | Save session memory and context on exit |
| `UserPromptSubmit` | `amcos_resource_check.py` | 30s | Check system resources before processing the user prompt |
| `UserPromptSubmit` | `amcos_heartbeat_check.py` | 30s | Check heartbeat status of all active agents before processing |
| `Stop` | `amcos_stop_check.py` | 60s | Block exit until all coordination work is complete and handoffs are saved |

## Notes

- The two `UserPromptSubmit` entries are independent matcher blocks and both
  fire on every prompt; each is non-blocking (additional-context only).
- The `Stop` hook honors the Claude Code v2.1.143 consecutive-block cap
  (8 blocks by default, override via `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`);
  see the docstring in `scripts/amcos_stop_check.py`.
- **Nothing but the decision object may reach stdout.** Since Claude Code
  2.1.248 a stdout `{…}` that is not valid JSON is reported as a HOOK ERROR
  with the parse message, where it used to be silently treated as plain text.
  `amcos_stop_check.py` has exactly one stdout write —
  `print(json.dumps(...))` at line 292 — and every diagnostic goes to stderr,
  which is what keeps it correct. Adding a bare `print()` anywhere in a hook
  script now turns a silent no-op into a visible failure: the stray text
  concatenates with the decision object and the result no longer parses. Keep
  diagnostics on stderr.
- Validation: hooks are validated by the remote CPV validator (the same gate
  `scripts/publish.py` runs) — `uvx --from
  git+https://github.com/Emasoft/claude-plugins-validation --with pyyaml
  cpv-remote-validate plugin . --strict`. This plugin ships no local validator
  scripts; `tests/test_component_contracts.py` additionally asserts hooks.json
  shape and script presence.
