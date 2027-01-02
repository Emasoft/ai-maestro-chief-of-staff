---
operation: op-handle-approval-timeout
parent-skill: amcos-permission-management
---

# Operation: Handle Approval Timeout

## Contents

- [Purpose](#purpose)
- [When to Use](#when-to-use)
- [Prerequisites](#prerequisites)
- [Procedure](#procedure)
  - [Step 1: Check Request Age](#step-1-check-request-age)
  - [Step 2: Escalate Once](#step-2-escalate-once)
  - [Step 3: Leave the Request Pending](#step-3-leave-the-request-pending)
- [Example](#example)
- [Autonomous Mode](#autonomous-mode)
- [Error Handling](#error-handling)
- [Notes](#notes)

## Purpose

Handle an approval request that the MANAGER has not answered. **No answer is not an approval**: the operation does not happen until the MANAGER says yes. The full rule is in [approval-escalation.md](approval-escalation.md).

## When to Use

- A normal request has been pending for 60 minutes
- An urgent request, which stops the team's work, has been pending for 10 minutes

## Prerequisites

- Pending approval request with known request ID
- The `amp-send`/`amp-inbox`/`amp-reply` CLIs are available
- The `aimaestro-governance.sh` CLI on PATH (the frozen wrapper over the governance API)
- Audit log at `docs_dev/audit/`

## Procedure

### Step 1: Check Request Age

Same host: take `created_at` of the request from `amcos_approval_manager.py status --id "$REQUEST_ID"`. Another host: list the server's pending requests and pick out `REQUEST_ID`. Calculate the elapsed time since its `createdAt` timestamp.

```bash
# Use the frozen aimaestro-governance.sh CLI (never call the API directly)
aimaestro-governance.sh requests --status pending \
  | jq --arg id "$REQUEST_ID" '.[] | select(.id == $id) | {id, createdAt, status}'
```

### Step 2: Escalate Once

If the request is older than 60 minutes (urgent: 10 minutes) and you have not escalated it yet, send via the `amp-send` CLI:
- **Recipient**: the `manager` that `create` returned
- **Subject**: `[ESCALATION] Approval still pending: [REQUEST_ID]`
- **Type**: `request`
- **Priority**: `urgent`
- **Message**: "Request [REQUEST_ID] ([operation] [target]) has waited [minutes] minutes. It will not be done without your answer. Please approve it, reject it, or ask the user."

If the message cannot be sent, or the MANAGER is not running, report the waiting request up the chain to the MAESTRO.

### Step 3: Leave the Request Pending

1. Do not perform the operation, and do not record a rejection: a late answer still counts
2. Write an entry to `docs_dev/audit/amcos-escalations-[DATE].yaml` with: timestamp, request_id, action: "escalated", waited_minutes, operation_executed: false
3. Go on with work that does not depend on the answer. Look in `amp-inbox` between tasks; do not poll in a loop
4. Note the time of the escalation as in step 5 of [op-track-pending-approvals.md](op-track-pending-approvals.md), and escalate again at most once per further waiting time

## Example

**Scenario:** The request to spawn `implementer-2` has no answer.

- Request ID: `GR-20250202100000-a0000008`, submitted at 10:00, normal priority
- 11:00: send one escalation to the MANAGER. `implementer-2` is not spawned
- 11:20: the MANAGER answers "approved". Record it with `respond`, then spawn `implementer-2`

## Autonomous Mode

When operating under autonomous directive, skip the approval wait entirely. After executing the operation, via the `amp-send` CLI, notify AMAMA:
- **Recipient**: `amama-assistant-manager`
- **Subject**: `[AUTONOMOUS] Executed: [operation] [target]`
- **Priority**: `normal`
- **Content**: type `autonomous-notification`, message: "Operating in autonomous mode. [Operation] [target] for [reason]." Include `operation`, `target`, `executed_at` (ISO timestamp).

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| Time calculation fails | Date format issues | Use consistent ISO-8601 format |
| Audit write fails | Permission or path | Ensure docs_dev/audit/ exists |
| Messaging unavailable | Service unavailable | Log locally, report to the MAESTRO, retry later |
| Several requests wait | Concurrent requests | Each has its own waiting time |

## Notes

- Log every escalation to the audit trail
- Document autonomous mode usage
