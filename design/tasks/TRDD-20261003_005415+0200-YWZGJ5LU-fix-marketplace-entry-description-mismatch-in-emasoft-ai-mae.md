---
trdd-id: YWZGJ5LU
title: Fix marketplace entry description mismatch in Emasoft ai-maestro-plugins
column: backburner
status: tasked
created: 2026-10-03T00:54:15+0200
updated: 2026-10-03T00:55:27+0200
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
approval-datetime: 2026-10-03T00:54:15+0200
---

# Fix marketplace entry description mismatch in Emasoft ai-maestro-plugins

## Approval log

- 2026-10-03T00:54:15+0200 — MANDATE issued by main-agent@ai-maestro-chief-of-staff (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

## Body

The marketplace entry for ai-maestro-chief-of-staff in Emasoft/ai-maestro-plugins (.claude-plugin/marketplace.json, 13 plugins) carries a short title-variant description: 'CHIEF-OF-STAFF title — per-team agent management, staff planning'. The plugin's own .claude-plugin/plugin.json description is materially different (longer; carries 'Requires AI Maestro v0.26.0+ and Claude Code v2.1.139+' and the lifecycle/governance/failure-recovery scope). Since CC 2.1.268 plugin display metadata prefers the marketplace entry over plugin.json, the mismatch shows to users. Evidence: reports/changelog-adoption/20261003_000000+0200-r15-marketplace-entry-hunt.md (gitignored; findings restated here). FIX BELONGS TO THE ai-maestro-plugins REPO — never edit that tree from this project. The local clone at /Users/emanuelesabetta/Code/AI-MAESTRO-PLUGINS-MARKETPLACE/ai-maestro-plugins/ carries uninterrogated git state (REBASE_HEAD present); verify against the live GitHub manifest before any fix. Path: file an issue or a fix PR against Emasoft/ai-maestro-plugins upstream.
