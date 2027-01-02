# Approval Escalation Reference

## Contents

- 3.1 The rule - No answer is not an approval
- 3.2 When to escalate - Waiting times
- 3.3 Escalation procedure - Step-by-step handling
  - 3.3.1 While you wait
  - 3.3.2 Escalating once
  - 3.3.3 After you escalated
  - 3.3.4 Audit logging - Recording escalation
- 3.4 Autonomous operation mode - Manager directive handling
- 3.5 Examples - Escalation scenarios
- 3.6 Troubleshooting - Escalation issues

---

## 3.1 The Rule

**No answer is not an approval.** While the MANAGER has not answered, the operation does not happen, whatever its type: spawn, wake, hibernate, terminate, replace, plugin install or transfer. It is not rejected either: the request stays `pending`, so a late answer still counts.

Only two things let you act without asking, and both were given before the operation:

- a MANAGER mandate (R30) that covers it
- an autonomous directive that covers it and has not expired (section 3.4)

This page holds the rule for the whole plugin. Where another page seems to say something else, follow this one.

---

## 3.2 When to Escalate

| Request | Wait | Then |
|---------|------|------|
| Normal | 60 minutes | Escalate once (3.3.2) |
| Urgent: work has stopped until it is decided | 10 minutes | Escalate once (3.3.2) |

The project's `design/requirements/PRRD.md` may set other times. If it does, use those.

---

## 3.3 Escalation Procedure

### 3.3.1 While You Wait

1. Go on with work that does not depend on the answer. Do not poll in a loop
2. Look in `amp-inbox` between tasks and at each idle sweep
3. When the answer comes, record it with `amcos_approval_manager.py respond` and act on it

### 3.3.2 Escalating Once

**When:** the waiting time of section 3.2 is over.

Send one message via the `amp-send` CLI:
- **Recipient**: the `manager` that `create` returned
- **Subject**: `[ESCALATION] Approval still pending: {request_id}`
- **Type**: `request`
- **Priority**: `urgent`
- **Message**: "Request {request_id} ({operation} {target}) has waited {minutes} minutes. It will not be done without your answer. Please approve it, reject it, or ask the user."

Then note the time. Step 5 of [op-track-pending-approvals.md](op-track-pending-approvals.md) has the command for that, and the one that lists the requests that are due.

The MANAGER's side then decides, or asks the user. You do not check whether the user is present.

If the message cannot be sent, or the MANAGER is not `running` in `aimaestro-agent.sh hibernation`, report the waiting request up the chain to the MAESTRO.

### 3.3.3 After You Escalated

1. Leave the request `pending` and go back to 3.3.1
2. Escalate again at most once per further waiting time
3. If the operation is no longer needed, withdraw it: `amcos_approval_manager.py respond --id <request_id> --decision rejected --decided-by chief-of-staff --comment "withdrawn: no longer needed"`, and tell the MANAGER
4. If a yes comes late, check first that the reason still holds

### 3.3.4 Audit Logging - Recording Escalation

**Every escalation event must be logged:**

```yaml
# Escalation event log
escalation_events:
  - timestamp: "2025-02-02T11:00:00Z"
    request_id: "GR-20250202100000-a0000005"
    action: "escalated"
    waited_minutes: 60
    operation_executed: false
```

**Audit log location:** `docs_dev/audit/amcos-escalations-{date}.yaml`

---

## 3.4 Autonomous Operation Mode

The manager (via AMAMA) may issue an autonomous operation directive that allows AMCOS to perform certain operations without pre-approval.

**Autonomous directive format:**

```yaml
directive:
  type: "autonomous_operation"
  issued_by: "amama"
  issued_at: "2025-02-02T09:00:00Z"
  expires_at: "2025-02-02T18:00:00Z"
  scope:
    - spawn
    - hibernate
    - wake
  excluded:
    - terminate
    - plugin_install
  conditions:
    max_concurrent_agents: 10
    notify_after: true
```

**Handling autonomous mode:**

1. Check if current operation is within directive scope
2. Verify directive has not expired
3. Check any conditions (e.g., max concurrent agents)
4. If all checks pass: execute without pre-approval
5. Send post-operation notification to AMAMA using the `amp-send` CLI
6. Log with directive reference

**Post-operation notification (autonomous):**

Send via the `amp-send` CLI:
- **Recipient**: `amama-assistant-manager`
- **Subject**: `[AUTONOMOUS] {operation}: {target}`
- **Priority**: `normal`
- **Content**: type `autonomous_notification`, message: "Operation completed under autonomous directive". Include `operation`, `target`, `details` (operation-specific details), `directive_reference` (the directive ID), `completed_at` (ISO-8601 timestamp).

**Directive storage:**

Active directives are stored in state file:

```yaml
autonomous_directives:
  directive-2025-02-02-001:
    type: "autonomous_operation"
    issued_by: "amama"
    issued_at: "2025-02-02T09:00:00Z"
    expires_at: "2025-02-02T18:00:00Z"
    scope: ["spawn", "hibernate", "wake"]
    excluded: ["terminate", "plugin_install"]
    conditions:
      max_concurrent_agents: 10
      notify_after: true
    active: true
```

---

## 3.5 Examples

### Example 1: Spawn Request Without an Answer

```text
10:00  create --type spawn --agent metrics-agent-01   -> GR-20250202100000-a0000007, pending
       Go on with other work; look in amp-inbox between tasks
11:00  No answer after 60 minutes: one urgent escalation to the MANAGER
       The agent is NOT spawned; the request stays pending
11:20  The MANAGER answers "approved"
       respond --decision approved, then spawn the agent
```

### Example 2: Urgent Replacement Request

```text
10:00  create --type replace --risk high --agent feature-impl-03   -> pending; the team has stopped
10:10  No answer after 10 minutes: one urgent escalation to the MANAGER
       No replacement is created; help the team with work that does not need the agent
10:15  The MANAGER answers "no, wait for the host repair"
       respond --decision rejected, then do what the answer says
```

### Example 3: Autonomous Operation

```python
# Directive received from AMAMA
directive = {
    "type": "autonomous_operation",
    "scope": ["spawn", "hibernate", "wake"],
    "expires_at": "2025-02-02T18:00:00Z"
}

# Later: AMCOS needs to spawn an agent
operation = "spawn"
target = "quick-task-agent"

# Check directive
if operation in directive["scope"] and not directive_expired(directive):
    # Execute without approval
    spawn_agent(target, config)

    # Notify AMAMA after
    send_autonomous_notification(operation, target, directive["id"])

    # Audit trail
    {
        "operation": "spawn",
        "target": "quick-task-agent",
        "decision": "autonomous",
        "decided_by": "autonomous",
        "directive_reference": "directive-2025-02-02-001"
    }
```

### Example 4: Directive Scope Check

```python
# Directive allows: spawn, hibernate, wake
# Directive excludes: terminate, plugin_install

# AMCOS wants to terminate an agent
operation = "terminate"

if operation not in directive["scope"] or operation in directive["excluded"]:
    # Must request approval - cannot use autonomous mode
    request_id = create_request("terminate", "old-agent")
    # Normal approval flow proceeds
```

---

## 3.6 Troubleshooting

### Issue: The MANAGER is offline

**Symptoms:**
- Messages fail to send
- The MANAGER is not `running` in `aimaestro-agent.sh hibernation`

**Resolution:**
1. Report the waiting request up the chain to the MAESTRO
2. Leave the request `pending` and do not perform the operation
3. Send the escalation again when the MANAGER is back

### Issue: Autonomous directive not being honored

**Symptoms:**
- AMCOS still requesting approval for directive-covered operations
- Operations blocked waiting for approval

**Cause:** Directive not loaded, expired, or scope check failing.

**Resolution:**
1. Verify directive is stored in state file
2. Check directive expiration timestamp
3. Verify operation is in scope array
4. Check for typos in operation names

### Issue: Duplicate escalation messages

**Symptoms:**
- The MANAGER receives the same escalation several times

**Cause:** The time of the last escalation was not noted.

**Resolution:**
1. Note when you escalated each request
2. Escalate again only after one more full waiting time

---

**Version:** 1.0
**Last Updated:** 2025-02-02
**Related:** [SKILL.md](../SKILL.md), [approval-request-procedure.md](approval-request-procedure.md), [approval-tracking.md](approval-tracking.md)
