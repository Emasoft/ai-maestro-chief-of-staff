---
name: amcos-configure-plugins
description: "Configure plugins for an agent's project by adding, removing, or managing plugin scope"
argument-hint: "<SESSION_NAME> (--add PLUGIN | --remove PLUGIN | --list) [--scope local|project|user]"
user-invocable: true
allowed-tools: ["Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/amcos_configure_plugins.py:*)"]
---

# Configure Plugins Command

Configure plugins for a specific agent session. Add or remove plugins and manage their scope (local or project).

## Usage

```!
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/amcos_configure_plugins.py" $ARGUMENTS
```

## What This Command Does

1. **Resolves Target Agent**
   - Resolves SESSION_NAME to agent identifier via AI Maestro API
   - Verifies agent exists and is accessible
   - Retrieves agent's project directory

2. **Manages Plugin Installation**
   - Adds plugins via the core ai-maestro-plugin skills (server-mediated install + CPV security scan — R27.2/R27.3; never the Claude CLI directly)
   - Removes plugins via the same core skills (not the Claude CLI)
   - One action per invocation: `--add`, `--remove`, and `--list` are mutually exclusive

3. **Configures Plugin Scope**
   - `local`: Plugin active only for this agent (stored in .claude/settings.local.json)
   - `project`: Plugin shared across team (stored in .claude/settings.json)

4. **Reports Configuration Status**
   - Lists currently installed plugins
   - Shows plugin versions and scopes

## Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `SESSION_NAME` | Yes | Target agent session name (e.g., `libs-svg-svgbbox`) |
| `--add PLUGIN` | One of the three | Plugin name or path to add (one per invocation) |
| `--remove PLUGIN` | One of the three | Plugin name to remove (one per invocation) |
| `--list` | One of the three | List currently installed plugins without making changes |
| `--scope` | No | Installation scope: `local` (default), `project`, or `user` |

`--add`, `--remove`, and `--list` are a required mutually-exclusive group: exactly one action
per invocation. To add or remove several plugins, run the command once per plugin. There is no
enable/disable — a plugin is either installed at a scope or removed.

## Examples

### Add a plugin to an agent

```bash
/amcos-configure-plugins libs-svg-svgbbox --add perfect-skill-suggester@ai-maestro
```

### Remove a plugin

```bash
/amcos-configure-plugins helper-agent-generic --remove old-plugin
```

### Add plugin with project scope

```bash
/amcos-configure-plugins orchestrator-master --add ai-maestro-architect-agent --scope project
```

### List installed plugins

```bash
/amcos-configure-plugins libs-svg-svgbbox --list
```

### Replace a plugin (two invocations — one action per run)

```bash
/amcos-configure-plugins helper-agent-generic --remove deprecated-plugin
/amcos-configure-plugins helper-agent-generic --add new-plugin
```

## Output Example

```
╔════════════════════════════════════════════════════════════════╗
║               PLUGIN CONFIGURATION REPORT                      ║
╠════════════════════════════════════════════════════════════════╣
║ Agent: libs-svg-svgbbox                                        ║
║ Project: ~/Code/svg-bbox                                       ║
╠════════════════════════════════════════════════════════════════╣
║ ACTIONS PERFORMED                                              ║
╠════════════════════════════════════════════════════════════════╣
║ [+] Added: perfect-skill-suggester@ai-maestro (local)     ║
║ [-] Removed: old-deprecated-plugin                             ║
╠════════════════════════════════════════════════════════════════╣
║ CURRENT PLUGINS                                                ║
╠════════════════════════════════════════════════════════════════╣
║ Plugin Name                  │ Version │ Scope   │ Status      ║
║─────────────────────────────────────────────────────────────── ║
║ perfect-skill-suggester      │ 1.2.3   │ local   │ enabled     ║
║ ai-maestro-architect-agent      │ 2.0.0   │ project │ enabled     ║
║ ai-maestro-messaging-hook    │ 1.0.0   │ user    │ enabled     ║
╠════════════════════════════════════════════════════════════════╣
║ NOTE: CLI plugin changes need a session restart (see Notes)    ║
╚════════════════════════════════════════════════════════════════╝
```

## Error Conditions

| Error | Cause | Solution |
|-------|-------|----------|
| "Agent not found" | SESSION_NAME not registered in AI Maestro | Verify agent name with AI Maestro API |
| "Plugin not found" | Plugin name invalid or marketplace not added | Add marketplace first or check plugin name |
| "Permission denied" | Cannot write to agent's settings | Check file permissions |
| "Scope conflict" | Plugin already installed at different scope | Remove first, then reinstall at new scope |

## Prerequisites

- AI Maestro must be running (use `ai-maestro-agents-management` skill to verify)
- Target agent must be registered in AI Maestro
- For marketplace plugins: marketplace must be added first

## Notes

- **RESTART REQUIRED (CLI path)**: plugin changes made through a terminal CLI command do not apply to the already-running session — restart that session to pick them up. The interactive `/plugin` dialog is different: its changes apply when the menu closes (Claude Code 2.1.268+), no restart needed
- This command sends a notification to the target agent about plugin changes
- The `--scope project` setting affects the `.claude/settings.json` which is version-controlled

## Related Commands

- `/amcos-validate-skills` - Validate skills for an agent
- `/amcos-reindex-skills` - Trigger PSS reindex for an agent
- `/amcos-staff-status` - Check staff and orchestration status
