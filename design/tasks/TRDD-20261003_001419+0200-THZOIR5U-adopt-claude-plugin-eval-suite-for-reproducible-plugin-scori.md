---
trdd-id: THZOIR5U
title: Adopt claude plugin eval suite for reproducible plugin scoring
column: backburner
status: tasked
created: 2026-10-03T00:14:19+0200
updated: 2026-10-03T00:15:06+0200
current-owner: user
created-by: user
task-type: feature
min-approval-requirement: none
scope: project
project-id: ai-maestro-chief-of-staff
assignee: user
mandate: true
mandated-by: none
approved: true
approval-judge: user
approval-datetime: 2026-10-03T00:14:19+0200
---

# Adopt claude plugin eval suite for reproducible plugin scoring

## Approval log

- 2026-10-03T00:14:19+0200 — MANDATE issued by user (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

## Body

This card records a DECISION TO PLAN, not to implement. CC 2.1.269 added `claude plugin eval` (scored, reproducible JSON+HTML results); the plugin has a pytest suite but no CC-native eval suite.
Scope to decide: eval scenarios (spawn/deny paths, approval routing), an optional eval/ suite, an optional CI job. Source: reports/audit/20261002_220406+0200-cc-changelog-30d-audit.md item R3.
