---
trdd-id: Y1NH9153
title: Align COS persona and contracts with Claude Code 2.1.243 through 2.1.248
column: complete
created: 2026-08-28T02:16:07+0200
updated: 2026-08-28T02:28:44+0200
release-via: none
implementation-commits: [4a561d4, ce08bcf, f5ff825]
current-owner: ai-maestro-chief-of-staff
created-by: ai-maestro-chief-of-staff
assignee: ai-maestro-chief-of-staff
task-type: docs
scope: project
project-id: ai-maestro-chief-of-staff
min-approval-requirement: none
external-refs: ["Claude Code changelog 2.1.234-2.1.248 (USER supplied 2026-08-28)"]
---

# Align COS persona and contracts with Claude Code 2.1.243 through 2.1.248

USER supplied the Claude Code changelog for 2.1.234 → 2.1.248 and asked the project to
align with it and take advantage of it.

Measured first: the persona's Communication-Permissions section was already current
through **2.1.239** (it cites 2.1.232, 2.1.236, 2.1.238 and 2.1.239 by number, including
the 2.1.238 "refused" bounce and its LIMIT). So the delta is 2.1.243 → 2.1.248 only.
A sweep of `skills/ commands/ docs/ shared/ hooks/ README.md CLAUDE.md` against eight
candidate staleness classes (transport availability, subagent send addressing,
`crossSessionInbound` validation, `ListAgents` completeness, the removed "Default
teammate model" setting, `/loop` dynamic mode, the `workflow-authoring` skill split,
Sonnet 5's 967K auto-compact window) returned **zero** findings — messaging prose is
concentrated in the main agent because TRDD-3ICG52TO swept the skills to AMP CLIs.

## What changed

Three facts in the 2.1.243-2.1.248 window bear on claims this persona already makes.

1. **A subagent's cross-session send is addressed as the PARENT** (2.1.248). The
   Subagent Restriction section bounded *who* can send (shipped `amcos-*` cannot,
   mechanically; a fork might, in prose) but never said what happens when one does.
   It sends under the parent session's address and any reply lands in the parent's
   conversation. Both halves are governance-relevant: a subagent reaching a forbidden
   title commits the parent's violation, not a smaller one of its own; and an
   unexplained inbound reply is a subagent's send coming home, not an authenticated
   channel opening — which matters most for the one title that genuinely does receive
   authenticated instructions over AMP.

2. **An invalid `crossSessionInbound` value no longer fails silently** (2.1.248) —
   it warns and HOLDS under user settings, REFUSES under managed settings. The R42.9
   lockdown prose described the guarantee without noting that a typo in the key used to
   leave a workdir quietly OPEN while the sweep reported it locked down.

3. **The transport reaches deployments where it previously did not** — 2.1.243 fixed it
   silently switching off in user namespaces and rootless containers; 2.1.248 brought it
   to Bedrock, Vertex, Foundry and telemetry-disabled sessions. Same direction of travel
   the persona already documents for the directory, applied to WHERE instead of WHOM.

## Deliberately NOT adopted

`experimental.cacheTtl` in agent frontmatter (2.1.248, `"5m"` | `"1h"`). A 1h TTL costs a
more expensive cache WRITE and only pays back when the agent is re-invoked after 5m and
within the hour. Nothing here measures the amcos-* re-invocation interval, so pinning a
TTL now would be a guess dressed as an optimisation. Revisit with a measurement, not a
changelog line.

No `plugin.json` floor bump: the new prose DESCRIBES 2.1.248 behaviour, it does not
DEPEND on it. The stated `v2.1.139+` floor still holds.

## Acceptance

- [x] persona carries all three facts, each with its load-bearing limit
- [x] the subagent-addressing fact is PINNED by a contract test whose phrase cannot pass
      on a persona ignorant of it (`goes out under the parent session's address`)
- [x] `tests/test_component_contracts.py` green (204 passed)
- [x] mechanical hygiene audit (BOM, doubled skill-name prefix, wildcard-before-subcommand
      Bash rules, literal `${CLAUDE_PLUGIN_ROOT}`, agent model pins) triaged — all five
      CLEAN, settled by the orchestrator after the worker stalled
- [x] skill-authoring references audited (unit 4): 0 wrong, 2 incomplete, both fixed in
      `ce08bcf` (BOM check added to both validation checklists, one-liner pre-tested)
- [x] `hooks/README.md` audited (unit 5): 2.1.243 `if`-conditions not applicable (zero
      declared), 2.1.248 stdout-JSON rule documented; the audit also caught every timeout
      in the README table being 6x wrong vs `hooks.json` — fixed in `f5ff825`

## Scope that grew during execution

Filed as a persona-prose task. Four further units were added as evidence
demanded them, each recorded in `reports/changelog-alignment/DELEGATION.md`:
two adversarial reviews found real proxy reads in my own verification (a
messaging-token grep standing in for all version-pinned prose; a documented BOM
check standing in for a scanned repo), and unit 5 surfaced a defect the
changelog had nothing to do with.

Nothing here was found by reading the changelog harder. The changelog set the
question; the findings came from reading the artifacts.

## Verification ledger

- `uv run pytest tests/ -q` → 353 passed
- new contract assertion proven load-bearing: pinned phrase absent from `HEAD~1`,
  present now — the test would have failed on the pre-edit persona
- BOM scan: 0 across 241 shipped files, by a raw byte test independent of the
  `xxd` one-liner shipped in the checklists
- persona release citations located positionally (lines 757/806/819/820/829/841/
  849/974/976), all inside the windows actually read

## Known limit, stated rather than hidden

The v2.1.143 eight-consecutive-block Stop-hook cap asserted in `README.md:229`
and `hooks/README.md:25` is **uncontradicted by the changelog window supplied
(2.1.234–2.1.248)** — which is weaker than "verified" in two ways: absence of a
changelog line is weak evidence a behaviour is unchanged, and a change anywhere
in 2.1.144–2.1.233 would be invisible to this reasoning entirely. Settling it
needs the harness, not a changelog.
