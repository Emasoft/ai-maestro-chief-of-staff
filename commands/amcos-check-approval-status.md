---
name: amcos-check-approval-status
description: "Check status of pending approval requests from AMAMA"
argument-hint: "[--request-id <ID>] [--all] [--status <STATUS>] [--since <HOURS>]"
allowed-tools: ["Bash", "Read"]
user-invocable: true
---

# Check Approval Status Command

Check the status of pending, approved, or rejected approval requests from the Assistant Manager (AMAMA).

## Usage

Check approval status by:
1. Using the `amp-inbox` CLI to check for incoming approval response messages from the MANAGER that name the request ID
2. Running `amcos_approval_manager.py status --id <ID>` or `list --status pending|all`; for an agent on another host this includes the server's state

## Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--request-id <ID>` | No | Check specific request by ID |
| `--all` | No | Show all requests (pending, approved, rejected) |
| `--status <STATUS>` | No | Filter by status (pending, approved, rejected, deferred) |
| `--since <HOURS>` | No | Show requests from last N hours (default: 24) |
| `--format <FORMAT>` | No | Output format: table, json (default: table) |

## Request Status Values

| Status | Description |
|--------|-------------|
| `pending` | Awaiting manager decision. It stays pending, however long the MANAGER takes |
| `approved` | Manager approved the operation |
| `rejected` | Manager denied the operation |
| `deferred` | Decision postponed, needs more info |
| `completed` | Approved and operation executed |
| `cancelled` | Request was cancelled |

## Examples

```bash
# Check a specific request
/amcos-check-approval-status --request-id GR-20250202150000-a1b2c3d4

# List all pending approvals
/amcos-check-approval-status --status pending

# Show all requests from last 48 hours
/amcos-check-approval-status --all --since 48

# Get JSON output for scripting
/amcos-check-approval-status --all --format json
```

## Output Format (Table)

```
=======================================================================
  APPROVAL REQUEST STATUS
=======================================================================

  Request ID: GR-20250202150000-a1b2c3d4

  +------------------+--------------------------------------------+
  | Field            | Value                                      |
  +------------------+--------------------------------------------+
  | Operation        | terminate                                  |
  | Target Agent     | helper-python                              |
  | Status           | APPROVED                                   |
  | Requested        | 2025-02-02 15:00:00 UTC                   |
  | Response Time    | 2025-02-02 15:02:30 UTC                   |
  | Decision By      | AMAMA (ai-maestro-assistant-manager-agent)    |
  +------------------+--------------------------------------------+

  Reason: Agent has critical bug and cannot recover

  Manager Notes: Proceed with termination. Ensure work is backed up.

  Conditions:
    1. Verify no pending commits
    2. Export agent state before termination

=======================================================================
```

## Output Format (All Pending)

```
=======================================================================
  PENDING APPROVAL REQUESTS
=======================================================================

  +-----+---------------------------+------------+---------------+----------+
  | #   | Request ID                | Operation  | Target Agent  | Priority |
  +-----+---------------------------+------------+---------------+----------+
  | 1   | GR-20250202150000-a1b2  | terminate  | helper-python | high     |
  | 2   | GR-20250202143000-c3d4  | spawn      | helper-tester | normal   |
  | 3   | GR-20250202120000-e5f6  | install    | helper-docs   | normal   |
  +-----+---------------------------+------------+---------------+----------+

  Total Pending: 3
  Oldest Request: 3 hours ago

=======================================================================
```

## Output Format (JSON)

```json
{
  "requests": [
    {
      "request_id": "GR-20250202150000-a1b2c3d4",
      "operation_type": "terminate",
      "agent_name": "helper-python",
      "status": "approved",
      "priority": "high",
      "reason": "Agent has critical bug and cannot recover",
      "requested_at": "2025-02-02T15:00:00Z",
      "responded_at": "2025-02-02T15:02:30Z",
      "decision": "approved",
      "conditions": ["Verify no pending commits", "Export agent state"],
      "notes": "Proceed with termination. Ensure work is backed up."
    }
  ],
  "summary": {
    "total": 5,
    "pending": 2,
    "approved": 2,
    "rejected": 1
  }
}
```

## Approval Storage Locations

| Status | Location |
|--------|----------|
| Pending | `~/.aimaestro/approvals/pending/` |
| Approved | `~/.aimaestro/approvals/approved/` |
| Rejected | `~/.aimaestro/approvals/rejected/` |

## Checking via Messages

The command also checks for incoming messages using the `amp-inbox` CLI, filtering for messages of type `approval_response` in the unread inbox.

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| "Request not found" | Invalid ID | Verify request ID spelling |
| "No pending requests" | Queue empty | All requests have been processed |
| "AI Maestro not responding" | API down | Check if AI Maestro is running |
| "Cannot read approval files" | Permission issue | Check ~/.aimaestro/approvals/ permissions |

## Interpreting Status

### Approved
The operation can proceed. Check `conditions` field for any requirements before execution.

### Rejected
The operation was denied. Check `notes` field for reason. You may need to:
- Provide additional justification
- Wait for different circumstances
- Request alternative operation

### Deferred
Manager needs more information. Check `notes` for what is needed and submit a follow-up via `/amcos-notify-manager`.

### Still Pending
No answer is not an approval: do not perform the operation. You can:
- Go on with other work and look again later
- Escalate once after 60 minutes (urgent: 10 minutes)
- Report it up the chain to the MAESTRO if the message cannot be sent or the MANAGER is not running

## Related Commands

- `/amcos-request-approval` - Submit new approval request
- `/amcos-wait-for-approval` - Wait for approval response
- `/amcos-notify-manager` - Send notification to manager
