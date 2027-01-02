---
name: amcos-hibernate-agent
description: "Put a remote agent to sleep, preserving its state for later resumption using AI Maestro CLI"
argument-hint: "<AGENT_NAME>"
allowed-tools: ["Bash"]
user-invocable: true
---

# Hibernate Agent Command

Put a remote agent to sleep, preserving its state for later resumption using the AI Maestro CLI.

## Usage

Use the `ai-maestro-agents-management` skill to hibernate the agent with the provided arguments.

## What This Command Does

This command hibernates an agent session. The operation:
1. Saves the agent state
2. Kills the tmux session (frees system resources)
3. Leaves the agent registered, in state `hibernated`
4. Agent can be woken later with full context preserved

## Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `AGENT_NAME` | Yes | Agent name or ID to hibernate |

## Examples

```bash
# Hibernate an agent
/amcos-hibernate-agent helper-python

# Hibernate multiple agents at end of day
/amcos-hibernate-agent frontend-ui
/amcos-hibernate-agent data-processor
```

## Hibernation vs Termination

| Aspect | Hibernate | Terminate |
|--------|-----------|-----------|
| State preserved | Yes | No |
| Can resume | Yes | No |
| Resource usage | Minimal (state file only) | None |
| State | `hibernated` (registry status `offline`) | Removed |
| Use case | Temporary pause | Permanent shutdown |

**Use hibernation when:**
- Agent not needed for a while but will be needed later
- Conserving system resources during low-activity periods
- Pausing work temporarily (e.g., end of day, lunch break)

## Hibernation Flow

```
1. Hibernate command issued for <agent>
   |
2. Agent state saved to storage
   |
3. tmux session terminated (resources freed)
   |
4. Agent state is hibernated
   |
5. Agent hibernated successfully
```

## State Preservation

When hibernated, AI Maestro preserves:
- Agent configuration and metadata
- Working directory association
- Task description and tags
- Session context for resumption

## Output Format

```
═══════════════════════════════════════════════════════════════
  Hibernating Agent: helper-python
═══════════════════════════════════════════════════════════════

  ✓ Agent state saved
  ✓ tmux session terminated
  ✓ Agent state: hibernated

═══════════════════════════════════════════════════════════════
  Agent 'helper-python' is now HIBERNATED

  Wake with: /amcos-wake-agent helper-python
═══════════════════════════════════════════════════════════════
```

## View Hibernated Agents

Run `aimaestro-agent.sh hibernation` and read the agents in state `hibernated`. The agent list has no
`hibernated` filter: hibernated and crashed agents both have the status `offline` there.

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| "Agent not found" | Agent doesn't exist | Check name with `/amcos-staff-status` |
| "Agent is already hibernated" | State check failed | Agent already sleeping |
| "Agent is not online" | Cannot hibernate offline agent | Check agent status first |

## Related Commands

- `/amcos-staff-status` - View all remote agents
- `/amcos-wake-agent` - Wake a hibernated agent
- `/amcos-terminate-agent` - Permanently terminate an agent
- `/amcos-spawn-agent` - Create a new remote agent

## CLI Reference

Full documentation: `ai-maestro-agents-management` skill
