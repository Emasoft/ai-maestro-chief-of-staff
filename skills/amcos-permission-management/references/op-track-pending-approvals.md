---
name: op-track-pending-approvals
description: Operation procedure for tracking multiple pending approval requests.
---

# Operation: Track Pending Approvals

## Contents

- [Purpose](#purpose)
- [When to Use](#when-to-use)
- [Prerequisites](#prerequisites)
- [Procedure](#procedure)
  - [Step 1: Verify Governance Access](#step-1-verify-governance-access)
  - [Step 2: Register New Request](#step-2-register-new-request)
  - [Step 3: Check Pending Requests Status](#step-3-check-pending-requests-status)
  - [Step 4: Look for Answers](#step-4-look-for-answers)
  - [Step 5: Find Requests to Escalate](#step-5-find-requests-to-escalate)
  - [Step 6: Record the Answer](#step-6-record-the-answer)
  - [Step 7: Generate Status Report](#step-7-generate-status-report)
- [Example](#example)
- [Tracking State Schema](#tracking-state-schema)
- [Error Handling](#error-handling)
- [Notes](#notes)

## Purpose

Maintain tracking of all outstanding approval requests to manage multiple concurrent operations and ensure timely responses.

## When to Use

- When managing multiple approval requests simultaneously
- When checking status of pending operations
- When generating status reports
- When handling escalation timing

## Prerequisites

- The `aimaestro-governance.sh` CLI on PATH (the frozen wrapper over the governance API)
- Request IDs from submitted approval requests
- AI Maestro for checking responses

## Procedure

> The server holds only requests for an agent on **another host**. A same-host request (spawn, hibernate,
> plugin install, …) goes to the MANAGER by AMP: see it with `amcos_approval_manager.py list --status pending`
> and look for the answer in `amp-inbox`.

### Step 1: Verify Governance Access

```bash
# Use the frozen aimaestro-governance.sh CLI (never call the API directly)
# Listing pending requests confirms governance is reachable
aimaestro-governance.sh requests --status pending
```

### Step 2: Register New Request

When submitting a new approval request:

```bash
TYPE="$1"            # add-to-team, remove-from-team, assign-cos, remove-cos, transfer-agent or configure-agent
TARGET_HOST="$2"     # target host id (never this host: the server refuses it)
AGENT="$3"           # subject agent UUID

# Use the frozen aimaestro-governance.sh CLI (never call the API directly; auth via AID — R28, no password)
aimaestro-governance.sh request \
  --type "$TYPE" \
  --target-host "$TARGET_HOST" \
  --role "chief-of-staff" \
  --agent "$AGENT"
```

### Step 3: Check Pending Requests Status

```bash
# Use the frozen aimaestro-governance.sh CLI (never call the API directly)
# List all pending requests
aimaestro-governance.sh requests --status pending | jq '.[] | {
  id: .id,
  type: .type,
  agent: .payload.agentId,
  createdAt: .createdAt
}'
```

### Step 4: Look for Answers

Do this between tasks and at each idle sweep, not in a loop.

```bash
# Same host: the open requests. Then look in amp-inbox for a message from the MANAGER that names a request_id
uv run python scripts/amcos_approval_manager.py list --status pending

# Another host: the managers decide on the server, so read the result there
aimaestro-governance.sh requests --status executed
aimaestro-governance.sh requests --status rejected
```

### Step 5: Find Requests to Escalate

No answer is not an approval, so none of these requests is executed. Each is escalated once per waiting time: 60 minutes, or 10 when urgent. The rule is in [approval-escalation.md](approval-escalation.md).

```bash
# Use the frozen aimaestro-governance.sh CLI (never call the API directly)
# createdAt has fractional seconds, which fromdateiso8601 refuses, so they are cut first.
aimaestro-governance.sh requests --status pending > /tmp/amcos-pending.json

NOW=$(date -u +%s)
WAITED_60_MIN=$(jq -r --argjson now "$NOW" \
  '.[] | select(((.createdAt | sub("\\.[0-9]+Z$"; "Z") | fromdateiso8601) + 3600) <= $now) | .id' \
  /tmp/amcos-pending.json)
WAITED_10_MIN=$(jq -r --argjson now "$NOW" \
  '.[] | select(((.createdAt | sub("\\.[0-9]+Z$"; "Z") | fromdateiso8601) + 600) <= $now) | .id' \
  /tmp/amcos-pending.json)

# Ids you escalated within the last waiting time, one per line: last_escalated_at in your tracking record
JUST_ESCALATED=""

echo "Escalate:"
echo "$WAITED_60_MIN" | grep -vxF -e "$JUST_ESCALATED"
echo "Escalate if urgent:"
echo "$WAITED_10_MIN" | grep -vxF -e "$JUST_ESCALATED"
```

A same-host request is not on the server: take its `created_at` from `amcos_approval_manager.py list --status pending`.

### Step 6: Record the Answer

Same host: record what the MANAGER answered.

```bash
REQUEST_ID="$1"
DECISION="$2"        # approved | rejected

uv run python scripts/amcos_approval_manager.py respond --id "$REQUEST_ID" \
  --decision "$DECISION" --decided-by manager --comment "<the MANAGER's answer>"
```

Another host: record nothing. The managers approve on the server themselves, and it refuses an approval from the agent that filed the request. `amcos_approval_manager.py status --id "$REQUEST_ID"` shows the server's state.

### Step 7: Generate Status Report

```bash
# Use the frozen aimaestro-governance.sh CLI (never call the API directly)
# Count pending by type
echo "=== Pending Approvals Status ==="
aimaestro-governance.sh requests --status pending | jq -r 'group_by(.type) | map({
  type: .[0].type,
  count: length
}) | .[] | "\(.type): \(.count) pending"'

# Recently executed requests (there is no status "approved")
echo "=== Recent Resolutions ==="
aimaestro-governance.sh requests --status executed \
  | jq -r 'sort_by(.updatedAt) | reverse | .[:5][] | "\(.type) \(.payload.agentId): \(.status)"'
```

## Example

**Scenario:** Track two pending approvals, one to add an agent to a team and one to configure an agent.

```bash
# Use the frozen aimaestro-governance.sh CLI (never call the API directly)

# Current state after multiple requests
aimaestro-governance.sh requests --status pending
# Returns JSON array of pending requests:
# [
#   {"id": "abc-123", "type": "add-to-team", "payload": {"agentId": "<agent-uuid>"}, "createdAt": "2025-02-05T10:00:00.000Z", "status": "pending"},
#   {"id": "def-456", "type": "configure-agent", "payload": {"agentId": "<agent-uuid>"}, "createdAt": "2025-02-05T10:01:00.000Z", "status": "pending"}
# ]

# Check for requests to escalate (older than 60 minutes) — filter client-side on createdAt
aimaestro-governance.sh requests --status pending \
  | jq --argjson now "$(date -u +%s)" \
      '.[] | select(((.createdAt | sub("\\.[0-9]+Z$"; "Z") | fromdateiso8601) + 3600) <= $now) | {id, type}'
```

## Tracking State Schema

This is the local tracking record, not the server's `GovernanceRequest`.

```json
{
  "pending": {
    "<request_id>": {
      "operation": "spawn|terminate|hibernate|wake|plugin_install",
      "target": "agent_name or plugin_name",
      "requested_at": "ISO-8601",
      "status": "pending|approved|rejected|modified",
      "last_escalated_at": "ISO-8601 or null"
    }
  },
  "resolved": [
    {
      "operation": "spawn",
      "target": "implementer-1",
      "requested_at": "ISO-8601",
      "decision": "approved",
      "decided_at": "ISO-8601",
      "decided_by": "eama"
    }
  ]
}
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| CLI prints `Error: request … failed (network)` | AI Maestro not running | Start AI Maestro service, retry |
| JSON parse error on CLI output | Malformed response | Check AI Maestro logs for errors |
| CLI prints `Error: HTTP 404` | Already resolved or never registered | Re-run `aimaestro-governance.sh requests` and look for the id to confirm |
| `respond` fails for another host | You filed the request, so you cannot approve it | Wait for the managers there |

## Notes

- Keep resolved list bounded (e.g., last 100 entries)
- Archive old resolved entries to audit log
- Use request IDs consistently across all operations
- Never close a pending entry because it is old: a late answer still counts. Withdraw it only when the operation is no longer needed
