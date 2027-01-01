# Repoint spec — `scripts/amcos_approval_manager.py` off direct `/api/` → frozen CLI (#20, v2.18.3)

**Branch:** commit on `main` (do NOT push, do NOT run publish.py — the orchestrator publishes later). **Pattern exemplar:** the already-shipped `scripts/amcos_team_registry.py` (urllib client → subprocess `_run_cli` wrapper) and `scripts/amcos_notify_agent.py` (env-overridable CLI name). Match that style. The deployed CLI `aimaestro-governance.sh` is now on PATH; verb surface verified from source — do NOT invent verbs.

## Goal
Replace the urllib `GovernanceAPI` class (lines ~77-180) internals with `subprocess` calls to `aimaestro-governance.sh`, KEEPING the four public method signatures (`submit`, `get`, `update`, `list_requests`) and the `.available` flag so the 6 callers (`create_request`, `get_request`, `list_requests`, `respond_to_request`, `wait_for_decision`, `sync_local_to_api`) are UNCHANGED and keep their return-shape contracts. Use `GOV_CLI = os.environ.get("AIMAESTRO_GOVERNANCE_CLI", "aimaestro-governance.sh")`. Delete the urllib imports + `DEFAULT_API_BASE` + `GOVERNANCE_API_PATH` (NO legacy — one transport only).

## Verified `aimaestro-governance.sh` verb surface (deployed)
- `requests [--status S] [--type T] [--host H] [--agent A]` = LIST (returns JSON array). NO show-single-by-id verb.
- `request --type T [--password P] [--agent A] [--role R] [--target-host H] [--requested-by RB] [--payload-json '{…}']` = CREATE (POST).
- `approve <id> --password P [--approver UUID]` / `reject <id> --password P [--rejector UUID] [--reason R]` — password-REQUIRED formal endpoints (NOT what COS's generic status-PATCH needs).

## Method-by-method repoint
1. **`submit(request_data)`** → `aimaestro-governance.sh request --type <request_data["type"]>` plus, when present, `--agent`/`--role`/`--target-host`/`--requested-by` from matching keys, and `--payload-json <json.dumps(request_data)>` to carry the full body. Return the parsed JSON object on success (so `create_request`'s `if "request_id" in api_response` still works), or None on CLI failure. Set `self.available` True/False by exit code.
2. **`get(request_id)`** → `aimaestro-governance.sh requests` (no flag = all), parse the JSON array, client-filter for the element whose id matches `request_id` (`.id`/`._id`/`.request_id`). Return that dict or None. (No show-by-id verb exists.)
3. **`list_requests(status, requester)`** → `aimaestro-governance.sh requests [--status <status>]`, parse array; if `requester` given, client-filter by `.requester`. Return the list (preserve the existing `result.get("requests", result.get("data", []))` unwrap if the CLI wraps).
4. **`update(request_id, updates)`** → **GRACEFUL-DEGRADE, do NOT hard-fail.** COS's update is a generic password-LESS status-PATCH (set status to local-approved/rejected/etc.) — the CLI has NO generic status-set verb (only the password-required `approve`/`reject` formal endpoints, which are a different operation COS does not use). So: log to stderr a one-line `DECOUPLE-BLOCKED ai-maestro#36` notice, set `self.available = False`, and **return None**. This makes the callers (`respond_to_request`, `sync_local_to_api`) degrade to their YAML-mirror + AMP path exactly like the old api-unreachable branch — the decision is still recorded locally and the requester still notified; only the server-side status sync is deferred. Add this exact comment above the body:
   `# DECOUPLE-BLOCKED ai-maestro#36: generic password-less status-PATCH has no CLI verb (approve/reject are password-required formal endpoints, a different op COS doesn't use; a status-set verb is pending). Graceful-degrade: return None so respond_to_request/sync_local_to_api fall back to YAML-mirror + AMP (decision still recorded locally), same as the old api-unreachable path.`

## subprocess helper
Write a small `_run_gov(argv, context)` (timeout 30, capture stdout/stderr) returning the parsed JSON (or None on non-zero exit / non-JSON), and set `.available` from the exit code. Mirror `amcos_team_registry.py::_run_cli`.

## Gates (hard)
- `python3 -m py_compile scripts/amcos_approval_manager.py` passes.
- `grep -n '/api/' scripts/amcos_approval_manager.py` → ONLY the one DECOUPLE-BLOCKED comment line may mention the path; NO live `/api/` URL, NO `urllib`, NO `_request`/`urlopen`. Remove the urllib imports + `DEFAULT_API_BASE` + `GOVERNANCE_API_PATH`.
- Verb-audit: every inserted `aimaestro-governance.sh <verb> --flag` matches the surface above (only `request` + `requests` are used; NOT `approve`/`reject`).
- Re-read the whole file after editing; confirm no caller references a deleted symbol and the `{"success"/data}` shapes still hold.

## Method (project rules)
- Read + Edit tools only (never sed/python-script edits). Read the file before editing.
- NO backward-compat. Preserve every public function signature + return shape.

## Commit (commit, do NOT push / no publish.py)
Stage ONLY `scripts/amcos_approval_manager.py` BY NAME. Commit:
`git -c user.name="Emasoft" -c user.email="713559+Emasoft@users.noreply.github.com" commit -m "refactor(#20): repoint amcos_approval_manager.py off direct /api/ → aimaestro-governance.sh (create/list/get; decision+sync graceful-degraded, status-set verb pending)"`
