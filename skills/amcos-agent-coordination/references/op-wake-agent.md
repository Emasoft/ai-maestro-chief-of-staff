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
  - [Step 6: Confirm the Result](#step-6-confirm-the-result)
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

- Agent is a member of the team and its state is `hibernated`
- Hibernation state file exists at `~/.ai-maestro/agent-states/<session-name>-hibernation.json`
- AI Maestro is running locally
- The `ai-maestro-agents-management` skill is available
- The `amp-send`/`amp-inbox`/`amp-read`/`amp-reply` CLIs are available
- Sufficient resources available (check concurrent agent limit)

## Procedure

### Step 1: Verify Agent Is Hibernated

List the team and read the `State` column of the agent. The state comes from
`aimaestro-agent.sh hibernation`. Do not use the registry `status`: it reads
`offline` for a hibernated agent and for a crashed one.

```bash
uv run python scripts/amcos_team_registry.py list --team "<team>"
```

Expected state: `hibernated`. A `crashed` agent is a failure, not a sleeping agent:
handle it with the `amcos-failure-detection` skill.

Verify the state file exists at `~/.ai-maestro/agent-states/<agent-session-name>-hibernation.json`.

### Step 2: Check Resource Availability

Count the members of your team that are online, with the `ai-maestro-agents-management`
skill. The limit is 5. At the limit, hibernate another agent first.

### Step 3: Execute Wake Command

Use the `ai-maestro-agents-management` skill to wake the hibernated agent.

This resumes the suspended tmux session.

### Step 4: Verify Agent Is Responsive

Use the `ai-maestro-agents-management` skill to check that the agent is online.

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

### Step 6: Confirm the Result

There is nothing to write. The registry follows what the agent is really doing, and
`update-status` is refused by design. Confirm that the agent is awake with the
`ai-maestro-agents-management` skill.

### Step 7: Log Wake Event

`amcos_team_registry.py` has no `log` subcommand — note the wake event by
sending a team notification via `amp-send` instead.

## Checklist

Copy this checklist and track your progress:

- [ ] Verify that the agent's state is `hibernated`
- [ ] Verify hibernation state file exists
- [ ] Check resource availability (running agent count)
- [ ] Execute wake via `ai-maestro-agents-management` skill
- [ ] Verify the agent is online
- [ ] Send wake notification via `amp-send`
- [ ] Wait for agent confirmation response
- [ ] Request state restoration if needed
- [ ] Confirm the agent is awake (the registry follows by itself)
- [ ] Log wake event with timestamp

## Examples

### Example: Waking Agent for Morning Work Session

For agent `dev-frontend-bob`:

1. Verify that the state is `hibernated`:
   ```bash
   uv run python scripts/amcos_team_registry.py list --team "<team>"
   # Read the State column for dev-frontend-bob
   ```
2. Check capacity: count the team members that are online with the `ai-maestro-agents-management` skill. At 5, hibernate another agent first
3. Use the `ai-maestro-agents-management` skill to wake agent `dev-frontend-bob`
4. Use the `ai-maestro-agents-management` skill to verify that the agent is online
5. Send via the `amp-send` CLI: `amp-send dev-frontend-bob "Good Morning - Wake Notification" "You have been woken for the morning work session. Please confirm operational and restore your previous context." --type notification --priority high`
   - **Recipient**: `dev-frontend-bob`
   - **Subject**: `Good Morning - Wake Notification`
   - **Priority**: `high`
   - **Content**: type `wake-notification`, message: "You have been woken for the morning work session. Please confirm operational and restore your previous context."
6. Use the `ai-maestro-agents-management` skill to confirm that the agent is awake. Write nothing to the registry
7. Log the event (no `log` subcommand exists — send a team notification via
   `amp-send` instead): "Morning work session start."

## Error Handling

| Error | Cause | Resolution |
|-------|-------|------------|
| State is `running` | Agent is already awake | Nothing to do |
| State is `crashed` | Session ended without a clean hibernation | Use the `amcos-failure-detection` skill |
| Agent not listed in the team | Agent was terminated | Spawn new agent instead |
| State file missing | Hibernation did not save state properly | Wake without state, agent starts fresh |
| Wake command fails | tmux session corrupted | Delete and respawn agent |
| Agent not responding after wake | Claude Code instance crashed | Hibernate→wake again (R10.3, own-team); if still crashed, escalate to `op-replace-agent` (delete+create, MANAGER-gated) — never inject/kill (R42) |
| Resource limit exceeded | Too many running agents | Hibernate another agent first |
| State restoration fails | Corrupt state file | Continue without state, log incident |

## Related Operations

- [op-hibernate-agent.md](op-hibernate-agent.md) - Hibernate agent
- [op-spawn-agent.md](op-spawn-agent.md) - Spawn new agent if wake fails
- [op-update-team-registry.md](op-update-team-registry.md) - Update registry
