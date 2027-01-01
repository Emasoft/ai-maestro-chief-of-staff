# Label Commands and Examples

## Table of Contents

- [AMCOS Label Commands](#amcos-label-commands)
- [Agent Registry and Labels](#agent-registry-and-labels)
- [Example 1: Spawning Agent and Assigning to Issue](#example-1-spawning-agent-and-assigning-to-issue)
- [Example 2: Terminating Agent and Clearing Assignments](#example-2-terminating-agent-and-clearing-assignments)
- [Example 3: Handling Blocked Agent](#example-3-handling-blocked-agent)

---

## AMCOS Label Commands

### When Agent Spawned

```bash
# Assign new agent to issue
gh issue edit $ISSUE_NUMBER --add-label "assign:$NEW_AGENT_NAME"
gh issue edit $ISSUE_NUMBER --remove-label "status:backlog" --add-label "status:todo"
```

### When Agent Terminated

```bash
# Clear assignment from all agent's issues
AGENT_ISSUES=$(gh issue list --label "assign:$AGENT_NAME" --json number --jq '.[].number')
for ISSUE in $AGENT_ISSUES; do
  gh issue edit $ISSUE --remove-label "assign:$AGENT_NAME" --add-label "status:backlog"
done
```

### When Agent Blocked

```bash
# Mark issue blocked
gh issue edit $ISSUE_NUMBER --remove-label "status:in-progress" --add-label "status:blocked"
```

### When Escalating to Human

```bash
# Reassign to human
gh issue edit $ISSUE_NUMBER --remove-label "assign:$AGENT_NAME" --add-label "assign:human"
```

## Agent Registry and Labels

The `assign:*` label is the only record of which issues an agent holds. The team
registry does not store issues, so query the labels:

```bash
# Issues currently assigned to an agent
gh issue list --label "assign:implementer-1" --json number --jq '.[].number' | sort
```

## Example 1: Spawning Agent and Assigning to Issue

**Scenario**: AMCOS spawns a new agent "implementer-1" and assigns it to issue #42.

```bash
# Step 1: Add assignment label
gh issue edit 42 --add-label "assign:implementer-1"

# Step 2: Update status from backlog to ready
gh issue edit 42 --remove-label "status:backlog" --add-label "status:todo"

# Step 3: Verify
gh issue view 42 --json labels --jq '.labels[].name'
# Output: assign:implementer-1, status:todo
```

## Example 2: Terminating Agent and Clearing Assignments

**Scenario**: Agent "implementer-1" is being terminated. Clear all its assignments.

```bash
# Step 1: Find all issues assigned to agent
AGENT_ISSUES=$(gh issue list --label "assign:implementer-1" --json number --jq '.[].number')

# Step 2: Remove assignment and update status
for ISSUE in $AGENT_ISSUES; do
  gh issue edit $ISSUE --remove-label "assign:implementer-1" --add-label "status:backlog"
  echo "Cleared assignment from issue #$ISSUE"
done

# Step 3: Delete the agent with the amcos-agent-termination skill (approval first).
# Its registry entry follows; the status is never set by hand.

# Step 4: Verify no issues remain assigned
gh issue list --label "assign:implementer-1"
# Output: (empty)
```

## Example 3: Handling Blocked Agent

**Scenario**: Agent reports it's blocked on issue #43. AMCOS updates status and notifies.

```bash
# Step 1: Update status to blocked
gh issue edit 43 --remove-label "status:in-progress" --add-label "status:blocked"

# Step 2: Add comment explaining blocker (body begins with the PRRD G1.1 self-id line)
gh issue comment 43 --body "_Posted by the Claude developing the **ai-maestro-chief-of-staff** (the COS role; via the shared Emasoft gh auth)._

Agent blocked: waiting for external API credentials. Assigned to human for resolution."

# Step 3: Escalate to human if needed
gh issue edit 43 --add-label "assign:human"

# Step 4: Verify
gh issue view 43 --json labels --jq '.labels[].name'
# Output: assign:human, status:blocked, priority:high
```
