---
trdd-id: 77M6SY47
title: CC-adoption deferred follow-ups from the v2.1 backlog adjudication
column: backburner
created: 2026-08-25T17:27:42+0200
updated: 2026-08-29T23:32:00+0200
current-owner: ai-maestro-chief-of-staff
created-by: ai-maestro-chief-of-staff
assignee: ai-maestro-chief-of-staff
task-type: feature
scope: project
project-id: ai-maestro-chief-of-staff
min-approval-requirement: none
parent-trdd: 23C5566E
review-after: 2026-11-29
---

# CC-adoption deferred follow-ups (from TRDD-23C5566E, adjudicated 2026-08-25)

TRDD-23C5566E's backlog was adjudicated against Claude Code 2.1.240 with every
premise re-verified against the LIVE docs (not the changelog from memory).
Items implemented or rejected are recorded in that card's closing adjudication.
These four remain wanted but not actionable today; each has a re-entry
condition. Pick ONE item up at a time — it becomes its own card (this card
then updates or closes).

## Item 1 — plugin `experimental.monitors` heartbeat (was Item B)

Replace the UserPromptSubmit heartbeat coupling with a plugin-declared
monitor. **Verified 2026-08-25:** `experimental.monitors` exists in
plugins-reference and is STILL marked experimental. Re-entry condition: the
field graduates out of `experimental.` (the original card's own gate).

## Item 2 — per-agent frontmatter hooks refactor (was Item E) — **REJECTED 2026-08-29**

~~Move agent-specific hook logic from central `hooks/hooks.json` into agent
frontmatter `hooks:`.~~

**REJECTED, not deferred — the refactor is impossible here and would be a
regression if attempted.** Two independent, verified reasons:

1. **The field is inert for agents loaded from a plugin.** Verbatim from the
   raw subagents reference (read from `curl` output, NOT a summarizer's
   rendering — see the lesson below):

   > For security reasons, plugin subagents don't support the `hooks`,
   > `mcpServers`, or `permissionMode` frontmatter fields. These fields are
   > ignored when loading agents from a plugin. If you need them, copy the
   > agent file into `.claude/agents/` or `~/.claude/agents/`.

   Precise scope: this is a property of **loading an agent from a plugin**, not
   an intrinsic property of these 10 `agents/*.md` files. The same files copied
   into `.claude/agents/` WOULD honour `hooks:`. But this repo ships the plugin,
   so for the shipped artifact the field is inert, and moving hook logic into
   frontmatter would **silently disable it** — working hooks become dead
   configuration, with no error. The documented workaround (copy the agents out
   of the plugin) would mean not shipping them as a plugin — a delivery-model
   change, out of scope for this item.
2. **There is no agent-specific logic to move anyway.** `hooks/hooks.json`
   declares 5 hooks across 4 events — `SessionStart`, `SessionEnd`,
   `UserPromptSubmit` (×2), `Stop` — every one with `matcher: "*"`. These are
   session-lifecycle hooks, not per-agent behaviour. The premise that
   agent-specific logic is sitting in the central file is false.

Re-open only if BOTH change: plugin-loaded agents stop having `hooks:` ignored,
AND genuinely per-agent hook behaviour exists to move. Neither is a waiting game
worth parking on, which is why this is closed rather than snoozed.

**Two independent statements in the raw doc support this**, which is why the
rejection is safe to make permanent:

1. the frontmatter table row — `Lifecycle hooks scoped to this subagent.
   Ignored for plugin subagents`; and
2. the security paragraph quoted above, which additionally names `mcpServers`
   and `permissionMode` and gives the copy-out-of-the-plugin workaround.

**Lesson — grepping raw HTML for prose gives FALSE NEGATIVES.** Verifying the
first quote, `grep -c 'Ignored for plugin subagents'` on the fetched page
returned **0**, and it was briefly concluded the phrase was absent and the
summary unfaithful. It is present; the count was 0 only because anchor tags
split it: `Lifecycle hooks</a> scoped to this subagent. Ignored for <a
href="#choose-the-subagent-scope">plugin subagents</a>`. A `[^<>]*` filter
fails for the same reason — it cannot match across a tag boundary. The
summarizer had been accurate all along. Two compounding errors to avoid:
asserting a NEGATIVE from a grep count that was never actually read (the tool
output was truncated), and treating tag-interrupted prose as missing text.
Match on a distinctive fragment BETWEEN tags, or strip tags first.

## Item 3 — `/goal` rewrite of the wait-for-* commands (was Item F)

**Verified 2026-08-25:** `/goal` exists in the commands reference (alongside
`/loop`). Deferred because the acceptance bar — "no regression in approval/ok
detection" — cannot be verified without a live multi-agent approval flow, and
an untested rewrite of a working coordination path is worse than polling.
Re-entry condition: a session with a live team where the flow can actually be
exercised end to end.

## Item 4 — per-spawned-agent OTEL correlation (was Item G)

Depends on the team-registry redesign (original card's own dependency, still
unmet — `amcos_team_registry.py` is CRUD over the hub CLI with no state
machine). Re-entry condition: the registry redesign lands.

## Re-check note (was Item D)

Tool-telemetry via PostToolUse was REJECTED, not deferred: `duration_ms` is
absent from the live hooks docs (verified 2026-08-25), and an every-tool-call
hook is a standing per-turn tax on every plugin user for an unrequested
dashboard. If `duration_ms` (re)appears in the docs AND a consumer asks for
per-tool latency, re-open with a fresh card citing both.

## Re-entry conditions re-verified 2026-08-29 — all four still UNMET

Checked first-hand, not carried over from the 2026-08-25 note:

- **Item 1** — fetched the live plugins reference. The field is still written
  `experimental.monitors`, and the page still says "Monitors are an
  experimental component". Has NOT graduated. Condition unmet.
- **Item 2** — condition question is MOOT: investigating it showed the refactor
  is invalid regardless of any sprint (frontmatter `hooks:` is ignored for
  plugin subagents, and no per-agent hook logic exists here). **REJECTED** —
  see its section above.
- **Item 3** — needs a live team to exercise the approval flow end to end.
  The AI Maestro hub is deliberately stopped right now (`aimaestro-teams.sh
  list` → "request to /api/teams failed (network, curl exit 7)"; a peer
  session confirms `pm2` shows `exit_code: 130`, a clean SIGINT stop, per an
  owner directive). No live team is reachable, so the acceptance bar still
  cannot be met. Condition unmet.
- **Item 4** — read `scripts/amcos_team_registry.py` (651 lines): still flat
  CRUD over the frozen hub CLI (`create_team`, `add_agent`, `remove_agent`,
  `update_team`, `list_teams`) with no state machine. The registry redesign
  has not landed. Condition unmet.

**Outcome of the 2026-08-29 pass:** Item 2 is now **REJECTED** on verified
evidence (see its section) — it leaves the backlog permanently rather than
waiting. Items 1, 3 and 4 remain blocked by conditions **outside this repo's
control**: a docs field graduating out of `experimental.`, a deliberately
stopped hub, and another card's redesign. None can be advanced by any action
available here, so the card stays `backburner` — deferred, not stalled.

`review-after: 2026-11-29` is set so this is a **snooze, not a mute**: the card
releases itself back into drift review in three months even if nobody touches
it. Without it, "blocked on an external condition" is indistinguishable from
"quietly abandoned".

## Notes and lessons learned
