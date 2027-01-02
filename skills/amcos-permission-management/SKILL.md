---
name: amcos-permission-management
description: Use when requesting GovernanceRequest approval for agent lifecycle ops. Trigger with permission requests for spawn, terminate, hibernate, wake, or plugin install. Loaded by ai-maestro-chief-of-staff-main-agent
user-invocable: false
license: Apache-2.0
compatibility: Requires AI Maestro messaging system and GovernanceRequest API (v1).
metadata:
  author: Emasoft
  version: 2.0.0
context: fork
background: false
agent: ai-maestro-chief-of-staff-main-agent
---

# AMCOS Permission Management Skill -- GovernanceRequest

## Overview

Uses the **GovernanceRequest** state machine to authorize privileged operations. Requests transition: `pending -> remote-approved/local-approved -> dual-approved -> executed/rejected`

**Same host (the normal case):** the MANAGER decides, asked by AMP. The server takes requests for an agent on **another host** only; it refuses its own host.

### MCP server allowlists

Since Claude Code v2.1.259, `managedMcpServers` (organization-managed servers) no longer pass through `allowedMcpServers` — that setting now governs only MCP servers users add themselves. When reasoning about which servers a spawn or plugin install will expose, do not assume `allowedMcpServers` constrains organization-managed servers.

## Prerequisites

1. `amcos_approval_manager.py` and the `amp-send` CLI; for another host also `aimaestro-governance.sh` (auth via AID — R28, no password)
2. Agent roles and team membership defined
3. Source and target manager identities known

## When Approval Is Required

| Operation | Scope | Approval Type |
|-----------|-------|---------------|
| Agent Spawn | local | sourceManager |
| Agent Spawn | another host | not possible on the server |
| Agent Terminate | any | sourceManager (+ target if another host) |
| Hibernate/Wake | local | sourceManager |
| Plugin Install | any | sourceManager (+ target if another host) |
| Critical Op | any | sourceManager (+ target if another host) (R28 portfolio mandate/approval token — no agent password, R32) |

## Instructions

### PROCEDURE 1: Submit GovernanceRequest

1. Identify operation type and scope (local vs cross-team)
2. Determine required approvers
3. `amcos_approval_manager.py create --type <operation> --agent <name> --reason "<why>"`: asks the MANAGER by AMP and records the request. For another host add `--target-host <host-id> --payload-json '{"agentId":"<uuid>",…}'` and use a server type (`configure-agent`, `transfer-agent`, `add-to-team`, …)
4. Keep the returned `request_id`

### PROCEDURE 2: Track GovernanceRequest State

1. Look for the MANAGER's answer with `amp-inbox` and record it: `amcos_approval_manager.py respond --id <request_id> --decision approved|rejected --comment "<answer>"`. Another host: `wait --id <request_id>` polls the server
2. Monitor transitions through approval states
3. Another host: handle `429` with exponential backoff

### PROCEDURE 3: Handle Timeouts and Escalation

| Elapsed | Action |
|---------|--------|
| 60s | Reminder to pending approver(s) |
| 90s | Urgent notification |
| 120s | Auto-proceed (spawn/wake) or abort (terminate/hibernate/critical) |

### Checklist

Copy this checklist and track your progress:

- [ ] Determine operation scope (local vs cross-team)
- [ ] Identify required approvers (source and/or target manager)
- [ ] Submit the request and keep its `request_id`
- [ ] Wait for the decision and record it
- [ ] Handle timeouts per escalation timeline

## Output

Approved: `status` `local-approved` (same host); another host: `executed`, the server did it. Rejected: `status: "rejected"` with `reason` field.

## Governance Details

See governance-details-and-examples in Resources for payload format and approval examples.

## Error Handling

| Issue | Resolution |
|-------|------------|
| Manager offline | Escalation timeline (60s/90s/120s) |
| API 429 | Back off per Retry-After header |
| MANAGER's AMP name | `manager` in the result of `create`, or `aimaestro-governance.sh status` (`managerName`). Names such as `amama-assistant-manager` in the references are examples |
| Conflicting approvals | Latest timestamp wins; log conflict |

## Examples

**Input:** Submit a local agent-spawn request

```bash
uv run python scripts/amcos_approval_manager.py create --type spawn \
  --agent libs-svg-impl-02 --reason "Parallel work on issue 42"
```

**Expected result:** `{"success": true, "request_id": "GR-…", "status": "pending", "message_sent": true}`. If `success` is false, nobody was asked.

## Resources

- [governance-details-and-examples](references/governance-details-and-examples.md) — Payload format, approval flow, rate limiting, audit, examples
  - GovernanceRequest Payload
  - Simplified Local Approval
  - Rate Limiting
  - Audit Trail
  - Quick Checklist
  - API Response (Primary)
  - Offline Degradation
  - Example 1: Spawn Agent (Local, Same Team)
  - Example 2: Cross-Team Plugin Install
  - Plugin Prefix Reference
