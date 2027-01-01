# Repoint spec — skill REFERENCE DOCS + the spec doc off direct `/api/` → frozen CLI (#20, v2.18.4)

**Commit on `main` (do NOT push / no publish.py — orchestrator publishes).** These are skill REFERENCE DOCS: repoint the **curl / instruction examples** (a `curl …/api/…` example tells the reading agent to call the API directly = an instruction) to the equivalent CLI command; LEAVE purely descriptive prose alone (a sentence like "stored server-side via the API" is fine). All verbs below are DEPLOYED + verified. Use Read+Edit (never sed/scripts). NO backward-compat.

## Verified deployed verb surfaces
- `aimaestro-governance.sh`: `requests [--status|--type|--host|--agent]` (LIST) · `request --type T [--password P --agent --role --target-host --requested-by --payload-json]` (CREATE) · `approve <id> --password P [--approver]` · `reject <id> --password P [--rejector --reason]` · `transfer create|list|resolve|approve|reject`.
- `aimaestro-teams.sh`: `list · show <id> · create · update · delete · add-agent · remove-agent`.

## Per-file plan (14 ref-docs + 1 spec)
### A. GOVERNANCE → `aimaestro-governance.sh` (curl examples → CLI)
`POST …/api/v1/governance/requests` → `aimaestro-governance.sh request --type <T> [--payload-json '{…}']`; `GET …/requests` (list) → `aimaestro-governance.sh requests [--status <S>]`; an approve/reject example → `aimaestro-governance.sh approve <id> --password <P>` / `reject <id> --password <P> [--reason <R>]` (showing `--password P` in a DOC example is fine).
- `skills/amcos-permission-management/references/op-track-pending-approvals.md`
- `skills/amcos-permission-management/references/op-handle-approval-timeout.md`
- `skills/amcos-permission-management/references/approval-workflow-engine.md`
- `skills/amcos-permission-management/references/governance-details-and-examples.md`
- `skills/amcos-permission-management/references/op-request-approval.md`

### B. TRANSFER → `aimaestro-governance.sh transfer` (curl examples → CLI)
`POST …/api/…/governance/transfers` → `aimaestro-governance.sh transfer create [--payload-json '{…}']`; list → `transfer list`; approve/resolve → `transfer resolve <id>` (or `transfer approve <id>`).
- `skills/amcos-transfer-management/references/transfer-procedures-and-examples.md` (also has 1 `/api/teams` → `aimaestro-teams.sh list`)
- `skills/amcos-transfer-management/references/op-approve-transfer-request.md`
- `skills/amcos-transfer-management/references/op-create-transfer-request.md`

### C. TEAMS-parts of mixed → `aimaestro-teams.sh list` (only the `/api/teams` refs)
- `skills/amcos-agent-termination/references/success-criteria.md` — `/api/teams` → `aimaestro-teams.sh list`; the `/api/agents` (issue-label) refs → group-D marker.
- `skills/amcos-label-taxonomy/references/op-sync-registry-with-labels.md` — same split.

### D. LABEL-ISSUE refs → DECOUPLE-BLOCKED marker (no CLI verb exists)
There is NO issue-label-assignment verb (`--label` on `agent create/update` is only a persona display name, NOT GitHub-issue-label assignment). For each `/api/agents` issue-label example, replace the live URL with a clear note + this exact marker comment (HTML comment for `.md`):
`<!-- DECOUPLE-BLOCKED ai-maestro#36: issue-label assignment has no frozen-CLI verb (agent --label is a persona name, not a GitHub-issue label). Pending a follow-up verb. -->`
- `skills/amcos-label-taxonomy/references/op-assign-agent-to-issue.md`
- `skills/amcos-label-taxonomy/references/op-terminate-agent-clear-assignments.md`
- `skills/amcos-label-taxonomy/references/label-commands-and-examples.md`
- (+ the `/api/agents` parts of the two group-C files)

### E. SESSIONS → DECOUPLE-BLOCKED marker (no clean verb)
`skills/amcos-team-coordination/references/coordination-overview-and-examples.md` — the lone `curl …/api/sessions | jq '.sessions[]|select(.project==…)'` (list sessions filtered by project) has no clean verb (`aimaestro-agent.sh list` returns agents-with-sessions, not a project-filtered flat session list). Replace the live URL with a note + the marker:
`<!-- DECOUPLE-BLOCKED ai-maestro#36: list-sessions-by-project has no frozen-CLI verb (agent list returns agents+sessions, not a project-filtered session list). Pending a follow-up verb. -->`

### F. SPEC doc → reframe
`docs/TEAM_REGISTRY_SPECIFICATION.md` — rewrite the HTTP endpoint table + curl examples to describe the **`aimaestro-teams.sh` / `aimaestro-agent.sh` CLI surface** instead of REST endpoints (it's a spec describing how to manage the registry). The `/api/teams/{id}/agents` POST/PATCH (register/status) have NO CLI verb → note them as `DECOUPLE-BLOCKED ai-maestro#36` (register-only + status-set verbs pending). Keep it descriptive + accurate.

## Gates (hard)
- `grep -rn '/api/' skills/ docs/ | grep -v amcos-onboarding` → only `DECOUPLE-BLOCKED` marker comment lines may remain (groups D/E/F residuals); NO live `curl …/api/…` instruction.
- Verb-audit: every inserted `aimaestro-*.sh <verb>` matches the surface above.
- Re-read each edited file; examples must be runnable + accurate.

## Commit
Stage ONLY the edited files BY NAME (never `git add -A`). Commit:
`git -c user.name="Emasoft" -c user.email="713559+Emasoft@users.noreply.github.com" commit -m "refactor(#20): repoint skill reference docs + spec off direct /api/ → frozen CLIs (governance/transfer/teams verbs; label-issue + sessions + register/status residual-marked)"`
