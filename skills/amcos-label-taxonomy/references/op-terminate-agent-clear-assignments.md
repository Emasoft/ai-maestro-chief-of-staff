---
name: op-terminate-agent-clear-assignments
description: Terminate agent and clear issue assignments.
---

# Operation: Terminate Agent and Clear Assignments

## Contents

- [Purpose](#purpose)
- [When to Use](#when-to-use)
- [Prerequisites](#prerequisites)
- [Procedure](#procedure)
  - [Step 1: Find All Issues Assigned to Agent](#step-1-find-all-issues-assigned-to-agent)
  - [Step 2: Remove Assignment and Update Status for Each Issue](#step-2-remove-assignment-and-update-status-for-each-issue)
  - [Step 3: Delete the Agent](#step-3-delete-the-agent)
  - [Step 4: Verify No Issues Remain Assigned](#step-4-verify-no-issues-remain-assigned)
  - [Step 5: Log Termination](#step-5-log-termination)
- [Example](#example)
- [Error Handling](#error-handling)
- [Considerations](#considerations)


## Purpose

When an agent is being terminated, clear all its issue assignments and return issues to backlog for reassignment.

## When to Use

- When AMCOS terminates an agent (completion, failure, or resource constraints)
- When agent session becomes unresponsive
- When agent is being replaced

## Prerequisites

- GitHub CLI (`gh`) installed and authenticated
- Agent name (session name) being terminated

## Procedure

### Step 1: Find All Issues Assigned to Agent

```bash
AGENT_ISSUES=$(gh issue list --label "assign:$AGENT_NAME" --json number --jq '.[].number')
echo "Issues to clear: $AGENT_ISSUES"
```

### Step 2: Remove Assignment and Update Status for Each Issue

```bash
for ISSUE in $AGENT_ISSUES; do
  gh issue edit $ISSUE --remove-label "assign:$AGENT_NAME" --add-label "status:backlog"
  echo "Cleared assignment from issue #$ISSUE"
done
```

### Step 3: Delete the Agent

Use the `amcos-agent-termination` skill, which gets the approval first and then
deletes the agent. Never set the registry status to `terminated` by hand: the
status reflects what the agent is really doing, so it follows the deletion.

### Step 4: Verify No Issues Remain Assigned

```bash
gh issue list --label "assign:$AGENT_NAME"
# Output should be empty
```

### Step 5: Log Termination

Add a comment to each cleared issue explaining the reassignment. Per PRRD G1.1, the comment body MUST begin with the self-identification line `_Posted by the Claude developing the **ai-maestro-chief-of-staff** (the COS role; via the shared Emasoft gh auth)._` followed by a blank line, then the message:

```bash
for ISSUE in $AGENT_ISSUES; do
  gh issue comment $ISSUE --body "_Posted by the Claude developing the **ai-maestro-chief-of-staff** (the COS role; via the shared Emasoft gh auth)._

Agent '$AGENT_NAME' terminated. Issue returned to backlog for reassignment."
done
```

## Example

**Scenario:** Terminate agent `implementer-1` which was assigned to issues #42 and #43.

```bash
# Step 1: Find all issues
AGENT_ISSUES=$(gh issue list --label "assign:implementer-1" --json number --jq '.[].number')

# Step 2: Clear each issue
for ISSUE in $AGENT_ISSUES; do
  gh issue edit $ISSUE --remove-label "assign:implementer-1" --add-label "status:backlog"
  echo "Cleared assignment from issue #$ISSUE"
done

# Step 3: Delete the agent with the amcos-agent-termination skill (approval first).
# Its registry entry follows; the status is never set by hand.

# Step 4: Verify
gh issue list --label "assign:implementer-1"
# Output: (empty)
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| No issues found | Agent had no assignments | Continue with Step 3 |
| Label removal fails | Network or permission issue | Retry after brief delay |
| Agent still on the roster | Termination not approved, or not finished | Complete it with the `amcos-agent-termination` skill |

## Considerations

- If agent was mid-work, consider adding `status:blocked` instead of `status:backlog`
- Document any partial work in issue comments
- Notify AMOA about freed issues for reassignment
