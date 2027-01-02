# AGENT_OPERATIONS.md - AMCOS Chief of Staff

**Version**: 2.13.0 | **Last Updated**: 2026-06-11
**Operational reference** for AMCOS (AI Maestro Chief of Staff) agent-lifecycle operations (spawn / hibernate / wake / terminate / messaging).
**SCOPE**: TEAM-SCOPED. Each AMCOS instance manages exactly ONE team and guards the team boundary (R6 v3).
**Distribution**: Bundled with AI Maestro v0.26.0+.

> **Scope note.** This document covers AMCOS *agent-lifecycle operations*. The authoritative **task workflow / kanban model** lives in [FULL_PROJECT_WORKFLOW.md](FULL_PROJECT_WORKFLOW.md) and [ROLE_BOUNDARIES.md](ROLE_BOUNDARIES.md), and the runtime source of truth is the TRDD `column:` pipeline (universal `prrd-trdd-kanban` skill in `ai-maestro-plugin`; the per-team `amcos-prrd-trdd-kanban` skill defers to it). Do not treat the kanban summary in §15 as a competing model — it points back to those.
>
> **Corrected fleet model (R6 v3).** The COS guards the **team boundary** and is the sole entry/exit point between its team and the governance layer; the MANAGER reaches team-internal agents only via the COS. Inside the team, ORCHESTRATOR ⇄ ARCHITECT / INTEGRATOR / MEMBER are DIRECT edges. The three in-team dialog loops (comprehension handshake before coding, in-dev blocker dialog, pre-PR "done?" gate) are ORCHESTRATOR-owned and the COS never relays them. The **INTEGRATOR** owns the column → `complete` flip; nobody self-marks completed.

---

## 1. Session Naming Convention

**Format**: `<project>-<role>[-<instance>]`, as defined in [TEAM_REGISTRY_SPECIFICATION.md](TEAM_REGISTRY_SPECIFICATION.md#agent-naming-convention)

**Critical Rules**:
- Session name = AI Maestro registry identity (how agents message each other)
- Must be unique across all running agents
- Session name is used when creating an agent via the `ai-maestro-agents-management` skill
- Session name determines the tmux session name
- Session name must be valid for both tmux and AI Maestro (alphanumeric, hyphens, underscores only)

**Names by Role**:
| Role | Session Name | Example |
|------|--------------|---------|
| Orchestrator | `<project>-orchestrator` | `svgbbox-orchestrator` |
| Architect | `<project>-architect` | `svgbbox-architect` |
| Integrator | `<project>-integrator` | `svgbbox-integrator` |
| Programmer | `<project>-impl-<instance>` | `svgbbox-impl-01` |
| Chief of Staff | `cos-<team>` when the server creates it with the team | `cos-svgbbox-library-team` (the examples below use `amcos-chief-of-staff-one`) |
| Manager | no rule here; read `managerName` from `aimaestro-governance.sh status` | `amama-assistant-manager` |

---

## 2. AI Maestro Governance

> **Runtime governance**: These rules are a local reference. The authoritative source is the `team-governance` skill, consulted at runtime. Plugins MUST NOT hardcode governance rules, permission matrices, or role restrictions.

### 2.1 Team Scope

AMCOS is a **per-team** Chief of Staff. Each AMCOS instance:
- Manages exactly ONE team
- Has authority only over agents assigned to its team
- Cannot spawn, hibernate, or terminate agents belonging to other teams
- Cannot reassign agents to other teams without a GovernanceRequest

### 2.2 Communication Restrictions

AMCOS can only send messages to:

| Target | Allowed | Example |
|--------|---------|---------|
| MANAGER (parent) | Yes | `amama-assistant-manager` |
| Other COS agents | Yes | `amcos-chief-of-staff-two` |
| Own team members | Yes | `svgbbox-orchestrator`, `svgbbox-impl-01` |
| Unassigned agents | Yes | Agents not yet assigned to any team |
| Other teams' agents | **No** | Must use GovernanceRequest |
| MAINTAINER / AUTONOMOUS (governance layer) | **No** | Route via MANAGER |

**Boundary role (R6 v3):** the COS being able to message its own team members does NOT make it the in-team router. It is the team-layer gateway — the sole bridge between the team and the governance layer (MANAGER). The ORCHESTRATOR's three dialog loops and the ORCH⇄ARCH⇄INT⇄MEMBER coordination are DIRECT team-layer edges the COS does not relay. The COS forwards proposals/escalations up to MANAGER and relays MANAGER verdicts back down.

### 2.3 GovernanceRequest

Cross-team operations require a GovernanceRequest sent to the MANAGER:

| Operation | Requires GovernanceRequest |
|-----------|---------------------------|
| Message agent in another team | Yes |
| Borrow agent from another team | Yes |
| Share resources across teams | Yes |
| Spawn agent for own team | Yes (sourceManager only) |
| Message own team members | No |

Ask with the approval script. It finds the MANAGER, sends the message and records the request; do not write the message yourself:

```bash
uv run python scripts/amcos_approval_manager.py create --type <operation> --scope cross-team \
  --agent <target-agent-or-team> --reason "<what and why>"
```

---

## 3. Plugin Paths

**Environment Variables**:
- `${CLAUDE_PLUGIN_ROOT}` - Set by Claude Code when plugin loaded via `--plugin-dir`
- `${CLAUDE_PROJECT_DIR}` - Working directory of the Claude Code session
- AI Maestro API endpoint is configured automatically by AI Maestro and accessed via the `amp-*` CLIs (`amp-send`, `amp-inbox`, `amp-read`, `amp-reply`)

**Path Resolution**:
```bash
# Current plugin (loaded by this agent)
${CLAUDE_PLUGIN_ROOT}
# Example: ~/agents/amcos-chief-of-staff-one/.claude/plugins/ai-maestro-chief-of-staff

# Sibling plugins (in same parent directory)
${CLAUDE_PLUGIN_ROOT}/../<plugin-name>
# Example: ~/agents/amcos-chief-of-staff-one/.claude/plugins/ai-maestro-orchestrator-agent

# Agent local plugins directory
~/agents/<session-name>/.claude/plugins/<plugin-name>/
```

**Plugin Sources**:
| Context | Plugin Source |
|---------|--------------|
| **AI Maestro Distribution** | `~/.claude/plugins/cache/ai-maestro/<plugin-name>/<version>/` |
| **Agent Local** | `~/agents/<session-name>/.claude/plugins/<plugin-name>/` |

**CRITICAL**: AMCOS installs plugins from the AI Maestro distribution cache (`~/.claude/plugins/cache/ai-maestro/`) to the agent's local `.claude/plugins/` folder.

---

## 4. Agent Directory Structure (FLAT)

**Architecture**: FLAT (no nesting, all agents at same level)

```
~/agents/
├── amcos-chief-of-staff-one/
│   └── .claude/
│       └── plugins/
│           └── ai-maestro-chief-of-staff/
│               ├── .claude-plugin/
│               │   └── plugin.json
│               ├── agents/
│               ├── skills/
│               ├── commands/
│               └── hooks/
├── svgbbox-orchestrator/
│   └── .claude/
│       └── plugins/
│           └── ai-maestro-orchestrator-agent/
│               ├── .claude-plugin/
│               │   └── plugin.json
│               ├── agents/
│               ├── skills/
│               ├── commands/
│               └── hooks/
├── svgbbox-architect/
│   └── .claude/
│       └── plugins/
│           └── ai-maestro-architect-agent/
│               └── ...
├── svgbbox-integrator/
│   └── .claude/
│       └── plugins/
│           └── ai-maestro-integrator-agent/
│               └── ...
├── svgbbox-impl-01/
│   └── .claude/
│       └── plugins/
│           └── ai-maestro-programmer-agent/
│               └── ...
└── amama-assistant-manager/
    └── .claude/
        └── plugins/
            └── ai-maestro-assistant-manager-agent/
                └── ...
```

**Why FLAT?**:
- Each agent is an independent Claude Code session
- No parent-child relationship in file system
- Communication happens via AI Maestro messaging, not file system
- Easier to manage, monitor, and terminate individual agents

---

## 5. Spawn Procedure

### 5.1 Copy Plugin First

**CRITICAL**: Always copy plugin to agent's local directory before spawning!

The plugin must be copied from the AI Maestro distribution cache to the agent's local `.claude/plugins/` directory:
- **Source**: `$HOME/.claude/plugins/cache/ai-maestro/<plugin-name>/<latest-version>/`
- **Destination**: `$HOME/agents/<session-name>/.claude/plugins/<plugin-name>/`

**Verify**: the copied plugin contains `.claude-plugin/plugin.json`.

### 5.2 Spawn Command

Use the `ai-maestro-agents-management` skill to create a new agent:
- **Name**: `<project>-<role>[-<instance>]` (the session name)
- **Directory**: `$HOME/agents/<session-name>` (the working directory)
- **Task**: task description for the agent
- **Program args**: include standard Claude Code flags plus `--plugin-dir` and `--agent`

**Required parameters**:
| Parameter | Purpose |
|-----------|---------|
| Name | Session name (also AI Maestro registry identity) |
| Directory | Agent's working directory |
| Task | Initial task prompt |
| `--dangerously-skip-permissions` | Auto-approve file operations |
| `--chrome` | Enable Chrome DevTools MCP |
| `--add-dir /tmp` | Add /tmp to accessible directories |
| `--plugin-dir` | Path to the plugin to load |
| `--agent` | Agent definition file to use |

**Verify**: `aimaestro-agent.sh hibernation` shows the new agent as `running`.

### 5.3 Role to Plugin/Agent Mapping

> **Runtime governance**: These role-to-plugin mappings are a local reference. The authoritative source is the `team-governance` skill, consulted at runtime. For custom or specialized agent types, route to Haephestos v2 (the agent creation helper) instead of using predefined role mappings.

| Role | Plugin | --agent Flag | Session Name |
|------|--------|--------------|--------------|
| Chief of Staff | `ai-maestro-chief-of-staff` | `ai-maestro-chief-of-staff-main-agent` | see section 1 |
| Orchestrator | `ai-maestro-orchestrator-agent` | `ai-maestro-orchestrator-agent-main-agent` | `<project>-orchestrator` |
| Architect | `ai-maestro-architect-agent` | `ai-maestro-architect-agent-main-agent` | `<project>-architect` |
| Integrator | `ai-maestro-integrator-agent` | `ai-maestro-integrator-agent-main-agent` | `<project>-integrator` |
| Manager | `ai-maestro-assistant-manager-agent` | `ai-maestro-assistant-manager-agent-main-agent` | see section 1 |
| Programmer | `ai-maestro-programmer-agent` | `ai-maestro-programmer-agent-main-agent` | `<project>-impl-<instance>` |

### 5.4 Example: Spawn Orchestrator

1. Copy `ai-maestro-orchestrator-agent` plugin from AI Maestro distribution cache to `$HOME/agents/svgbbox-orchestrator/.claude/plugins/ai-maestro-orchestrator-agent/`
2. Use the `ai-maestro-agents-management` skill to create a new agent:
   - **Name**: `svgbbox-orchestrator`
   - **Directory**: `$HOME/agents/svgbbox-orchestrator`
   - **Task**: "Orchestrate development of svgbbox library features"
   - **Plugin**: `ai-maestro-orchestrator-agent`
   - **Agent**: `ai-maestro-orchestrator-agent-main-agent`

**Verify**: `aimaestro-agent.sh hibernation` shows `svgbbox-orchestrator` as `running`.

### 5.5 Example: Spawn Programmer

1. Copy `ai-maestro-programmer-agent` plugin from AI Maestro distribution cache to `$HOME/agents/svgbbox-impl-01/.claude/plugins/ai-maestro-programmer-agent/`
2. Use the `ai-maestro-agents-management` skill to create a new agent:
   - **Name**: `svgbbox-impl-01`
   - **Directory**: `$HOME/agents/svgbbox-impl-01`
   - **Task**: "Implement authentication module for svgbbox library"
   - **Plugin**: `ai-maestro-programmer-agent`
   - **Agent**: `ai-maestro-programmer-agent-main-agent`

**Verify**: `aimaestro-agent.sh hibernation` shows `svgbbox-impl-01` as `running`.

---

## 6. Wake Procedure (Hibernated Agent)

**When to use**: Agent was hibernated (tmux session exists but detached)

Use the `ai-maestro-agents-management` skill to wake the agent:
- **Name**: the session name of the hibernated agent

**What happens**:
- The `--continue` flag is internally added to Claude Code
- Reattaches to existing tmux session
- Claude Code resumes from last state
- Agent reconnects to the agent registry

**Verify**: `aimaestro-agent.sh hibernation` shows the agent as `running`, and tmux session is running.

---

## 7. Hibernate Procedure

**When to use**: Temporarily pause agent, preserve state

Use the `ai-maestro-agents-management` skill to hibernate the agent:
- **Name**: the session name of the agent to hibernate

**What happens**:
- Detaches from tmux session (session continues running)
- Agent remains registered in the agent registry
- Can be woken later

**Difference from Terminate**:
| Action | Tmux Session | Registry | State |
|--------|--------------|----------|-------|
| **Hibernate** | Detached | Registered | Preserved |
| **Terminate** | Killed | Unregistered | Lost |

---

## 8. Terminate Procedure

**When to use**: Permanently stop agent, clean up resources

Use the `ai-maestro-agents-management` skill to terminate (delete) the agent:
- **Name**: the session name of the agent to terminate
- **Confirm**: required to prevent accidental termination
- **Force**: optional, forcefully kill tmux session if graceful stop fails

**What happens**:
- Claude Code session stopped
- Tmux session killed
- Agent unregistered from the agent registry
- Working directory preserved (not deleted)

**CRITICAL**: Always terminate agents when work is complete to avoid:
- Resource leaks (CPU, memory)
- Agent registry clutter
- Orphaned tmux sessions

---

## 9. Plugin Mutual Exclusivity

**CRITICAL RULE**: Each Claude Code instance can only have ONE role plugin loaded at a time!

**Why?**:
- Plugin hooks can conflict (duplicate PreToolUse, PostToolUse, etc.)
- Skill namespaces can collide
- Command namespaces can collide
- Agent definitions can conflict

**Implications**:
- CANNOT load `ai-maestro-chief-of-staff` + `ai-maestro-orchestrator-agent` in same session
- CANNOT reference skills from other plugins (e.g., Integrator skill in Orchestrator session)
- MUST spawn separate agent with correct plugin for cross-role operations
- MUST use AI Maestro messaging for cross-plugin communication

**Self-Contained Plugins**:
Each plugin must include all skills, commands, agents, and hooks needed for that role.

**Cross-Plugin Communication**: AI Maestro messages ONLY!

---

## 10. Inter-Agent Messaging

All messaging operations use the `amp-*` CLIs. Never call the AI Maestro API directly.

### 10.1 Send Message

Send via the `amp-send` CLI: `amp-send <recipient> "<subject>" "<message>" --type T --priority P`:
- **Recipient**: the target agent session name
- **Subject**: descriptive subject line
- **Content**: structured message with type and body
- **Priority**: `normal`, `high`, or `urgent`
- **Type**: `request`, `response`, or `notification`

**Priority Levels**:
| Priority | Use Case | Example |
|----------|----------|---------|
| `normal` | Regular updates, progress reports | "Task completed successfully" |
| `high` | Action required, important info | "Need input on architecture decision" |
| `urgent` | Blocking issue, immediate attention | "Critical bug found in production" |

**Content Types**:
| Type | Use Case | Example |
|------|----------|---------|
| `request` | Ask agent to do something | "Please review PR #42" |
| `response` | Reply to a request | "PR #42 approved" |
| `notification` | Inform about event | "Tests completed, 3 failures" |

### 10.2 Check Inbox / Mark Read

Use `amp-inbox` to list unread messages and `amp-read <message-id>` to read (and mark read) one.

### 10.3 Message Workflow Example

1. **AMCOS sends task to Orchestrator** via `amp-send`:
   - Recipient: `svgbbox-orchestrator` | Subject: "Implement Feature X" | Priority: `high`

2. **Orchestrator acknowledges** via `amp-reply`:
   - Recipient: `amcos-chief-of-staff-one` | Subject: "Re: Implement Feature X" | Priority: `normal`

3. **Orchestrator reports completion** via `amp-send`:
   - Recipient: `amcos-chief-of-staff-one` | Subject: "Re: Implement Feature X" | Priority: `normal`

---

## 11. Skill References

### 11.1 Correct Format

Reference skills by folder name only:
```
See skill: amcos-agent-spawning
```

In commands/agents, use just the skill name:
```yaml
skills:
  - amcos-agent-spawning
  - amcos-team-coordination
```

### 11.2 Rules

- NEVER use file paths to reference skills
- NEVER reference other plugins' skills from an AMCOS session
- Claude Code resolves skill names using the plugin's `skills/` directory and folder names

---

## 12. AMCOS-Specific Responsibilities

### 12.1 Creation

**AMCOS is created by the MANAGER only!**

- User interacts with MANAGER first
- MANAGER assesses if task requires orchestration
- MANAGER spawns AMCOS for complex multi-agent coordination within a team

### 12.2 Agent Creation Authority

> **Runtime governance**: These creation authority rules are a local reference. The authoritative source is the `team-governance` skill, consulted at runtime. For custom or specialized agent types, route to Haephestos v2 (the agent creation helper) instead of using predefined role mappings.

**AMCOS creates** (within its team only):
| Role | Session Name |
|------|--------------|
| Orchestrator | `<project>-orchestrator` |
| Architect | `<project>-architect` |
| Integrator | `<project>-integrator` |
| Programmer | `<project>-impl-<instance>` |

**AMCOS does NOT create**:
- Manager - Only user creates Manager
- Other AMCOS instances - Only Manager creates AMCOS

**Implementer Category**: "Implementer" is an umbrella term for all agents that produce concrete deliverables. The Programmer is the first implementer role. Future implementer roles (each with its own plugin) may include: Documenter, 2D Artist, 3D Artist, Video Maker, Sound FX Artist, Music Maker, UI Designer, Copywriter, Interactive Storytelling, Marketing, App Store Optimization, SEO, and Financial agents.

### 12.3 Session Naming Responsibility

**AMCOS chooses unique session names** for all agents it creates:
```bash
# Format: <project>-<role>[-<instance>]
svgbbox-orchestrator
svgbbox-architect
svgbbox-integrator
svgbbox-impl-01
svgbbox-impl-02
```

**Uniqueness Check**: Before spawning, use the `ai-maestro-agents-management` skill to list all agents and verify the chosen session name is not already in use. If the name exists, use the next instance number.

### 12.4 Lifecycle Management

- **Monitor agent health**: Check agent status, heartbeat, message backlog, last activity (every 5 min)
- **Hibernate idle agents**: If idle for 30+ minutes with no pending tasks
- **Terminate completed agents**: After work is done and verified

All operations use the `ai-maestro-agents-management` skill.

### 12.5 Team Completion vs Task Delegation Flow

The MANAGER **creates the team** + the COS + the 5 base members (R29.1); the COS then **completes & customizes** it (adding/configuring any missing base member + extra MEMBERs, under a MANAGER mandate — R30). The COS does NOT delegate the *tasks* — the ORCHESTRATOR does, directly. Keep the two flows distinct:

```
LIFECYCLE (COS owns):                  TASK WORK (ORCH owns, direct):
User Request
     |
   MANAGER
     | creates the team + COS + 5 base members (R29.1)
   AMCOS (Chief of Staff) [TEAM-SCOPED]
     | completes + customizes under a mandate (R30):
     +-- Orchestrator                       ARCHITECT ⇄ ORCHESTRATOR ⇄ INTEGRATOR
     +-- Architect                                         ⇅
     +-- Integrator                                     MEMBER(s)
     +-- Member(s)                          loops (A) handshake, (B) blocker, (C) pre-PR
                                            — all direct; COS does not relay them.
                                            INTEGRATOR owns the `complete` flip.
```

After the team is created (MANAGER) and completed (COS), the COS guards the boundary; the ORCHESTRATOR runs the in-team work via direct edges.

**AMCOS coordination responsibilities**:
1. Assess task complexity and requirements
2. Choose which agents to spawn
3. Assign unique session names with `amcos-` prefix
4. Copy plugins from AI Maestro distribution cache to agent directories
5. Spawn agents with appropriate flags
6. Send initial task prompts via AI Maestro messaging
7. Monitor agent progress and health
8. Coordinate cross-agent communication (within team scope)
9. Hibernate idle agents
10. Terminate completed agents
11. Report final results back to MANAGER

---

## 13. Troubleshooting

| Symptom | Check | Fix |
|---------|-------|-----|
| Agent won't spawn | Session name exists? Plugin at path? Claude binary accessible? | Use unique name; verify `.claude-plugin/plugin.json` exists |
| Agent can't find skills | Skill folder exists in plugin? Folder name matches reference? | Use skill folder name only, no paths |
| Cross-plugin skill fails | Referencing another plugin's skill | Spawn separate agent with correct plugin; use messaging |
| Hook conflicts | Multiple `--plugin-dir` flags | Load only ONE role plugin per agent |
| Messages not received | Agent registered? Messaging hook in `hooks.json`? | Verify registration; check hook configuration |
| Cross-team message blocked | Recipient in another team | Submit GovernanceRequest to MANAGER |

---

## 14. Quick Reference

All operations use intent-based skill references:

| Operation | Skill | Intent |
|-----------|-------|--------|
| **Spawn agent** | `ai-maestro-agents-management` | Create a new agent with name, directory, task, and plugin |
| **Wake agent** | `ai-maestro-agents-management` | Wake a hibernated agent by name |
| **Hibernate agent** | `ai-maestro-agents-management` | Hibernate an agent by name |
| **Terminate agent** | `ai-maestro-agents-management` | Delete an agent by name (with confirmation) |
| **List agents** | `ai-maestro-agents-management` | List all registered agents with status |
| **Check agent health** | `ai-maestro-agents-management` | Check health status for an agent |
| **Send message** | `amp-send` | Send message to a recipient with subject, content, and priority |
| **Check inbox** | `amp-inbox` | Check for unread messages |
| **Mark read** | `amp-read` | Read a message (marks it read) |

---

## 15. Kanban — pointer to the canonical model

> **The task lifecycle is NOT owned by the COS and is not defined here.** The
> authoritative model is the TRDD `column:` pipeline; see
> [FULL_PROJECT_WORKFLOW.md → "Kanban — the canonical TRDD `column:` pipeline"](FULL_PROJECT_WORKFLOW.md)
> and the runtime granular `ama-*` skills (`ai-maestro-plugin` >= 3.0.0 —
> `ama-trdd-transition` et al., which replaced the monolithic
> `prrd-trdd-kanban`), which the per-team `amcos-prrd-trdd-kanban` skill defers to.

What the COS needs to know operationally:

- A task is a TRDD; its `column:` advances `backburner → approval → design → design_ai_review → design_human_review → todo → verify_assumptions → plan → dispatch → dev → testing → ai_review → human_review → complete`, then a **project-type-specific** release (`publish`→`published` for tools/libraries/apps, `deploy`→`live`→`live_auditing` for services). `blocked`, `failed`, and `superseded` are the exception states.
- **The INTEGRATOR (AMIA) owns the column → `complete` flip** (validates the merged PR satisfies the TRDD). The ORCHESTRATOR drives the working transitions and the three in-team dialog loops but does NOT flip to `complete`; the COS owns no column at all.
- The COS only touches **labels** it is responsible for (see `amcos-label-taxonomy`): it sets `status:blocked` when pausing/blocking work and `status:pending` when a blocker clears. The board itself **mirrors the 19-stage `column:` pipeline above 1:1** plus the `blocked`/`failed`/`superseded` exception lanes — NOT a projection (the v2.20.0 8-column model was superseded by the MANAGER's ai-maestro#2 decision (a); canonical set in the `amcos-prrd-trdd-kanban` skill); the `status:*` labels the COS sets are a separate, coarser layer (not 1:1 with these lanes).

---

## 16. Scripts Reference

| Script | Purpose |
|--------|---------|
| `scripts/amcos_resource_check.py` | Resource availability checking |
| `scripts/amcos_heartbeat_check.py` | Agent heartbeat monitoring |
| `scripts/amcos_team_registry.py` | Team registry management |
| `scripts/amcos_download.py` | Plugin download utility |

> **Note**: This section lists key hook and utility scripts. The other scripts are in the `scripts/` directory. Agents are hibernated, woken and deleted with the `ai-maestro-agents-management` skill, and other messages are sent with the `amp-*` CLIs. Two scripts do more: `amcos_team_registry.py add-agent` registers a new agent in a team, and `amcos_approval_manager.py` sends approval requests to the MANAGER.

---

**END OF DOCUMENT**
