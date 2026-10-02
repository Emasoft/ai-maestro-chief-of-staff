---
trdd-id: 13OVQP2I
title: Fix six strict-blocking claude plugin validate warnings to enable strict Step 5b
column: backburner
status: tasked
created: 2026-10-03T01:09:10+0200
updated: 2026-10-03T01:11:26+0200
current-owner: main-agent@ai-maestro-chief-of-staff
created-by: main-agent@ai-maestro-chief-of-staff
task-type: bugfix
min-approval-requirement: none
scope: project
project-id: ai-maestro-chief-of-staff
assignee: main-agent@ai-maestro-chief-of-staff
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@ai-maestro-chief-of-staff
approval-datetime: 2026-10-03T01:09:10+0200
---

# Fix six strict-blocking claude plugin validate warnings to enable strict Step 5b

## Approval log

- 2026-10-03T01:09:10+0200 — MANDATE issued by main-agent@ai-maestro-chief-of-staff (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
2026-10-03 review note: the six-count is worker-attested from its --strict run; the main agent verified the bare-mode warning CLASS (root CLAUDE.md + runtime-dead hook entries) but reproduced only two hook warnings in its excerpt — on first work of this card, re-run claude plugin validate --strict and correct the count before fixing. Two framing notes: the five 'entry ignored at runtime' hook entries are a FUNCTIONAL bug independent of strictness (intended hook behavior silently absent), and flipping Step 5b to strict accepts red-lighting any future CC warning class (the actionlint-precedent trade). Column note: todo is equally legal if the gate tightening is wanted soon.

## Body

publish.py Step 5b (f6b1f5d) runs `claude plugin validate` BARE because --strict exits 1 on six PRE-EXISTING warnings: the root CLAUDE.md plus five hook command entries flagged 'Invalid command hook (command: Invalid input: expected string, received undefined); entry ignored at runtime' — i.e. the plugin ships hook entries that silently do nothing at runtime. Until these are fixed, the gate cannot be tightened to --strict and the warnings are a permanent false-green. Scope: fix or remove each of the six warning sources in hooks/hooks.json (+ whatever the root CLAUDE.md warning is), re-run claude plugin validate --strict to exit 0, then flip Step 5b to strict in scripts/publish.py. Source: changelog audit R6 + commit f6b1f5d body. Verified 2026-10-03: bare validate passes with exactly these warnings visible.
