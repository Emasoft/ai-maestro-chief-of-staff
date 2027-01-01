---
name: op-sync-registry-with-labels
description: Operation procedure for checking GitHub assignment labels against the team roster.
---

# Operation: Check Assignment Labels Against the Roster


## Contents

- [Purpose](#purpose)
- [When to Use](#when-to-use)
- [Prerequisites](#prerequisites)
- [Procedure](#procedure)
  - [Step 1: Load the Roster](#step-1-load-the-roster)
  - [Step 2: List Each Agent and Its Issues](#step-2-list-each-agent-and-its-issues)
  - [Step 3: Find Orphaned Labels](#step-3-find-orphaned-labels)
  - [Step 4: Log the Result](#step-4-log-the-result)
- [Error Handling](#error-handling)

## Purpose

Find assignment labels that name an agent no longer on the team.

The `assign:*` label is the only record of which issues an agent holds. The team
registry does not store issues, so there is no second copy to keep in step: the
only thing that can go wrong is a label left behind for an agent that is gone.

## When to Use

- Periodically (recommended: every 10 minutes during active work)
- After agent spawn or termination
- When inconsistencies are suspected
- Before generating status reports

## Prerequisites

- GitHub CLI (`gh`) installed and authenticated
- The `ai-maestro-agents-management` skill (to read the team roster)
- `jq` installed for JSON processing

## Procedure

### Step 1: Load the Roster

```bash
# Read the team roster via the ai-maestro-agents-management skill, then take
# each agent name. (Save the JSON output to /tmp/amcos-registry.json.)
AGENTS=$(jq -r ".[].name" /tmp/amcos-registry.json)
```

### Step 2: List Each Agent and Its Issues

```bash
for AGENT in $AGENTS; do
  echo "Agent: $AGENT"
  gh issue list --label "assign:$AGENT" --state open --json number --jq ".[].number" | sort
done
```

### Step 3: Find Orphaned Labels

```text
# Every assign:* label in the repo, checked against the roster from Step 1
ALL_ASSIGN_LABELS=$(gh label list --json name --jq '.[] | select(.name | startswith("assign:")) | .name')

for LABEL in $ALL_ASSIGN_LABELS; do
  AGENT_NAME=$(echo $LABEL | sed 's/assign://')
  EXISTS=$(jq -r --arg n "$AGENT_NAME" '.[] | select(.name == $n) | .name' /tmp/amcos-registry.json)

  if [ -z "$EXISTS" ]; then
    echo "WARNING: Label '$LABEL' exists but agent not in roster"
  fi
done
```

`assign:human` and `assign:orchestrator` are roles, not agents, so ignore them in
the output. For any other orphaned label, register the agent or clear the label as in
[op-terminate-agent-clear-assignments](op-terminate-agent-clear-assignments.md).

### Step 4: Log the Result

```bash
echo "Label check completed at $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> docs_dev/sync-log.txt
```

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| JSON parse error | Malformed roster output | Re-run the `ai-maestro-agents-management` skill and check AI Maestro health |
| gh rate limited | Too many API calls | Wait and retry with exponential backoff |
| Roster unreachable | AI Maestro down | Verify AI Maestro is running (the `ai-maestro-agents-management` skill errors out) |
| Agent not found | Agent not registered | Register the agent via the `ai-maestro-agents-management` skill |
