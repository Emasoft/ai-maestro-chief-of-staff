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

- `scripts/amcos_approval_manager.py`, which asks the MANAGER and keeps a record of every request
- The `aimaestro-governance.sh` CLI on PATH, for requests about an agent on another host
- The `amp-send` and `amp-inbox` CLIs, and `jq`

## Procedure

> A same-host request (spawn, hibernate, plugin install, …) goes to the MANAGER by AMP. The server holds only
> requests for an agent on **another host**. `amcos_approval_manager.py list` shows both kinds together. It prints
> its JSON on one line and two lines for people after it, so `grep '^{'` comes before `jq`.

### Step 1: Verify Governance Access

```bash
# hasManager must be true: without a MANAGER nobody can answer
aimaestro-governance.sh status
```

### Step 2: Register New Request

Always file with `create`: it asks the MANAGER, makes the request id and keeps the record the other steps need.

```bash
# Same host
uv run python scripts/amcos_approval_manager.py create --type spawn --agent "$AGENT_NAME" --reason "$REASON"

# Another host: the type is add-to-team, remove-from-team, assign-cos, remove-cos, transfer-agent or configure-agent
uv run python scripts/amcos_approval_manager.py create --type "$TYPE" --agent "$AGENT_NAME" --reason "$REASON" \
  --target-host "$TARGET_HOST" --payload-json "{\"agentId\": \"$AGENT_UUID\"}"
```

### Step 3: Check Pending Requests Status

```bash
uv run python scripts/amcos_approval_manager.py list --status pending | grep '^{' \
  | jq '.requests[] | {request_id, operation_type, agent_name, created_at}'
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

No answer is not an approval, so none of these requests is executed. Each is escalated once per waiting time: 60 minutes, or 10 when urgent. The rule and the message are in [approval-escalation.md](approval-escalation.md).

This lists the requests that are due, for this host and for others. It leaves out those you escalated less than one waiting time ago:

```bash
WAIT=3600    # seconds. Run it again with 600 and take only the urgent requests from that list
NOTES="$CLAUDE_PROJECT_DIR/docs_dev/state/amcos-escalated.json"    # {"<request_id>": <time of your last escalation>}
mkdir -p "$(dirname "$NOTES")"; [ -s "$NOTES" ] || echo '{}' > "$NOTES"

uv run python scripts/amcos_approval_manager.py list --status pending | grep '^{' \
  | jq -r --argjson now "$(date -u +%s)" --argjson wait "$WAIT" --slurpfile notes "$NOTES" '
      .requests[] | select(.created_at)
      | (.created_at | sub("(\\.[0-9]+)?(Z|\\+00:00)$"; "Z") | fromdateiso8601) as $created
      | select(([$created, ($notes[0][.request_id] // 0)] | max) + $wait <= $now)
      | .request_id'
```

After you sent the escalation for a request, note it. Without this note the request is listed again at the next look:

```bash
REQUEST_ID="$1"
NOTES="$CLAUDE_PROJECT_DIR/docs_dev/state/amcos-escalated.json"
jq --arg id "$REQUEST_ID" --argjson now "$(date -u +%s)" '.[$id] = $now' "$NOTES" > "$NOTES.new" && mv "$NOTES.new" "$NOTES"
```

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
echo "=== Pending Approvals ==="
uv run python scripts/amcos_approval_manager.py list --status pending | grep '^{' \
  | jq -r '.requests | group_by(.operation_type)[] | "\(.[0].operation_type): \(length) pending"'

echo "=== Last Decisions ==="
uv run python scripts/amcos_approval_manager.py list --status all | grep '^{' \
  | jq -r '[.requests[] | select(.decided_at)] | sort_by(.decided_at) | reverse | .[:5][] | "\(.operation_type) \(.agent_name): \(.status)"'
```

## Example

**Scenario:** Two requests wait, one to spawn an agent on this host and one to configure an agent on another host.

- 10:00: both are filed with `create`
- 11:05: step 5 lists both. Send one escalation for each to the MANAGER and note each
- 11:10: step 5 lists nothing, because both were just escalated
- 11:20: the MANAGER approves the spawn. Record it (step 6), then spawn the agent
- 12:05: step 5 lists the other request again

## Tracking State Schema

- The requests: kept by the script in `.claude/approvals/`. Do not edit these files
- Your escalations: `docs_dev/state/amcos-escalated.json`, one entry per request

```json
{"GR-20250202110000-a0000001": 1738494300}
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| CLI prints `Error: request … failed (network)` | AI Maestro not running | Start AI Maestro service, retry |
| JSON parse error on CLI output | Malformed response | Check AI Maestro logs for errors |
| CLI prints `Error: HTTP 404` | Already resolved or never registered | Re-run `aimaestro-governance.sh requests` and look for the id to confirm |
| `respond` fails for another host | You filed the request, so you cannot approve it | Wait for the managers there |

## Notes

- Use request IDs consistently across all operations
- Never close a pending entry because it is old: a late answer still counts. Withdraw it only when the operation is no longer needed
