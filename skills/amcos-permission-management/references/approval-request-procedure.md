# Approval Request Procedure Reference

## Contents

- 1.1 What is an approval request - Understanding the request format
- 1.2 When to request approval - Triggers for approval workflow
  - 1.2.1 Agent spawn triggers - New agent needed
  - 1.2.2 Agent terminate triggers - Agent work complete or failed
  - 1.2.3 Agent hibernate triggers - Resource optimization needed
  - 1.2.4 Agent wake triggers - Resuming work
  - 1.2.5 Plugin install triggers - New capability required
- 1.3 Approval request procedure - Step-by-step request process
  - 1.3.1 Operation identification - Determining request type
  - 1.3.2 Justification preparation - Explaining why
  - 1.3.3 Message composition - Formatting the request
  - 1.3.4 Transmission via the `amp-send` CLI - Sending to AMAMA
  - 1.3.5 Response awaiting - Waiting with timeout
- 1.4 Request message format - Standard message structure
- 1.5 Examples - Approval request scenarios
- 1.6 Troubleshooting - Request failures and recovery

---

## 1.1 What Is an Approval Request

An approval request is a formal message sent from AMCOS (Chief of Staff) to AMAMA (Assistant Manager) asking for authorization to perform a privileged operation. The request contains all information AMAMA needs to make an informed decision on behalf of the user.

**Approval requests are structured messages that include:**
- A unique request identifier for tracking
- The type of operation being requested
- Details specific to the operation
- A justification explaining why the operation is needed

**The request-response cycle:**
1. AMCOS identifies an operation requiring approval
2. AMCOS composes and sends an approval request to AMAMA
3. AMAMA receives the request and presents it to the user
4. The user makes a decision (approve, reject, or modify)
5. AMAMA sends the decision back to AMCOS
6. AMCOS proceeds based on the decision

---

## 1.2 When to Request Approval

AMCOS must request approval before executing any of the following operations:

### 1.2.1 Agent Spawn Triggers

Request spawn approval when:
- A new task requires a dedicated agent
- Parallel execution requires additional agents
- A specialized capability is needed that requires a new agent type
- The orchestrator (AMOA) requests agent creation
- The architect (AMAA) design calls for new agents

**Do NOT request approval for:**
- Querying agent registry (read-only)
- Checking agent status
- Listing existing agents

### 1.2.2 Agent Terminate Triggers

Request terminate approval when:
- An agent has completed its assigned task
- An agent has failed unrecoverably
- An agent is redundant (duplicate capability)
- The user requests agent termination via AMAMA
- Resource constraints require agent reduction

**Do NOT request approval for:**
- Checking if an agent can be terminated (pre-flight check)
- Preparing termination (state save, cleanup planning)

### 1.2.3 Agent Hibernate Triggers

Request hibernate approval when:
- An agent has been idle beyond the threshold (default: 30 minutes)
- Resource pressure requires freeing capacity
- Scheduled maintenance window approaching
- End-of-day resource conservation

**Do NOT request approval for:**
- Checking agent idle time
- Preparing hibernation state snapshot

### 1.2.4 Agent Wake Triggers

Request wake approval when:
- New work arrives for a hibernated agent
- Priority task requires the agent's capability
- Scheduled wake time reached
- User requests agent wake via AMAMA

**Do NOT request approval for:**
- Checking if an agent is hibernated
- Checking hibernated agent state availability

### 1.2.5 Plugin Install Triggers

Request plugin install approval when:
- A new capability is needed that requires a plugin
- A plugin update is available with security fixes
- The architect (AMAA) design requires a specific plugin
- The user requests plugin installation via AMAMA

**Do NOT request approval for:**
- Listing installed plugins
- Checking plugin availability in marketplace
- Validating plugin compatibility

---

## 1.3 Approval Request Procedure

Follow these steps to request approval from AMAMA:

### 1.3.1 Operation Identification

**Step 1:** Determine the exact operation type.

Valid operation types:
- `spawn` - Creating a new agent
- `terminate` - Permanently stopping an agent
- `hibernate` - Suspending an agent
- `wake` - Resuming a hibernated agent
- `plugin_install` - Installing a Claude Code plugin

**Step 2:** Gather operation-specific details.

| Operation | Required Details |
|-----------|------------------|
| spawn | agent_name, agent_role, task, working_directory |
| terminate | agent_name, reason, final_report, pending_work |
| hibernate | agent_name, idle_duration, last_activity |
| wake | agent_name, reason, task_to_resume |
| plugin_install | plugin_name, version, source, capability |

### 1.3.2 Justification Preparation

**Step 3:** Write a clear justification for the operation.

A good justification answers:
- Why is this operation needed now?
- What will happen if the operation is not performed?
- What triggered this request?
- What references support this request? (design docs, user requests, etc.)

**Example justifications:**

```
spawn: "New authentication module required per design doc AMAA-AUTH-001.
        Code implementer agent needed to execute implementation tasks."

terminate: "Agent has completed all assigned data processing tasks.
            1500 records processed. No pending work remains."

hibernate: "Agent has been idle for 45 minutes. No incoming tasks.
            Hibernating to conserve resources."

wake: "New batch of data arrived requiring processing.
       Agent data-processor-03 has the required context."

plugin_install: "Code review capability needed for PR #42.
                 Plugin AMIA-code-reviewer provides required functionality."
```

### 1.3.3 Message Composition

**Step 4:** Put the details of step 2 and the justification of step 3 into one `--reason` text:

```bash
uv run python scripts/amcos_approval_manager.py create --type <operation> --agent <target> \
  --risk <low|medium|high|critical> --reason "<details and justification>"
```

The script makes the `request_id`, finds the MANAGER, sends the message and records the request. Do not write the
message or the id yourself: the MANAGER would answer an id that no record has.

`--risk high` and `critical` are sent with priority `high`, the others with `normal`. `urgent` is only for escalation
reminders.

### 1.3.4 Transmission via the `amp-send` CLI

**Step 5:** `create` sends the message with `amp-send`. Check its result:

- `success` and `message_sent` are true: the MANAGER was asked. Keep `request_id` and `manager`
- `success` is false: nobody was asked. Read `error`, fix the cause and run `create` again
- `warning`: only one of the MANAGER and the server has the request

**If it keeps failing:**
- Retry up to 3 times with 5-second intervals
- If all retries fail, log error and notify the MAESTRO (up the chain)
- Do NOT proceed with operation without approval

### 1.3.5 Response Awaiting

**Step 6:** Go on with other work until the MANAGER answers. No answer is not an approval. After 60 minutes (urgent: 10 minutes) escalate once, as in [approval-escalation.md](approval-escalation.md).

**Check for response:**

Use the `amp-inbox` CLI to check for unread messages addressed to `amcos-chief-of-staff`. Look for a message from the `manager` that `create` returned, with the matching `request_id`. Record it with `amcos_approval_manager.py respond --id <request_id> --decision approved|rejected --comment "<answer>"`.

**Valid response decisions:**
- `approved` - Proceed with operation
- `rejected` - Do not proceed, log rejection
- `modified` - Record it as rejected and submit the modified operation as a new request
- `delayed` - Wait for specified time, then re-request

---

## 1.4 Request Message Format

### The Message the MANAGER Gets

See "Request Message Format" in [op-request-approval.md](op-request-approval.md). Everything specific to the operation
is in its `Reason` line.

### Operation-Specific Details

Name these in `--reason`.

**Spawn details:**
- `agent_name`: unique agent identifier
- `agent_role`: role/type of agent
- `task`: assigned task description
- `working_directory`: absolute path
- `expected_duration`: estimated time
- `resource_requirements`: standard, high, or low
- `tags`: optional metadata tags list

**Terminate details:**
- `agent_name`: agent to terminate
- `current_status`: active, idle, or offline
- `reason`: task_complete, failed, redundant, or user_request
- `final_report`: summary of work done
- `pending_work`: none or description of incomplete work

**Hibernate details:**
- `agent_name`: agent to hibernate
- `idle_duration`: how long agent has been idle
- `last_activity`: ISO-8601 timestamp
- `expected_wake_trigger`: what will wake this agent

**Wake details:**
- `agent_name`: agent to wake
- `reason`: why waking is needed
- `task_to_resume`: task description
- `priority_level`: normal, high, or urgent

**Plugin install details:**
- `plugin_name`: plugin identifier
- `version`: specific version or "latest"
- `source`: marketplace name or local path
- `capability`: what capability this adds
- `security_implications`: any security notes

---

## 1.5 Examples

### Example: Spawn Request

```bash
uv run python scripts/amcos_approval_manager.py create --type spawn --agent frontend-dev-02 \
  --reason "Role frontend-developer, folder ~/project/frontend, about 4 hours. Dashboard implementation requires a dedicated frontend agent. Design doc AMAA-DASH-003 specifies React components."
```

### Example: Hibernate Request

```bash
uv run python scripts/amcos_approval_manager.py create --type hibernate --agent api-tester-01 \
  --reason "Idle for 47 minutes with no pending tests; API development still in progress. Wake it when the new API endpoints are ready for testing."
```

### Example: Plugin Install Request

```bash
uv run python scripts/amcos_approval_manager.py create --type plugin_install --agent perfect-skill-suggester \
  --reason "Version 1.2.2 from ai-maestro. Matches skills to tasks, which is manual today. Runs hooks on prompt submission; no network access required."
```

---

## 1.6 Troubleshooting

### Issue: Message send fails with connection error

**Symptoms:**
- Messaging skill reports delivery failure
- No confirmation returned

**Cause:** AI Maestro server may not be running.

**Resolution:**
1. Use the `ai-maestro-agents-management` skill to check system health
2. If AI Maestro is not running, start it
3. Retry the request
4. If still failing, notify the MAESTRO (up the chain) about the infrastructure issue

### Issue: AMAMA asks for missing details

**Symptoms:**
- The answer asks for information instead of a decision

**Cause:** `--reason` lacks details from Section 1.4.

**Resolution:**
1. Record the answer as rejected
2. Run `create` again with the missing details in `--reason`

### Issue: No response received within timeout

**Symptoms:**
- Request sent successfully
- No response after 60 minutes (urgent: 10 minutes)

**Cause:** AMAMA may be offline, busy, or user is unavailable.

**Resolution:**
1. Use the `ai-maestro-agents-management` skill to verify AMAMA is online
2. If AMAMA is online, escalate once to the MANAGER, as in [approval-escalation.md](approval-escalation.md)
3. If the message cannot be sent or AMAMA is not running, report the waiting request up the chain to the MAESTRO
4. Do not perform the operation while there is no answer

### Issue: Received unexpected response format

**Symptoms:**
- Response received but cannot parse
- Missing decision field

**Cause:** Response from AMAMA does not match expected schema.

**Resolution:**
1. Log the raw response for debugging
2. Extract decision if present in any form
3. If completely unparseable, send clarification request to AMAMA
4. Do not act until the answer is clear

### Issue: The answer names an unknown request ID

**Symptoms:**
- `respond` or `status` does not find the id

**Cause:** The request was sent by hand, not with `create`, so there is no record of it.

**Resolution:**
1. Do NOT act on the answer
2. Submit the operation again with `create`

---

**Version:** 1.0
**Last Updated:** 2025-02-02
**Related:** [SKILL.md](../SKILL.md), [approval-tracking.md](approval-tracking.md), [approval-escalation.md](approval-escalation.md)
