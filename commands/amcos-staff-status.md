---
name: amcos-staff-status
description: "View all remote agents with status, working directory, and tags using AI Maestro CLI"
argument-hint: "[--status active|idle|offline|deleted|all] [--format table|json|names]"
allowed-tools: ["Bash"]
user-invocable: true
---

# Staff Status Command

View all remote agents managed by AI Maestro.

## Usage

Use the `ai-maestro-agents-management` skill to list all agents with the provided arguments.

## What This Command Does

This command lists all registered agents. The operation queries:
1. Agent registry for registered agents
2. Agent status (active, idle, offline)
3. Agent metadata (tags, working directory, task)

## What This Command Shows

1. **Agent Name**: Registered agent name
2. **Status**: active, idle, offline
3. **Working Directory**: Project folder for the agent
4. **Tags**: Role/project tags assigned to the agent

## Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--status <status>` | No | Filter by status: `active`, `idle`, `offline`, `deleted`, `all` |
| `--format <format>` | No | Output format: `table` (default), `json`, `names` |
| `-q` / `--quiet` | No | Same as `--format names` |
| `--json` | No | Same as `--format json` |

## Examples

```bash
# List all agents
/amcos-staff-status

# List only agents that are running a turn
/amcos-staff-status --status active

# List agents with no session (hibernated, crashed or never woken)
/amcos-staff-status --status offline

# Get agent names only (for scripting)
/amcos-staff-status -q
# or
/amcos-staff-status --format names

# JSON output for processing
/amcos-staff-status --json
```

## Output Format (Table)

```
┌────────────────────┬──────────┬─────────────────────────────────┬──────────────────┐
│ Agent              │ Status   │ Working Directory               │ Tags             │
├────────────────────┼──────────┼─────────────────────────────────┼──────────────────┤
│ backend-api        │ active   │ ~/projects/backend              │ api, implementer │
│ frontend-dev       │ idle     │ ~/projects/frontend             │ ui, react        │
│ test-runner        │ offline  │ ~/projects/tests                │ tester           │
│ data-processor     │ offline  │ ~/projects/data                 │ worker           │
└────────────────────┴──────────┴─────────────────────────────────┴──────────────────┘
```

## Status Values

| Status | Description |
|--------|-------------|
| `active` | Agent is running a turn |
| `idle` | Agent session is up, waiting for input |
| `offline` | No session: hibernated, crashed or never woken |
| `deleted` | Agent was deleted |

The status cannot tell a hibernated agent from a crashed one. For that, run `aimaestro-agent.sh hibernation`:
it reports `running`, `hibernated`, `crashed` or `never_woken`.

## View Agent Details

For detailed information about a specific agent, use the `ai-maestro-agents-management` skill to show agent details:
- **Name**: the agent to inspect
- **Format**: `table` (default) or `json` for scripting

## Agent Details Output

```
═══════════════════════════════════════════════════════════════
  Agent: helper-python
═══════════════════════════════════════════════════════════════

  ID:           a1b2c3d4-e5f6-7890-abcd-ef1234567890
  Name:         helper-python
  Status:       active
  Program:      claude-code
  Model:        claude-sonnet-5

  Working Dir:  ~/projects/backend

  Task:         Implement user authentication module

  Tags:         implementer, python, auth

  Sessions:
    [0] helper-python (online) - tmux session

═══════════════════════════════════════════════════════════════
```

## Related Commands

- `/amcos-spawn-agent` - Create a new remote agent
- `/amcos-terminate-agent` - Terminate a remote agent
- `/amcos-hibernate-agent` - Put an agent to sleep
- `/amcos-wake-agent` - Wake a hibernated agent

## CLI Reference

Full documentation: `ai-maestro-agents-management` skill
