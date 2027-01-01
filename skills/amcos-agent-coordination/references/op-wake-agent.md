---
operation: wake-agent
parent-skill: amcos-agent-coordination
parent-plugin: ai-maestro-chief-of-staff
version: 1.0.0
---

# Wake Hibernated Agent


## Contents

- [When to Use](#when-to-use)
- [Prerequisites](#prerequisites)
- [Procedure](#procedure)
  - [Step 1: Verify Agent Is Hibernated](#step-1-verify-agent-is-hibernated)
  - [Step 2: Check Resource Availability](#step-2-check-resource-availability)
  - [Step 3: Execute Wake Command](#step-3-execute-wake-command)
  - [Step 4: Verify Agent Is Responsive](#step-4-verify-agent-is-responsive)
  - [Step 5: Restore State (If Needed)](#step-5-restore-state-if-needed)
  - [Step 6: Update Team Registry](#step-6-update-team-registry)
  - [Step 7: Log Wake Event](#step-7-log-wake-event)
- [Checklist](#checklist)
- [Examples](#examples)
  - [Example: Waking Agent for Morning Work Session](#example-waking-agent-for-morning-work-session)
- [Error Handling](#error-handling)
- [Related Operations](#related-operations)

## When to Use

- New work available for a hibernated agent
- Start of work day (scheduled wake)
- Resource availability allows resuming agents
- Urgent task requires previously hibernated capability
- User explicitly requests agent wake

## Prerequisites

- Agent exists in team registry with status "hibernated"
- Hibernation state file exists at `~/.ai-maestro/agent-states/<session-name>-hibernation.json`
- AI Maestro is running locally
- The `ai-maestro-agents-management` skill is available
- The `amp-send`/`amp-inbox`/`amp-read`/`amp-reply` CLIs are available
- Sufficient resources available (check concurrent agent limit)

## Procedure

### Step 1: Verify Agent Is Hibernated

Check the agent's status in the team registry:

`list` only supports `--team` (no `--filter-name`/`--show-status`) — list the
team and read the agent's status from the output:

```bash
uv run python scripts/amcos_team_registry.py list --team "<team>"
```

Expected: status = "hibernated"

Verify the state file exists at `~/.ai-maestro/agent-states/<agent-session-name>-hibernation.json`.

### Step 2: Check Resource Availability

`list` has no `--filter-status`/`--count` — list the team and count "running"
entries yourself:

```bash
RUNNING_COUNT=$(uv run python scripts/amcos_team_registry.py list --team "<team>" | awk '$NF=="running"' | wc -l)
MAX_AGENTS=5

if [ "$RUNNING_COUNT" -ge "$MAX_AGENTS" ]; then
  echo "WARNING: At max capacity. Hibernate another agent first."
  exit 1
fi
```

### Step 3: Execute Wake Command

Use the `ai-maestro-agents-management` skill to wake the hibernated agent.

This resumes the suspended tmux session.

### Step 4: Verify Agent Is Responsive

Use the `ai-maestro-agents-management` skill to check the agent's status. Expected status: running.

Then send via the `amp-send` CLI: `amp-send <target-session> "Wake Confirmation" "<message>" --type notification --priority high`
- **Recipient**: the target agent session name
- **Subject**: `Wake Confirmation`
- **Priority**: `high`
- **Content**: type `wake-notification`, informing the agent it has been woken from hibernation and asking it to confirm it is operational

**Verify**: confirm message delivery via `amp-send`'s output (message id).

Wait for confirmation response.

### Step 5: Restore State (If Needed)

If the agent needs context restoration, send via the `amp-send` CLI: `amp-send <target-session> "State Restoration" "<message>" --type request --priority high`
- **Recipient**: the target agent session name
- **Subject**: `State Restoration`
- **Priority**: `high`
- **Content**: type `request`, asking the agent to restore its state from `~/.ai-maestro/agent-states/<session-name>-hibernation.json`

**Verify**: confirm message delivery via `amp-send`'s output (message id).

### Step 6: Update Team Registry

There is nothing to write. The registry status follows what the agent is really
doing, and `update-status` is refused by design. Confirm that it shows `running`:

```bash
uv run python scripts/amcos_team_registry.py list --team "<team>"
```

### Step 7: Log Wake Event

`amcos_team_registry.py` has no `log` subcommand — note the wake event by
sending a team notification via `amp-send` instead.

## Checklist

Copy this checklist and track your progress:

- [ ] Verify agent is in "hibernated" status
- [ ] Verify hibernation state file exists
- [ ] Check resource availability (running agent count)
- [ ] Execute wake via `ai-maestro-agents-management` skill
- [ ] Verify agent status is "running"
- [ ] Send wake notification via `amp-send`
- [ ] Wait for agent confirmation response
- [ ] Request state restoration if needed
- [ ] Update team registry to "running"
- [ ] Log wake event with timestamp

## Examples

### Example: Waking Agent for Morning Work Session

For agent `dev-frontend-bob`:

1. Verify hibernated status:
   ```bash
   uv run python scripts/amcos_team_registry.py list --team "<team>"
   # Read status for dev-frontend-bob from the output
   ```
2. Check capacity:
   ```bash
   RUNNING=$(uv run python scripts/amcos_team_registry.py list --team "<team>" | awk '$NF=="running"' | wc -l)
   echo "Currently running: $RUNNING / 5"
   ```
3. Use the `ai-maestro-agents-management` skill to wake agent `dev-frontend-bob`
4. Use the `ai-maestro-agents-management` skill to verify status is "running"
5. Send via the `amp-send` CLI: `amp-send dev-frontend-bob "Good Morning - Wake Notification" "You have been woken for the morning work session. Please confirm operational and restore your previous context." --type notification --priority high`
   - **Recipient**: `dev-frontend-bob`
   - **Subject**: `Good Morning - Wake Notification`
   - **Priority**: `high`
   - **Content**: type `wake-notification`, message: "You have been woken for the morning work session. Please confirm operational and restore your previous context."
6. Confirm that the registry now shows `running`: `uv run python scripts/amcos_team_registry.py list --team "<team>"`
7. Log the event (no `log` subcommand exists — send a team notification via
   `amp-send` instead): "Morning work session start."

## Error Handling

| Error | Cause | Resolution |
|-------|-------|------------|
| Agent not found in hibernated status | Agent was terminated or never hibernated | Spawn new agent instead |
| State file missing | Hibernation did not save state properly | Wake without state, agent starts fresh |
| Wake command fails | tmux session corrupted | Delete and respawn agent |
| Agent not responding after wake | Claude Code instance crashed | Hibernate→wake again (R10.3, own-team); if still crashed, escalate to `op-replace-agent` (delete+create, MANAGER-gated) — never inject/kill (R42) |
| Resource limit exceeded | Too many running agents | Hibernate another agent first |
| State restoration fails | Corrupt state file | Continue without state, log incident |

## Related Operations

- [op-hibernate-agent.md](op-hibernate-agent.md) - Hibernate agent
- [op-spawn-agent.md](op-spawn-agent.md) - Spawn new agent if wake fails
- [op-update-team-registry.md](op-update-team-registry.md) - Update registry
