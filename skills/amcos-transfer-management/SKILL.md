---
name: amcos-transfer-management
description: Use when an agent needs to be transferred between teams. Trigger with transfer requests, transfer approvals, or transfer status checks. Loaded by ai-maestro-chief-of-staff-main-agent
user-invocable: false
license: Apache-2.0
compatibility: "AI Maestro v0.26.0+"
metadata:
  author: Emasoft
  version: 1.0.0
context: fork
background: false
agent: ai-maestro-chief-of-staff-main-agent
---

# AMCOS Transfer Management

## Overview

Transfer management handles agent movement between teams with a TransferRequest. Before an agent moves, the MANAGER must approve and the target COS must accept.

**`transfer resolve --action approve` moves the agent at once.** One call by the source COS or the MANAGER is enough for the server, and it asks nobody else. Ask first, run it last.

This skill is **TEAM-SCOPED**: you can only initiate transfers OUT of your team and accept transfers INTO your team.

**States:** `pending -> approved` (the agent moved) or `pending -> rejected`

## Prerequisites

1. AI Maestro v0.26.0+ running locally
2. `aimaestro-governance.sh` available on PATH
3. The `amp-send`/`amp-inbox`/`amp-reply` CLIs available
4. Agent to transfer is active in source team; target team exists with capacity

## Instructions

1. Identify the agent to transfer and the target team
2. Verify the agent is active in your team and the target team has capacity
3. Submit a TransferRequest via `aimaestro-governance.sh transfer create` (auth resolved internally; all ids are UUIDs). Nothing moves yet
4. Ask the target COS by AMP, with the transfer `id`
5. It accepted: ask the MANAGER with `amcos_approval_manager.py create --type transfer-agent --scope cross-team`, for an answer by AMP
6. Both said yes: run `aimaestro-governance.sh transfer resolve <id> --action approve`. One refused: `--action reject --reject-reason "<why>"`
7. Verify agent appears in target team roster and is removed from source roster

### Checklist

Copy this checklist and track your progress:

- [ ] Confirm agent is active in source team
- [ ] Verify target team exists and has capacity
- [ ] Submit TransferRequest and keep its `id`
- [ ] Target COS accepted, then MANAGER approved, both naming this transfer
- [ ] Run `transfer resolve` last
- [ ] Verify the agent in the target team's roster

## Output

| Operation | Expected Output |
|-----------|----------------|
| Create TransferRequest | JSON with `request.id`, `request.status: "pending"` |
| `resolve --action approve` | `status` `approved`; the agent is in the target team |
| `resolve --action reject` | `status` `rejected`; nothing moved |

## Error Handling

| Error | Cause | Recovery |
|-------|-------|----------|
| `404` on create | Agent/team ID not found | Verify IDs via registry |
| `409` on create | Pending transfer exists | Wait for existing to complete |
| `403` on resolve | Caller is neither source COS nor MANAGER | The target COS answers by AMP instead |
| `409` on resolve | Already resolved, or agent in another closed team | Read the `error` text |
| AMP delivery failure | Agent offline | Retry 3x with 10s intervals |
| Manager unresponsive | Approval pending | Escalate after 60 min (urgent: 10 min); do not transfer |

## Examples

**Input:** Transfer agent `libs-svg-renderer` from team `libs-svg` to team `apps-editor`

```bash
aimaestro-governance.sh transfer create --agent <agent-uuid> \
  --from-team <libs-svg-uuid> --to-team <apps-editor-uuid> --note "Needed for the editor release"
```

**Expected result:** `{"success": true, "request": {"id": "<uuid>", "status": "pending", …}}`

## Resources

---

**Version:** 1.0.0
**Last Updated:** 2026-02-27
