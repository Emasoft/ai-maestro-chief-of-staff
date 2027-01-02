# Permission Management Examples

## Table of Contents

- Table of Contents (Use-Case Oriented)
- Requesting Approval to Terminate an Agent
- Request Message
- Expected Response (Rejection with Alternative)
- Key Points
- Operating in Autonomous Mode
- Prerequisite
- Post-Operation Notification
- Audit Trail Entry
- Key Points

---

## Table of Contents (Use-Case Oriented)

- 1. Requesting Approval to Spawn an Agent - When you need to create a new agent
- 2. Requesting Approval to Terminate an Agent - When you need to stop an agent
- 3. Handling Approval Timeout - When AMCOS does not respond in time
- 4. Operating in Autonomous Mode - When operating under autonomous directive

---

## 1. Requesting Approval to Spawn an Agent

**Use this example when:** You need to create a new agent instance and must request approval from AMAMA.

### Request Message

```bash
uv run python scripts/amcos_approval_manager.py create --type spawn --agent code-impl-auth \
  --reason "Role code-implementer, folder {baseDir}/auth, about 2 hours. New authentication module required per design doc AMAA-AUTH-001"
```

### Expected Response (Approval)

AMAMA replies with type `approval_response`, `request_id`: "GR-20250202100000-a0000001", `decision`: "approved`, `decided_at`: timestamp, `notes`: "Approved. Proceed with spawn."

### Key Points

- Use `priority: "high"` for spawn requests as they typically block work
- Include all required `details` fields
- Reference relevant design documents in `justification`
- Use consistent `request_id` format for tracking

---

## 2. Requesting Approval to Terminate an Agent

**Use this example when:** An agent has completed its work and you need approval to terminate it.

### Request Message

```bash
uv run python scripts/amcos_approval_manager.py create --type terminate --agent data-processor-03 \
  --reason "Processed 1500 records; all tasks complete, no pending work"
```

### Expected Response (Rejection with Alternative)

AMAMA replies with type `approval_response`, `request_id`: "GR-20250202100000-c0000002", `decision`: "rejected", `notes`: "Hibernate instead. We may need this agent for batch 2."

### Key Points

- Use `priority: "normal"` for terminate requests as they are less urgent
- Include `final_report` summarizing agent work
- Be prepared for AMAMA to suggest alternatives (hibernate instead of terminate)
- Follow AMAMA's guidance in the response

---

## 3. Handling Approval Timeout

**Use this example when:** the MANAGER does not answer your approval request.

### Timeline

| Time | Event | Action |
|------|-------|--------|
| 10:00 | Request sent, normal priority | Go on with other work |
| 11:00 | No answer after 60 minutes (urgent: 10) | Escalate once; do not spawn |
| 11:20 | The MANAGER answers | Record the answer, then act on it |

### Escalation (after 60 minutes)

Send via the `amp-send` CLI:
- **Recipient**: the `manager` that `create` returned
- **Subject**: `[ESCALATION] Approval still pending: GR-20250202100000-a0000001`
- **Type**: `request`
- **Priority**: `urgent`
- **Message**: "Request GR-20250202100000-a0000001 (spawn code-impl-auth) has waited 60 minutes. It will not be done without your answer. Please approve it, reject it, or ask the user."

### Audit Trail Entry (No Answer Yet)

```json
{
  "timestamp": "2025-02-02T11:00:00Z",
  "request_id": "GR-20250202100000-a0000001",
  "action": "escalated",
  "waited_minutes": 60,
  "operation_executed": false
}
```

### Key Points

- No answer is not an approval: never execute the operation because time has passed
- Do not reject the request either: a late answer still counts
- The full rule is in [approval-escalation.md](approval-escalation.md)

---

## 4. Operating in Autonomous Mode

**Use this example when:** The user has granted an autonomous directive and you can proceed without pre-approval.

### Prerequisite

AMCOS must have received an autonomous directive from AMAMA:

```
"Operate autonomously for agent management until 18:00"
```

### Post-Operation Notification

After executing under autonomous directive, send via the `amp-send` CLI:
- **Recipient**: `amama-assistant-manager`
- **Subject**: `[AUTONOMOUS] Agent Spawned: test-runner-04`
- **Priority**: `normal`
- **Content**: type `autonomous_notification`, message: "Agent spawned under autonomous directive". Include `operation`: "spawn", `details`: { `agent_name`: "test-runner-04", `agent_role`: "test-engineer", `task": "Run integration tests for auth module" }, `directive_reference`: "autonomous-directive-2025-02-02-001", `completed_at`: "2025-02-02T14:30:00Z".

### Audit Trail Entry

```json
{
  "timestamp": "2025-02-02T14:30:00Z",
  "operation": "spawn",
  "target": "test-runner-04",
  "decision": "autonomous",
  "decided_by": "autonomous",
  "directive_reference": "autonomous-directive-2025-02-02-001"
}
```

### Key Points

- Use `type: "autonomous_notification"` (not `approval_request`)
- Include `directive_reference` to link to the authorizing directive
- Still send notification even though no approval was required
- Use `decided_by: "autonomous"` in audit trail
- Always log with `decision: "autonomous"`

---

**Version:** 1.0
**Last Updated:** 2025-02-03
