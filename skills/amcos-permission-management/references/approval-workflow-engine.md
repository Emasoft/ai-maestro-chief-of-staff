# Approval Workflow Engine

## Table of Contents

- [1. Submitting an approval request for an operation](#1-submitting-an-approval-request-for-an-operation)
  - [1.1 Approval request template and required fields](#11-approval-request-template-and-required-fields)
  - [1.2 Generating unique request IDs](#12-generating-unique-request-ids)
  - [1.3 When to escalate](#13-when-to-escalate)
  - [1.4 Checking autonomous mode before requesting](#14-checking-autonomous-mode-before-requesting)
  - [1.5 Validating request completeness](#15-validating-request-completeness)
- [2. Understanding approval types and their policies](#2-understanding-approval-types-and-their-policies)
  - [2.1 Complete list of approval types](#21-complete-list-of-approval-types)
  - [2.2 Waiting times](#22-waiting-times)
  - [2.3 What happens without an answer](#23-what-happens-without-an-answer)
- [3. Tracking approval request status lifecycle](#3-tracking-approval-request-status-lifecycle)
  - [3.1 Status definitions and transitions](#31-status-definitions-and-transitions)
  - [3.2 Pending approvals request structure](#32-pending-approvals-request-structure)
  - [3.3 When a request is decided](#33-when-a-request-is-decided)
- [4. Forwarding requests to manager via AMAMA](#4-forwarding-requests-to-manager-via-amama)
  - [4.1 AI Maestro message format for approval requests](#41-ai-maestro-message-format-for-approval-requests)
  - [4.2 Setting priority levels](#42-setting-priority-levels)
  - [4.3 Formatting human-readable request summaries](#43-formatting-human-readable-request-summaries)
- [5. Escalating a request without an answer](#5-escalating-a-request-without-an-answer)
  - [5.1 Escalation timeline](#51-escalation-timeline)
  - [5.2 Sending the escalation message](#52-sending-the-escalation-message)
  - [5.3 Tracking escalations](#53-tracking-escalations)
- [6. Keeping or withdrawing a waiting request](#6-keeping-or-withdrawing-a-waiting-request)
  - [6.1 The request stays pending](#61-the-request-stays-pending)
  - [6.2 Withdrawing a request](#62-withdrawing-a-request)
- [7. Receiving and processing approval decisions](#7-receiving-and-processing-approval-decisions)
  - [7.1 Decision message format from AMAMA](#71-decision-message-format-from-amama)
  - [7.2 Validating decision matches pending request](#72-validating-decision-matches-pending-request)
  - [7.3 Decision types: approved, rejected, revision_needed](#73-decision-types-approved-rejected-revision_needed)
  - [7.4 Updating status and logging decision](#74-updating-status-and-logging-decision)
- [8. Executing approved operations](#8-executing-approved-operations)
  - [8.1 Transitioning status to executing](#81-transitioning-status-to-executing)
  - [8.2 Delegating execution to appropriate AMCOS agent](#82-delegating-execution-to-appropriate-amcos-agent)
  - [8.3 Monitoring execution progress](#83-monitoring-execution-progress)
  - [8.4 Handling execution success](#84-handling-execution-success)
  - [8.5 Handling execution failure](#85-handling-execution-failure)
- [9. Executing rollback procedures after failures](#9-executing-rollback-procedures-after-failures)
  - [9.1 Initiating rollback from request rollback_plan](#91-initiating-rollback-from-request-rollback_plan)
  - [9.2 Automated vs manual rollback steps](#92-automated-vs-manual-rollback-steps)
  - [9.3 Logging rollback progress](#93-logging-rollback-progress)
  - [9.4 Escalating rollback failures immediately](#94-escalating-rollback-failures-immediately)
- [10. Using autonomous mode for pre-approved operations](#10-using-autonomous-mode-for-pre-approved-operations)
  - [10.1 Autonomous mode configuration structure](#101-autonomous-mode-configuration-structure)
  - [10.2 Per-operation permission rules](#102-per-operation-permission-rules)
  - [10.3 Rate limiting (max per hour counters)](#103-rate-limiting-max-per-hour-counters)
  - [10.4 Checking and incrementing counters](#104-checking-and-incrementing-counters)
  - [10.5 Autonomous mode grant and revocation](#105-autonomous-mode-grant-and-revocation)
- [11. Maintaining audit trail logs](#11-maintaining-audit-trail-logs)
  - [11.1 Log entry format and event types](#111-log-entry-format-and-event-types)
  - [11.2 Recording submissions, decisions, executions, rollbacks](#112-recording-submissions-decisions-executions-rollbacks)
  - [11.3 Audit trail file location and structure](#113-audit-trail-file-location-and-structure)
- [12. Handling error conditions](#12-handling-error-conditions)
  - [12.1 Invalid request format errors](#121-invalid-request-format-errors)
  - [12.2 Missing rollback plan errors](#122-missing-rollback-plan-errors)
  - [12.3 AMAMA unreachable retry logic](#123-amama-unreachable-retry-logic)
  - [12.4 Duplicate request ID handling](#124-duplicate-request-id-handling)

---

Complete reference for the AMCOS approval workflow system, covering request submission, decision processing, timeout handling, and escalation procedures.

## Contents (Use-Case-Oriented)

- [1. Submitting an approval request for an operation](#1-submitting-an-approval-request-for-an-operation)
  - [1.1 Approval request template and required fields](#11-approval-request-template-and-required-fields)
  - [1.2 Generating unique request IDs](#12-generating-unique-request-ids)
  - [1.3 When to escalate](#13-when-to-escalate)
  - [1.4 Checking autonomous mode before requesting](#14-checking-autonomous-mode-before-requesting)
  - [1.5 Validating request completeness](#15-validating-request-completeness)
- [2. Understanding approval types and their policies](#2-understanding-approval-types-and-their-policies)
  - [2.1 Complete list of approval types](#21-complete-list-of-approval-types)
  - [2.2 Waiting times](#22-waiting-times)
  - [2.3 What happens without an answer](#23-what-happens-without-an-answer)
- [3. Tracking approval request status lifecycle](#3-tracking-approval-request-status-lifecycle)
  - [3.1 Status definitions and transitions](#31-status-definitions-and-transitions)
  - [3.2 Pending approvals file structure](#32-pending-approvals-file-structure)
  - [3.3 When a request is decided](#33-when-a-request-is-decided)
- [4. Forwarding requests to manager via AMAMA](#4-forwarding-requests-to-manager-via-amama)
  - [4.1 AI Maestro message format for approval requests](#41-ai-maestro-message-format-for-approval-requests)
  - [4.2 Setting priority levels](#42-setting-priority-levels)
  - [4.3 Formatting human-readable request summaries](#43-formatting-human-readable-request-summaries)
- [5. Escalating a request without an answer](#5-escalating-a-request-without-an-answer)
  - [5.1 Escalation timeline](#51-escalation-timeline)
  - [5.2 Sending the escalation message](#52-sending-the-escalation-message)
  - [5.3 Tracking escalations](#53-tracking-escalations)
- [6. Keeping or withdrawing a waiting request](#6-keeping-or-withdrawing-a-waiting-request)
  - [6.1 The request stays pending](#61-the-request-stays-pending)
  - [6.2 Withdrawing a request](#62-withdrawing-a-request)
- [7. Receiving and processing approval decisions](#7-receiving-and-processing-approval-decisions)
  - [7.1 Decision message format from AMAMA](#71-decision-message-format-from-amama)
  - [7.2 Validating decision matches pending request](#72-validating-decision-matches-pending-request)
  - [7.3 Decision types: approved, rejected, revision_needed](#73-decision-types-approved-rejected-revision_needed)
  - [7.4 Updating status and logging decision](#74-updating-status-and-logging-decision)
- [8. Executing approved operations](#8-executing-approved-operations)
  - [8.1 Transitioning status to executing](#81-transitioning-status-to-executing)
  - [8.2 Delegating execution to appropriate AMCOS agent](#82-delegating-execution-to-appropriate-amcos-agent)
  - [8.3 Monitoring execution progress](#83-monitoring-execution-progress)
  - [8.4 Handling execution success](#84-handling-execution-success)
  - [8.5 Handling execution failure](#85-handling-execution-failure)
- [9. Executing rollback procedures after failures](#9-executing-rollback-procedures-after-failures)
  - [9.1 Initiating rollback from request rollback_plan](#91-initiating-rollback-from-request-rollback_plan)
  - [9.2 Automated vs manual rollback steps](#92-automated-vs-manual-rollback-steps)
  - [9.3 Logging rollback progress](#93-logging-rollback-progress)
  - [9.4 Escalating rollback failures immediately](#94-escalating-rollback-failures-immediately)
- [10. Using autonomous mode for pre-approved operations](#10-using-autonomous-mode-for-pre-approved-operations)
  - [10.1 Autonomous mode configuration structure](#101-autonomous-mode-configuration-structure)
  - [10.2 Per-operation permission rules](#102-per-operation-permission-rules)
  - [10.3 Rate limiting (max per hour counters)](#103-rate-limiting-max-per-hour-counters)
  - [10.4 Checking and incrementing counters](#104-checking-and-incrementing-counters)
  - [10.5 Autonomous mode grant and revocation](#105-autonomous-mode-grant-and-revocation)
- [11. Maintaining audit trail logs](#11-maintaining-audit-trail-logs)
  - [11.1 Log entry format and event types](#111-log-entry-format-and-event-types)
  - [11.2 Recording submissions, decisions, executions, rollbacks](#112-recording-submissions-decisions-executions-rollbacks)
  - [11.3 Audit trail file location and structure](#113-audit-trail-file-location-and-structure)
- [12. Handling error conditions](#12-handling-error-conditions)
  - [12.1 Invalid request format errors](#121-invalid-request-format-errors)
  - [12.2 Missing rollback plan errors](#122-missing-rollback-plan-errors)
  - [12.3 AMAMA unreachable retry logic](#123-amama-unreachable-retry-logic)
  - [12.4 Duplicate request ID handling](#124-duplicate-request-id-handling)

---

## 1. Submitting an approval request for an operation

### 1.1 Approval request template and required fields

All approval requests MUST follow this exact JSON structure:

```json
{
  "request_id": "GR-<timestamp>-<random>",
  "type": "<approval_type>",
  "requester": "<agent_session_name>",
  "operation": {
    "action": "<action_description>",
    "target": "<target_resource>",
    "parameters": {}
  },
  "justification": "<why_this_operation_is_needed>",
  "impact": {
    "scope": "local|project|global",
    "affected_agents": ["<agent1>", "<agent2>"],
    "affected_resources": ["<resource1>", "<resource2>"],
    "risk_level": "low|medium|high|critical"
  },
  "rollback_plan": {
    "steps": ["<step1>", "<step2>"],
    "automated": true|false,
    "estimated_time_seconds": <number>
  },
  "priority": "normal|high|urgent",
  "submitted_at": "<ISO_timestamp>",
  "escalate_at": "<ISO_timestamp>",
  "status": "pending|approved|rejected|revision_needed|executing|completed|failed|rolled_back"
}
```

**Required fields** (request rejected if missing):
- `request_id` (unique identifier)
- `type` (valid approval type code)
- `requester` (requesting agent session name)
- `operation` (complete operation details)
- `justification` (why operation is needed)
- `impact` (scope, affected resources, risk level)
- `rollback_plan` (MANDATORY - cannot be empty)
- `priority` (normal/high/urgent)
- `submitted_at` (ISO timestamp)
- `escalate_at` (ISO timestamp)
- `status` (initial: "pending")

### 1.2 Generating unique request IDs

`amcos_approval_manager.py create` makes the id (`GR-<timestamp>-<random>`) and returns it as `request_id`. Do not make
one yourself: the MANAGER would answer an id that no record has.

### 1.3 When to escalate

60 minutes after submission, or 10 minutes for an urgent request. The rule is in [approval-escalation.md](approval-escalation.md).

```bash
# macOS
escalate_at=$(date -u -v+60M +"%Y-%m-%dT%H:%M:%SZ")

# Linux
escalate_at=$(date -u -d "+60 minutes" +"%Y-%m-%dT%H:%M:%SZ")
```

### 1.4 Checking autonomous mode before requesting

Before submitting an approval request, check if autonomous mode allows direct execution:

```bash
autonomous_file="$CLAUDE_PROJECT_DIR/thoughts/shared/autonomous-mode.json"

if [[ -f "$autonomous_file" ]]; then
  enabled=$(jq -r '.enabled' "$autonomous_file")
  operation_type="agent_spawn"  # Replace with actual type
  allowed=$(jq -r ".permissions.${operation_type}.allowed" "$autonomous_file")
  max=$(jq -r ".permissions.${operation_type}.max_per_hour" "$autonomous_file")
  current=$(jq -r ".permissions.${operation_type}.current_hour_count" "$autonomous_file")

  if [[ "$enabled" == "true" && "$allowed" == "true" && "$current" -lt "$max" ]]; then
    # Execute autonomously, increment counter, log to audit trail
    echo "Autonomous execution allowed"
  else
    # Submit approval request
    echo "Approval required"
  fi
fi
```

### 1.5 Validating request completeness

Before submission, validate:

1. **All required fields present** - check each field exists
2. **Rollback plan not empty** - `rollback_plan.steps` array has at least 1 step
3. **Valid approval type** - type matches one of the defined approval types
4. **Valid priority** - one of: normal, high, urgent
5. **Valid risk level** - one of: low, medium, high, critical
6. **Valid scope** - one of: local, project, global

**If validation fails**: Return error to requester immediately, do NOT submit to manager.

---

## 2. Understanding approval types and their policies

### 2.1 Complete list of approval types

| Type | Code | Description |
|------|------|-------------|
| Agent Spawn | `agent_spawn` | Creating new Claude Code agent instances |
| Agent Terminate | `agent_terminate` | Terminating existing agents |
| Agent Replace | `agent_replace` | Replacing failed agents with new ones |
| Plugin Install | `plugin_install` | Installing plugins or skills on agents |
| Critical Operation | `critical_operation` | Any operation marked as critical (custom) |

### 2.2 Waiting times

All approval types wait 60 minutes before you escalate; an urgent request waits 10 minutes.

### 2.3 What happens without an answer

**No answer is not an approval**, for every type. The operation does not happen, the request stays `pending`, and you escalate once (section 5).

---

## 3. Tracking approval request status lifecycle

### 3.1 Status definitions and transitions

These are the states you record in your own audit trail. The server knows only
`pending`, `local-approved`, `remote-approved`, `dual-approved`, `executed` and
`rejected`; use those with `aimaestro-governance.sh requests --status`.

```
pending --> approved --> executing --> completed
   |            |           |
   |            |           +--> failed --> rolled_back
   |            |
   |            +--> revision_needed --> pending
   |
   +--> rejected
```

| Status | Description |
|--------|-------------|
| `pending` | Awaiting manager decision (initial state). It stays pending until the MANAGER answers or you withdraw it |
| `approved` | Manager approved, ready for execution |
| `rejected` | Manager rejected with reason (terminal state) |
| `revision_needed` | Manager requested changes, returns to pending after revision |
| `executing` | Operation currently being executed |
| `completed` | Operation completed successfully (terminal state) |
| `failed` | Operation failed during execution |
| `rolled_back` | Rollback executed after failure (terminal state) |

**Terminal states**: rejected, completed, rolled_back (no further transitions)

### 3.2 Pending approvals request structure

**Source**: `amcos_approval_manager.py list --status pending`. It shows the requests the MANAGER was asked by AMP
(local records) and those for another host, which are on the server (`aimaestro-governance.sh requests --status pending`).

Each server request carries its `id`, `type` and `status`, among other fields. There is one
list: a decided request stays in it with its final status.

### 3.3 When a request is decided

Record the MANAGER's answer to a same-host request with `amcos_approval_manager.py respond`. When a
server request receives a decision, its `status` changes and it no longer appears under
`--status pending`; you do not move it yourself. To see all server requests with their status:

```bash
aimaestro-governance.sh requests
```

## 4. Forwarding requests to manager via AMAMA

### 4.1 AI Maestro message format for approval requests

Do not write this message yourself. One command sends it to the MANAGER and records the request:

```bash
uv run python scripts/amcos_approval_manager.py create --type <operation> --agent <target> \
  --risk <low|medium|high|critical> --reason "<summary, see 4.3>"
```

The result has `request_id`, `message_sent` and `manager` (the MANAGER's AMP name, used below). If `success` is
false, nobody was asked. For an agent on another host add `--target-host` and `--payload-json`; the MANAGER then
decides on the server, because the server does not accept an approval from the agent that filed the request.

### 4.2 Setting priority levels

`create` sends `high` for `--risk high` and `critical`, else `normal`. For reminders choose:

| Priority | When to Use |
|----------|-------------|
| `normal` | Standard operations, low/medium risk |
| `high` | Operations affecting multiple agents or resources |
| `urgent` | Critical operations and escalations |

### 4.3 Formatting human-readable request summaries

The MANAGER sees your `--reason` in the message. Put these points in it:

```
Request to spawn agent worker-dev-auth-001 for auth module development.

Requester: amcos-lifecycle-manager
Risk: low
Scope: local
Affected agents: none
Rollback: Terminate agent, remove from registry

Justification: Team needs additional developer for auth module tasks.
```

**Structure**:
1. **One-line summary** of the operation
2. **Key details**: Requester, risk, scope, affected resources
3. **Rollback plan summary**
4. **Justification** (why this operation is needed)

---

## 5. Escalating a request without an answer

### 5.1 Escalation timeline

| Time Elapsed | Action |
|--------------|--------|
| 0 | Submit the request; go on with other work |
| 60 minutes (urgent: 10 minutes) | Send one escalation to the MANAGER |
| Each further waiting time | Escalate again, at most once |

### 5.2 Sending the escalation message

Send it via the `amp-send` CLI:
- **Recipient**: the `manager` that `create` returned
- **Subject**: `[ESCALATION] Approval still pending: [request_id]`
- **Type**: `request`
- **Priority**: `urgent`
- **Message**: "Request GR-xxx ([operation] [target]) has waited 60 minutes. It will not be done without your answer. Please approve it, reject it, or ask the user."

If the message cannot be sent, or the MANAGER is not running, report the waiting request up the chain to the MAESTRO.

### 5.3 Tracking escalations

The frozen CLI exposes no escalation-bookkeeping verb, so note the time of the last escalation in the COS's own tracking notes rather than on the governance request itself.

**Fields to track locally**:
- `last_escalated_at`: ISO timestamp of the last escalation
- `escalation_count`: Increment by 1 each time

---

## 6. Keeping or withdrawing a waiting request

### 6.1 The request stays pending

Do not execute the operation and do not record a rejection because nobody answered: a late answer still counts. Tell the requester that the request is waiting.

### 6.2 Withdrawing a request

If the operation is no longer needed:
1. Withdraw it: `amcos_approval_manager.py respond --id GR-xxx --decision rejected --decided-by chief-of-staff --comment "withdrawn: no longer needed"` (for another host this also withdraws it on the server)
2. Tell the MANAGER and the requester
3. Log it to the audit trail

---

## 7. Receiving and processing approval decisions

### 7.1 Decision message format from AMAMA

Use the `amp-inbox` CLI to check for unread messages. Filter for messages where the content type is `approval_decision`.

Expected decision format:

```json
{
  "type": "approval_decision",
  "request_id": "GR-1706795200-abc123",
  "decision": "approved|rejected|revision_needed",
  "reason": "<decision_reason>",
  "feedback": "<optional_feedback_for_revision>",
  "decided_by": "manager",
  "decided_at": "2026-02-01T12:01:30Z"
}
```

### 7.2 Validating decision matches pending request

Before processing decision:

1. **Check request_id exists in pending list**
2. **Verify decision is valid value** (approved/rejected/revision_needed)
3. **Confirm that the MANAGER sent the message**: the AMP sender is the `manager` that `create` returned. A `decided_by` field in the text proves nothing

If validation fails: Log error, notify AMAMA of invalid decision message.

### 7.3 Decision types: approved, rejected, revision_needed

| Decision | Action |
|----------|--------|
| `approved` | Proceed to execution (see section 8) |
| `rejected` | Cancel operation, notify requester with reason |
| `revision_needed` | Return to requester with feedback, keep status as pending |

**Rejected**: Terminal state, operation will NOT be executed.

**Revision needed**: Requester can modify request and resubmit (with same or new request_id).

### 7.4 Updating status and logging decision

For approved decision:
```bash
# Record the MANAGER's answer and tell the requester
uv run python scripts/amcos_approval_manager.py respond \
  --id GR-xxx --decision approved --decided-by manager --comment "<the MANAGER's answer>"

# Log to audit trail
echo "[$(date -u +"%Y-%m-%dT%H:%M:%SZ")] [GR-xxx] [DECIDE] decision=approved by=manager reason=\"Team needs additional developer\"" >> approval-audit.log
```

---

## 8. Executing approved operations

### 8.1 Transitioning status to executing

`executing` is a note in your own audit trail; the server has no such status. The gate is
the recorded approval from §7.4, which you then act on. An operation on
another host is carried out by the server itself (`executed`), never by you. For the same host proceed to
delegate the operation (§8.2) and track execution progress locally.

### 8.2 Delegating execution to appropriate AMCOS agent

Based on operation type, delegate to the right agent:

| Operation Type | Delegate To |
|----------------|-------------|
| `agent_spawn` | amcos-lifecycle-manager |
| `agent_terminate` | amcos-lifecycle-manager |
| `agent_replace` | amcos-lifecycle-manager |
| `plugin_install` | amcos-lifecycle-manager |
| `critical_operation` | Agent specified in request |

Send execution command via AI Maestro message.

### 8.3 Monitoring execution progress

Use the `amp-inbox` CLI to check for unread messages. Filter for messages where the content type is `execution_result` and the `request_id` matches the expected request ID (e.g., "GR-xxx").

Expected result format:

```json
{
  "type": "execution_result",
  "request_id": "GR-xxx",
  "result": "success|failure",
  "error": "<error_message_if_failed>",
  "duration_ms": 6000
}
```

### 8.4 Handling execution success

On success:

1. Record "completed" in the audit trail
2. Nothing to move: the request keeps its final status
3. Log completion to audit trail:
   ```
   [2026-02-01T12:00:52Z] [GR-xxx] [EXEC_DONE] result=success duration=6000ms
   ```
4. Notify requester:
   ```
   Request GR-xxx APPROVED and EXECUTED successfully.
   Operation completed in 6000ms.
   ```

### 8.5 Handling execution failure

On failure:

1. Record "failed" in the audit trail
2. Log failure to audit trail:
   ```
   [2026-02-01T13:00:10Z] [GR-xxx] [EXEC_DONE] result=failure duration=2000ms error="Directory already exists"
   ```
3. Initiate rollback (see section 9)

---

## 9. Executing rollback procedures after failures

### 9.1 Initiating rollback from request rollback_plan

When approved operation fails, retrieve rollback_plan from original request:

```json
{
  "rollback_plan": {
    "steps": [
      "Remove partial agent registration from AI Maestro",
      "Clean up any created tmux session",
      "Update registry to remove agent entry"
    ],
    "automated": true,
    "estimated_time_seconds": 10
  }
}
```

### 9.2 Automated vs manual rollback steps

**If `automated: true`**:
- Execute rollback steps programmatically
- Log each step execution

**If `automated: false`**:
- Notify requester with rollback steps
- Request manual execution
- Wait for confirmation

### 9.3 Logging rollback progress

Log rollback initiation:
```
[2026-02-01T13:00:11Z] [GR-xxx] [ROLLBACK_START] reason="Execution failed: Directory already exists"
```

Log each rollback step:
```
[2026-02-01T13:00:12Z] [GR-xxx] [ROLLBACK_STEP] step=1 action="Remove AI Maestro registration" result=success
[2026-02-01T13:00:13Z] [GR-xxx] [ROLLBACK_STEP] step=2 action="Clean up tmux session" result=success
```

Log rollback completion:
```
[2026-02-01T13:00:14Z] [GR-xxx] [ROLLBACK_DONE] result=success
```

### 9.4 Escalating rollback failures immediately

**If rollback fails**:

1. Record "failed" in the audit trail with `rollback_failed: true` flag
2. Log rollback failure:
   ```
   [2026-02-01T13:00:15Z] [GR-xxx] [ROLLBACK_DONE] result=failure error="Cannot remove tmux session: permission denied"
   ```
3. **ESCALATE IMMEDIATELY** to manager via AMAMA with URGENT priority:
   ```
   CRITICAL: Rollback FAILED for request GR-xxx

   Operation: <operation>
   Execution error: <execution_error>
   Rollback error: <rollback_error>

   MANUAL INTERVENTION REQUIRED
   ```

---

## 10. Using autonomous mode for pre-approved operations

### 10.1 Autonomous mode configuration structure

**Location**: `$CLAUDE_PROJECT_DIR/thoughts/shared/autonomous-mode.json`

```json
{
  "enabled": true,
  "granted_at": "2026-02-01T10:00:00Z",
  "granted_by": "manager",
  "expires_at": null,
  "permissions": {
    "agent_spawn": {
      "allowed": true,
      "max_per_hour": 10,
      "current_hour_count": 2
    },
    "agent_terminate": {
      "allowed": true,
      "max_per_hour": 5,
      "current_hour_count": 0
    },
    "agent_replace": {
      "allowed": true,
      "max_per_hour": 5,
      "current_hour_count": 1
    },
    "plugin_install": {
      "allowed": false
    },
    "critical_operation": {
      "allowed": false
    }
  }
}
```

### 10.2 Per-operation permission rules

Each operation type has independent permission settings:

| Field | Type | Description |
|-------|------|-------------|
| `allowed` | boolean | Whether autonomous execution is permitted |
| `max_per_hour` | integer | Maximum operations allowed per hour (optional) |
| `current_hour_count` | integer | Current count for this hour (resets hourly) |

**If `allowed: false`**: Approval request REQUIRED, even if autonomous mode is enabled globally.

### 10.3 Rate limiting (max per hour counters)

**Hourly reset**: Counters reset at the top of each hour (XX:00:00).

**Enforcement logic**:
```bash
if [[ "$current_hour_count" -ge "$max_per_hour" ]]; then
  # Rate limit exceeded, require approval
fi
```

### 10.4 Checking and incrementing counters

Before autonomous execution:

```bash
autonomous_file="$CLAUDE_PROJECT_DIR/thoughts/shared/autonomous-mode.json"
operation_type="agent_spawn"

# Check if allowed and under limit
enabled=$(jq -r '.enabled' "$autonomous_file")
allowed=$(jq -r ".permissions.${operation_type}.allowed" "$autonomous_file")
max=$(jq -r ".permissions.${operation_type}.max_per_hour" "$autonomous_file")
current=$(jq -r ".permissions.${operation_type}.current_hour_count" "$autonomous_file")

if [[ "$enabled" == "true" && "$allowed" == "true" && "$current" -lt "$max" ]]; then
  # Execute autonomously

  # Increment counter
  jq ".permissions.${operation_type}.current_hour_count += 1" "$autonomous_file" > tmp && mv tmp "$autonomous_file"

  # Log autonomous execution
  echo "[$(date -u +"%Y-%m-%dT%H:%M:%SZ")] [AUTONOMOUS] type=${operation_type} count=$((current+1))/${max}" >> approval-audit.log
else
  # Request approval
fi
```

### 10.5 Autonomous mode grant and revocation

**Granting autonomous mode**:

Manager sends message via AMAMA:
```json
{
  "type": "autonomous_mode_grant",
  "permissions": {
    "agent_spawn": {"allowed": true, "max_per_hour": 10},
    "agent_terminate": {"allowed": true, "max_per_hour": 5}
  }
}
```

**Revoking autonomous mode**:

Manager sends message via AMAMA:
```json
{
  "type": "autonomous_mode_revoke"
}
```

Set `enabled: false` and log revocation:
```
[2026-02-01T15:00:00Z] [AUTONOMOUS_MODE] [REVOKED] by=manager
```

---

## 11. Maintaining audit trail logs

### 11.1 Log entry format and event types

**Location**: `$CLAUDE_PROJECT_DIR/thoughts/shared/approval-audit.log`

**Format**: `[<ISO_timestamp>] [<request_id>] [<event_type>] <details>`

| Event | Format |
|-------|--------|
| Request submitted | `[SUBMIT] type=<type> requester=<agent> operation=<op>` |
| Escalated, no answer | `[ESCALATE] count=<n> waited=<minutes>m` |
| Decision received | `[DECIDE] decision=<dec> by=<who> reason=<reason>` |
| Execution started | `[EXEC_START] operation=<op>` |
| Execution completed | `[EXEC_DONE] result=<success or failure> duration=<ms>ms` |
| Rollback initiated | `[ROLLBACK_START] reason=<reason>` |
| Rollback completed | `[ROLLBACK_DONE] result=<success or failure>` |
| Autonomous execution | `[AUTONOMOUS] type=<type> operation=<op> count=<n>/<max>` |

### 11.2 Recording submissions, decisions, executions, rollbacks

**Example complete audit trail for a successful approval**:

```
[2026-02-01T12:00:00Z] [GR-1706795200-abc123] [SUBMIT] type=agent_spawn requester=amcos-lifecycle-manager operation="Create worker-dev-001"
[2026-02-01T12:00:45Z] [GR-1706795200-abc123] [DECIDE] decision=approved by=manager reason="Team needs additional developer"
[2026-02-01T12:00:46Z] [GR-1706795200-abc123] [EXEC_START] operation="Create worker-dev-001"
[2026-02-01T12:00:52Z] [GR-1706795200-abc123] [EXEC_DONE] result=success duration=6000ms
```

**Example with rollback**:

```
[2026-02-01T13:00:00Z] [GR-1706795200-xyz789] [SUBMIT] type=agent_spawn requester=amcos-lifecycle-manager operation="Create worker-dev-002"
[2026-02-01T13:00:08Z] [GR-1706795200-xyz789] [DECIDE] decision=approved by=manager reason="Additional developer"
[2026-02-01T13:00:09Z] [GR-1706795200-xyz789] [EXEC_START] operation="Create worker-dev-002"
[2026-02-01T13:00:10Z] [GR-1706795200-xyz789] [EXEC_DONE] result=failure duration=2000ms error="Directory already exists"
[2026-02-01T13:00:11Z] [GR-1706795200-xyz789] [ROLLBACK_START] reason="Execution failed: Directory already exists"
[2026-02-01T13:00:12Z] [GR-1706795200-xyz789] [ROLLBACK_DONE] result=success
```

### 11.3 Audit trail file location and structure

**Location**: `$CLAUDE_PROJECT_DIR/thoughts/shared/approval-audit.log`

**Format**: Append-only log file (do NOT overwrite, always append)

**Rotation**: Consider rotating logs daily or weekly if file grows large (>10MB).

---

## 12. Handling error conditions

### 12.1 Invalid request format errors

**Detection**: Missing required fields or invalid values

**Action**:
1. Do NOT submit to manager
2. Return error to requester:
   ```
   ERROR: Invalid approval request
   Missing fields: [rollback_plan]
   Fix and resubmit.
   ```
3. Log error (optional):
   ```
   [2026-02-01T12:00:00Z] [ERROR] Invalid request from amcos-lifecycle-manager: missing rollback_plan
   ```

### 12.2 Missing rollback plan errors

**CRITICAL**: Rollback plan is MANDATORY for ALL approval requests.

**Detection**: `rollback_plan` field missing or `rollback_plan.steps` array empty

**Action**:
1. Reject request immediately
2. Return error:
   ```
   ERROR: Rollback plan is REQUIRED for all approval requests.
   Provide rollback_plan with at least 1 step.
   ```
3. Do NOT submit to manager

### 12.3 AMAMA unreachable retry logic

**Detection**: AI Maestro API returns connection error or timeout when sending message

**Retry logic**:
1. Retry 3 times with 5-second delay between attempts
2. If all retries fail:
   - Queue message for later retry
   - Log error:
     ```
     [2026-02-01T12:00:00Z] [GR-xxx] [ERROR] AMAMA unreachable after 3 retries, queued for retry
     ```
   - Notify requester of delay

### 12.4 Duplicate request ID handling

**Detection**: Two requests for the same operation, or an answer with an id that `status` does not find

**Action**:
1. Keep the request that the MANAGER answered; record the other one as rejected with the comment "duplicate"
2. Do not act on an answer whose id has no record: submit the operation again with `create`

---

## Summary

This approval workflow engine provides:

✅ **Complete request lifecycle** - From submission to execution to rollback
✅ **Escalation** - Once after 60 minutes, or 10 minutes when urgent
✅ **No answer is not an approval** - The request waits; the operation does not happen
✅ **Autonomous mode** - Pre-approved operations with rate limiting
✅ **Rollback procedures** - Automated rollback on execution failure
✅ **Audit trail** - Complete log of all approval activities
✅ **Error handling** - Validation, retry logic, duplicate detection

All AMCOS agents requesting approvals MUST follow these procedures exactly.

````
