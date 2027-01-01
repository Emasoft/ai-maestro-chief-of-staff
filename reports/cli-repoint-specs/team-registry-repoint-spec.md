# Repoint spec — `scripts/amcos_team_registry.py` off direct `/api/` → frozen CLI (#20)

**Branch:** `decouple/api-to-frozen-cli` (commit-not-publish). **Pattern exemplar:** commit `4bc648d` repointed `amcos_generate_team_report.py` (urllib → `subprocess` to `aimaestro-teams.sh list`). Match that style.

**All verb surfaces below were verified against `~/ai-maestro/scripts/` source (read-only). Do NOT invent verbs/flags. You MAY read those source files read-only to double-check, but NEVER edit anything outside this repo.**

## Goal
Replace the urllib infrastructure (`_api_url`, `_make_request`, `_handle_urllib_response`, `_handle_http_error`, and the `urllib.*` imports + `API_BASE`) with `subprocess` calls to the frozen CLIs. Preserve EVERY public function's signature AND its return-dict shape (callers depend on `{"success": bool, ...}` / `data.get("teams")` / the `_handle_http_error`-style error dict). Use a CLI-name env override exactly like `amcos_notify_agent.py`: `TEAMS_CLI = os.environ.get("AIMAESTRO_TEAMS_CLI", "aimaestro-teams.sh")` and `AGENT_CLI = os.environ.get("AIMAESTRO_AGENT_CLI", "aimaestro-agent.sh")`. NO backward-compat/legacy code (delete the urllib helpers entirely — only one transport).

## Per-function mapping (verified)
1. **`list_teams()`** → `aimaestro-teams.sh list` (stdout = JSON array of teams). Wrap to preserve the caller contract: return `{"success": True, "teams": <parsed-array>}` (callers do `data.get("teams", [])`). On CLI failure return `{"success": False, "error": "<msg>"}`.
2. **`create_team(team_name, repo_url, project_board_url=None)`** → `aimaestro-teams.sh create --name <team_name> --gh-owner <O> --gh-repo <R>`.
   - Decompose `repo_url` (`https://github.com/<O>/<R>` or `…/<R>.git`) into owner `<O>` + repo `<R>` (strip scheme/host + trailing `.git`). Keep the local `validate_team_name` check.
   - `created_by` → DROP (server infers creator from CLI/AID auth).
   - **RESIDUAL — `project_board_url` (github_project):** `aimaestro-teams.sh create` has NO `--gh-project` flag (verified). If `project_board_url` is provided, still create the team with the rest, but emit a stderr warning AND leave this exact code comment at the call site:
     `# DECOUPLE-BLOCKED ai-maestro#36: github_project — aimaestro-teams.sh create has no --gh-project flag yet; field dropped until it ships.`
3. **`add_agent(team_id, agent_name, role, plugin, host, ai_maestro_address=None)`** → cross-CLI `aimaestro-agent.sh create --team <team_id> --title <governance_role> --plugin <plugin> --label <role> --status active <agent_name>`. Keep the local role/plugin validation + `governance_role = ROLE_CONSTRAINTS[role].governance_role`. `host` + `ai_maestro_address` → DROP (server-inferred; verified `agent create` has no `--host`).
4. **`remove_agent(team_id, agent_id)`** → `aimaestro-teams.sh remove-agent <team_id> <agent_id>` (positional).
5. **`update_team(team_id, updates)`** → `aimaestro-teams.sh update <team_id>` mapping known `updates` keys to flags: `name→--name`, `description→--description`, `agents→--agents`, `orchestrator→--orchestrator`. For an unknown key, skip it + stderr-warn (don't crash).
6. **`update-status` command in `main()` (~line 417-433)** — the inline PATCH to `/api/teams/{team_id}/agents/{agent_id}` with `{status,...}`. **RESIDUAL — no clean verb:** agent `update` handles tags/task/model NOT status (verified); only lifecycle verbs `hibernate`/`wake`/`restart` exist, which *act* (suspend/resume the process) rather than set a registry status label — a semantic mismatch + a design call. Do NOT guess a mapping. Replace the urllib PATCH with a clear failure that prints the residual + this comment:
   `# DECOUPLE-BLOCKED ai-maestro#36: update-status — no generic agent-status-set verb (agent update=tags/task/model only; hibernate/wake/restart are actions, not label-sets). Pending MANAGER design call (same class as approval_manager.sync_local_to_api).`
   Make the `update-status` branch return/print a `{"success": False, "error": "update-status DECOUPLE-BLOCKED ai-maestro#36 ..."}` (fail-fast, no silent no-op).

## subprocess helper (write once, use everywhere)
A small helper like:
```python
def _run_cli(argv: list[str], context: str) -> dict[str, Any]:
    try:
        # run argv as a list with captured text output and a 30 s timeout -> result
    except (subprocess.SubprocessError, OSError) as exc:
        return {"success": False, "error": f"{context}: CLI invocation failed: {exc}"}
    if result.returncode != 0:
        return {"success": False, "error": f"{context}: {result.stderr.strip() or 'non-zero exit'}"}
    out = result.stdout.strip()
    if not out:
        return {"success": True}
    try:
        return {"success": True, **({"data": json.loads(out)} if out.startswith(("{","[")) else {"raw": out})}
    except json.JSONDecodeError:
        return {"success": True, "raw": out}
```
Adapt the return wrapping per-function so existing callers keep working (e.g. `list_teams` puts the array under `"teams"`).

## Gates (hard)
- `python3 -m py_compile scripts/amcos_team_registry.py` → must pass.
- `grep -n '/api/' scripts/amcos_team_registry.py` → only the 2 DECOUPLE-BLOCKED comment lines may mention the path contextually; NO live `/api/` URL in any `_api_url(...)`/request call. Remove `_api_url`, `_make_request`, `_handle_urllib_response`, `_handle_http_error`, and the `urllib`/`API_BASE` lines.
- Verb-audit: every inserted `aimaestro-*.sh <verb> --flag` must match the verified surface above.
- Re-read the whole file after editing; confirm no caller references a deleted helper.

## Commit (commit-not-publish; do NOT push / no publish.py)
Stage ONLY `scripts/amcos_team_registry.py` BY NAME. Commit:
`git -c user.name="Emasoft" -c user.email="713559+Emasoft@users.noreply.github.com" commit -m "refactor(#20): repoint amcos_team_registry.py off direct /api/ → aimaestro-teams.sh/aimaestro-agent.sh (github_project + update-status residual-marked)"`
