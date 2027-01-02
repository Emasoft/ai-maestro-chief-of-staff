---
operation: op-request-approval
parent-skill: amcos-permission-management
---

# Operation: Request Approval

## Contents

- [Purpose](#purpose)
- [When to Use](#when-to-use)
- [Prerequisites](#prerequisites)
- [Procedure](#procedure)
  - [Step 1: Identify Operation Type](#step-1-identify-operation-type)
  - [Step 2: Submit the Request](#step-2-submit-the-request)
  - [Step 3: Await Response](#step-3-await-response)
  - [Step 4: Handle Decision](#step-4-handle-decision)
- [Example](#example)
- [Request Message Format](#request-message-format)
- [Error Handling](#error-handling)
- [Notes](#notes)

## Purpose

Request approval from the Assistant Manager (AMAMA) before executing privileged operations such as agent spawn, terminate, hibernate, wake, or plugin install.

## When to Use

- Before spawning a new agent
- Before terminating an agent
- Before hibernating an agent
- Before waking a hibernated agent
- Before installing a Claude Code plugin

## Prerequisites

- AI Maestro messaging system running
- AMAMA online and responsive
- Clear justification for the operation

## Procedure

### Step 1: Identify Operation Type

| Operation | Type Code | Required Justification |
|-----------|-----------|------------------------|
| Spawn agent | `spawn` | Why new agent needed, task assignment |
| Terminate agent | `terminate` | Why termination needed, work status |
| Hibernate agent | `hibernate` | Why suspend, expected wake time |
| Wake agent | `wake` | Why resume, task to perform |
| Install plugin | `plugin_install` | What plugin, why needed |

### Step 2: Submit the Request

```bash
OPERATION_TYPE="spawn"  # or terminate, hibernate, wake, plugin_install
TARGET="implementer-2"  # agent name or plugin name
JUSTIFICATION="High priority issue #42 requires dedicated agent for parallel work"

uv run python scripts/amcos_approval_manager.py create \
  --type "$OPERATION_TYPE" \
  --agent "$TARGET" \
  --reason "$JUSTIFICATION"
```

This one call makes the request id, asks the MANAGER by AMP and records the request. Do not send a second
message yourself: the MANAGER would then answer an id that no record has. The script asks the server who the
MANAGER is; set `AMCOS_MANAGER_SESSION` to override it.

Keep the returned `request_id`. If `success` is false, nobody was asked: read `error`, and do not wait.

### Step 3: Await Response

Go on with other work and look in `amp-inbox` between tasks for a message that names the request ID. Do not poll in a loop. After 60 minutes (urgent: 10 minutes) without an answer, escalate as in [op-handle-approval-timeout.md](op-handle-approval-timeout.md). When a message with the matching `request_id` is found, extract the `decision` field from the response content.

### Step 4: Handle Decision

Record the answer first:

```bash
uv run python scripts/amcos_approval_manager.py respond \
  --id "$REQUEST_ID" --decision approved --comment "<the MANAGER's answer>"   # or rejected
```

```bash
case "$DECISION" in
  "approved")
    echo "Proceeding with $OPERATION_TYPE on $TARGET"
    # Execute operation
    ;;
  "rejected")
    echo "Operation rejected: $(echo $RESPONSE | jq -r '.content.reason')"
    # Abort operation
    ;;
  "modified")
    echo "Operation modified: $(echo $RESPONSE | jq -r '.content.modifications')"
    # Record the answer as rejected, then submit the modified operation as a new request
    ;;
  *)
    echo "No answer yet: this is not an approval"
    # Do not execute. Escalate after the waiting time
    ;;
esac
```

## Example

**Scenario:** Request approval to spawn agent `implementer-2` for issue #42.

```bash
uv run python scripts/amcos_approval_manager.py create --type spawn --agent implementer-2 \
  --reason "High priority issue #42 requires dedicated agent for parallel work on API component."
```

Then wait for the AMAMA approval response.

## Request Message Format

The MANAGER gets this text, with the subject `[GOVERNANCE] spawn: implementer-2` and the AMP type `request`:

```text
GovernanceRequest submitted for spawn.

Request ID: GR-<timestamp>-<random>
Operation: spawn
Agent/Resource: implementer-2
Reason: High priority issue #42 requires dedicated agent for parallel work on API component.
Scope: local
Risk: low
Requester: amcos-chief-of-staff
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| AI Maestro unreachable | Service down | Log and retry; if critical, request human fallback |
| AMAMA offline | No manager available | Report to the MAESTRO; do not act without an answer |
| `success` is false | The MANAGER is unknown or the message could not be sent | Read `error`, fix the cause, run `create` again |
| Duplicate request | Same request sent twice | Use the `request_id` the MANAGER answered |

## Notes

- Never proceed without approval, unless a MANAGER mandate (R30) or an autonomous directive covers the operation
- Always include clear justification
- Track all requests in pending file for audit
- Set appropriate priority based on urgency
