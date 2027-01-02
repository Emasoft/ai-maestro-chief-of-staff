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
  - [Step 2: Send Reminder at 60 Seconds](#step-2-send-reminder-at-60-seconds)
  - [Step 3: Send Urgent Notification at 90 Seconds](#step-3-send-urgent-notification-at-90-seconds)
  - [Step 4: Handle Timeout at 120 Seconds](#step-4-handle-timeout-at-120-seconds)
- [Example](#example)
- [Escalation Timeline](#escalation-timeline)
- [Default Timeout Actions](#default-timeout-actions)
- [Autonomous Mode](#autonomous-mode)
- [Error Handling](#error-handling)
- [Notes](#notes)

## Purpose

Handle situations where approval requests do not receive timely responses, including sending reminders, escalating urgency, and making proceed/abort decisions.

## When to Use

- When approval request has been pending for >60 seconds
- When urgent escalation needed at >90 seconds
- When maximum timeout (120 seconds) reached
- When operating in autonomous mode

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

### Step 2: Send Reminder at 60 Seconds

If the request age is between 60 and 90 seconds, and no reminder has been sent yet:

Via the `amp-send` CLI: `amp-send <recipient> "<subject>" "<message>" [--type T] [--priority P]`:
- **Recipient**: `amama-assistant-manager`
- **Subject**: `[REMINDER] Approval pending: [REQUEST_ID]`
- **Priority**: `high`
- **Content**: type `approval-reminder`, message: "Approval request pending for 60+ seconds. Please respond." Include `request_id`, `original_operation` (from the pending record), `target` (from the pending record).

Then update the tracking file to mark `reminder_sent` as true for this request.

### Step 3: Send Urgent Notification at 90 Seconds

If the request age is between 90 and 120 seconds, and no urgent notification has been sent yet:

Via the `amp-send` CLI:
- **Recipient**: `amama-assistant-manager`
- **Subject**: `[URGENT] Approval timeout imminent: [REQUEST_ID]`
- **Priority**: `urgent`
- **Content**: type `approval-urgent`, message: "URGENT: Approval will timeout in 30 seconds. Respond immediately or operation will be aborted." Include `request_id`, `timeout_at` (the calculated timeout timestamp).

Then update the tracking file to mark `urgent_sent` as true for this request.

### Step 4: Handle Timeout at 120 Seconds

If the request age reaches 120 seconds or more:

**Determine default action based on operation type:**

| Operation | Default Action | Rationale |
|-----------|----------------|-----------|
| spawn | proceed | Creates resource, easily terminated if wrong |
| wake | proceed | Resumes existing resource |
| terminate | abort | Destructive, prefer manual approval |
| hibernate | abort | Affects running agent |
| plugin_install | abort | Could introduce security risks |

**Execute the timeout action:**

1. Update the tracking file status to `timeout_proceed` or `timeout_abort`
2. Write an audit log entry to `docs_dev/audit/amcos-approvals-[DATE].yaml` with: timestamp, operation, target, request_id, decision, decided_by: "timeout", escalation_count: 2
3. Via the `amp-send` CLI, notify AMAMA:
   - **Recipient**: `amama-assistant-manager`
   - **Subject**: `[TIMEOUT] Approval auto-[proceed/abort]: [REQUEST_ID]`
   - **Priority**: `high`
   - **Content**: type `approval-timeout`, message: "Approval request timed out after 120 seconds. Action: [proceed/abort]." Include `request_id`, `operation`, `target`, `action_taken`.
4. If action is "proceed", execute the operation. If action is "abort", clean up any partial state.

## Example

**Scenario:** Approval request for spawning `implementer-2` times out.

- Request ID: `abc-123`
- Operation: `spawn`
- Target: `implementer-2`
- Default action for spawn: `proceed`

At 60 seconds: via the `amp-send` CLI, send a reminder to `amama-assistant-manager` with subject "[REMINDER] Approval pending: abc-123", priority `high`.

At 90 seconds: via the `amp-send` CLI, send an urgent notice to `amama-assistant-manager` with subject "[URGENT] Approval timeout imminent: abc-123", priority `urgent`.

At 120 seconds: Log timeout to audit trail, then via the `amp-send` CLI, send timeout notification to `amama-assistant-manager` with subject "[TIMEOUT] Approval auto-proceed: abc-123". Then proceed with spawning `implementer-2`.

## Escalation Timeline

| Time | Event | Action |
|------|-------|--------|
| 0s | Request submitted | Wait for response |
| 60s | Reminder threshold | Send reminder to AMAMA |
| 90s | Urgent threshold | Send urgent notification |
| 120s | Timeout | Auto-proceed or auto-abort |

## Default Timeout Actions

| Operation | Default Action | Rationale |
|-----------|----------------|-----------|
| spawn | proceed | Creates resource, easily terminated if wrong |
| wake | proceed | Resumes existing resource |
| terminate | abort | Destructive, prefer manual approval |
| hibernate | abort | Affects running agent |
| plugin_install | abort | Could introduce security risks |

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
| Messaging unavailable | Service unavailable | Log locally, retry later |
| Multiple timeouts racing | Concurrent requests | Process sequentially |

## Notes

- Always log timeout decisions to audit trail
- Prefer abort for destructive operations
- Document autonomous mode usage
- Review timeout decisions in regular audits
