# AI Maestro Chief of Staff (amcos-)

**Minimum AI Maestro platform**: 0.26.0 | **Minimum Claude Code**: 2.1.139 | **Governance ruleset**: v4.x

> The plugin version is the source of truth in `.claude-plugin/plugin.json` (not
> restated here, so it cannot drift). Derived from emasoft-chief-of-staff v1.3.9,
> adapted for the AI Maestro governance ruleset (the **AI Maestro platform** min
> version 0.26.0 and the **governance ruleset** version are separate axes).

## Overview

AMCOS manages **per-team** agent lifecycle. One Chief of Staff instance exists per team -- it is NOT organization-wide. AMCOS handles staff planning, agent creation/termination, approval workflows, failure recovery, and coordinates with the team's Orchestrator (AMOA), Architect (AMAA), and Integrator (AMIA).

## Key Differences from emasoft-chief-of-staff

| Aspect | emasoft-chief-of-staff | AMCOS (this plugin) |
|--------|----------------------|---------------------|
| Scope | Organization-wide (one COS for all) | **Per-team** (one COS per team) |
| Governance | Single-manager approval | **AI Maestro governance** (GovernanceRequests, dual-manager approval) |
| Communication | Direct HTTP | **AMP messaging protocol** |
| Role system | Flat roles | **3-role governance** (manager / chief-of-staff / member) |
| Agent registry | File-based JSON | **AI Maestro CLI** (`aimaestro-teams.sh`) for team registry |
| Distribution | emasoft-plugins marketplace | **Bundled with AI Maestro v0.26.0+** |

## Communication Hierarchy

```
MANAGER (team manager)
    |
    | GovernanceRequests (approval/rejection via AMP)
    v
AMCOS (Chief of Staff) ---- one per team
    |
    |--- AMP messages --->  AMOA (Orchestrator)
    |--- AMP messages --->  AMAA (Architect)
    |--- AMP messages --->  AMIA (Integrator)
    |--- AMP messages --->  team member agents
```

- MANAGER approves/rejects AMCOS lifecycle requests
- AMCOS notifies AMOA/AMAA/AMIA after every agent lifecycle change
- All communication uses AMP (AI Maestro Protocol) messaging -- no direct HTTP

## Core Responsibilities

1. **Approval Workflows** -- Request governance approval before agent spawn/terminate/replace (sourceManager for local operations, dual-manager for cross-team)
2. **Agent Lifecycle** -- Create, hibernate, wake, terminate agents within the team scope
3. **Notification Protocols** -- Notify team agents before/after operations, wait for acknowledgment
4. **Failure Recovery** -- Detect failures, classify severity, execute recovery strategies
5. **Team Assignment** -- Assign agents to the team roster (NOT task assignment -- that is AMOA)
6. **Skill/Plugin Configuration** -- Configure agents with appropriate skills for their roles
7. **Performance Reporting** -- Report agent performance metrics to team manager

## What AMCOS Does NOT Do

- Create projects (manager only)
- Assign tasks to agents (AMOA only)
- Manage GitHub Project kanban (AMOA only)
- Make architectural decisions (AMAA only)
- Perform code review (AMIA only)
- Communicate directly with user (manager only)

## Components

### Agents (10)

| Agent | Purpose |
|-------|---------|
| `ai-maestro-chief-of-staff-main-agent` | Main COS coordinator |
| `amcos-staff-planner` | Analyze task requirements, determine staffing needs |
| `amcos-lifecycle-manager` | Agent create/terminate/hibernate/wake |
| `amcos-plugin-configurator` | Configure plugins for agents |
| `amcos-skill-validator` | Validate skill configurations |
| `amcos-resource-monitor` | Monitor system resources and limits |
| `amcos-performance-reporter` | Analyze and report agent performance |
| `amcos-recovery-coordinator` | Detect failures and coordinate recovery |
| `amcos-approval-coordinator` | Manage GovernanceRequest workflows with manager |
| `amcos-team-coordinator` | Intra-team coordination and task tracking |

### Commands (23)

#### Agent Lifecycle

| Command | Description |
|---------|-------------|
| `/amcos-staff-status` | List all team agents |
| `/amcos-spawn-agent` | Create new agent (requires governance approval) |
| `/amcos-terminate-agent` | Terminate agent (requires governance approval) |
| `/amcos-hibernate-agent` | Hibernate agent |
| `/amcos-wake-agent` | Wake hibernated agent |
| `/amcos-transfer-agent` | Transfer agent to another team (requires dual-manager approval) |

#### Plugin/Skill Management

| Command | Description |
|---------|-------------|
| `/amcos-configure-plugins` | Configure plugins for team agents |
| `/amcos-validate-skills` | Validate skill configurations |
| `/amcos-reindex-skills` | Reindex skill database |
| `/amcos-install-skill-notify` | Install skill with notification protocol |

#### Approval Workflows

| Command | Description |
|---------|-------------|
| `/amcos-request-approval` | Submit GovernanceRequest to manager |
| `/amcos-check-approval-status` | Check pending GovernanceRequest status |
| `/amcos-wait-for-approval` | Wait for governance approval response |
| `/amcos-notify-manager` | Notify manager about issues |

#### Notification Protocols

| Command | Description |
|---------|-------------|
| `/amcos-notify-agents` | Notify team agents before/after operations |
| `/amcos-wait-for-agent-ok` | Wait for agent acknowledgment |
| `/amcos-broadcast-notification` | Broadcast to multiple team agents |

#### Recovery & Health

| Command | Description |
|---------|-------------|
| `/amcos-health-check` | Check team agent health status |
| `/amcos-replace-agent` | Replace failed agent (requires governance approval) |
| `/amcos-transfer-work` | Transfer work between team agents |
| `/amcos-recovery-workflow` | Execute recovery workflow |

#### Reporting

| Command | Description |
|---------|-------------|
| `/amcos-resource-report` | Show team resource usage |
| `/amcos-performance-report` | Show team performance metrics |

### Skills (23)

| Skill | Purpose |
|-------|---------|
| `amcos-agent-spawning` | Agent spawn procedures |
| `amcos-agent-termination` | Agent terminate procedures |
| `amcos-agent-hibernation` | Agent hibernate and wake procedures |
| `amcos-agent-coordination` | Agent lifecycle coordination across team |
| `amcos-failure-detection` | Failure detection and classification |
| `amcos-recovery-execution` | Recovery strategy execution |
| `amcos-agent-replacement` | Failed agent replacement procedures |
| `amcos-emergency-handoff` | Emergency handoff during critical failures |
| `amcos-label-taxonomy` | Label taxonomy for team agent classification |
| `amcos-pre-op-notification` | Pre-operation notifications to team agents |
| `amcos-post-op-notification` | Post-operation notifications to team agents |
| `amcos-acknowledgment-protocol` | Acknowledgment collection and verification |
| `amcos-failure-notification` | Failure event notifications to team and manager |
| `amcos-onboarding` | Agent onboarding checklists and procedures |
| `amcos-performance-tracking` | Performance metrics and reporting |
| `amcos-permission-management` | GovernanceRequest approval/response workflows |
| `amcos-plugin-management` | Plugin configuration and installation |
| `amcos-prrd-trdd-kanban` | The 3 governance pillars (PRRD rules, TRDD tasks, kanban) — defers to the universal `prrd-trdd-kanban` skill in `ai-maestro-plugin` |
| `amcos-resource-monitoring` | Resource limits and monitoring |
| `amcos-skill-management` | Skill validation and reindexing |
| `amcos-staff-planning` | Staff planning and role assignment |
| `amcos-team-coordination` | Team AMP messaging and coordination |
| `amcos-transfer-management` | Cross-team agent transfer with dual-manager approval |

### Hooks (5)

| Hook | Event | Purpose |
|------|-------|---------|
| `amcos-session-start` | SessionStart | Load session memory, initialize agent tracking, check resources |
| `amcos-session-end` | SessionEnd | Save session memory and context on exit |
| `amcos-resource-check` | UserPromptSubmit | Check system resources before processing |
| `amcos-heartbeat-check` | UserPromptSubmit | Check heartbeat status of active agents |
| `amcos-stop-check` | Stop | Block exit until coordination work is complete |

## Installation

This plugin is distributed with AI Maestro v0.26.0+. No separate installation is needed.

```bash
# Start a session with the team's COS agent
claude --agent ai-maestro-chief-of-staff-main-agent
```

### Development Only

```bash
claude --plugin-dir ./ai-maestro-chief-of-staff
```

### This repo's own board (TRDD corpus)

This repository runs its own work on the 3-pillars tooling: the kanban board IS
the TRDD corpus under `design/` — run `trddgrep` from the repo root for the
board, `trddgrep next` for workable cards, `trddgrep show <id8>` for one card
(then read the whole file — the STATE block wins). Rules live in
`design/requirements/PRRD.md`; read rule text via `prrdgrep`. There is no
local `design/specs/` corpus; normative governance specs live upstream on
`Emasoft/ai-maestro@governance-rules`.

## Cross-Plugin Coordination (AMP Messaging)

All cross-plugin communication uses AMP (AI Maestro Protocol). AMCOS never calls other plugins directly.

| Target | AMP Subject Pattern | Purpose |
|--------|-------------------|---------|
| **Manager** | `governance-request.*` | Request approval for lifecycle operations; report agent status and performance |
| **AMOA** (Orchestrator) | `agent-lifecycle.*` | Notify when agent is ready for task assignment; request handoff doc generation; inform AMOA to reassign kanban tasks |
| **AMAA** (Architect) | `staffing-requirements.*` | Request architecture input for staffing decisions |
| **AMIA** (Integrator) | `deployment-coordination.*` | Coordinate deployment readiness of team agents |

## 3-Role Governance System

| Role | Permissions | Example |
|------|------------|---------|
| **Manager** | Approve/reject GovernanceRequests, create projects, direct user communication | Team manager agent |
| **Chief of Staff** | Submit GovernanceRequests, manage agent lifecycle, configure skills/plugins | AMCOS (this plugin) |
| **Member** | Execute assigned tasks, report status | AMOA, AMAA, AMIA, task agents |

Critical operations (spawn, terminate, replace) require a GovernanceRequest (sourceManager for local operations, dual-manager for cross-team). Dual-manager approval is required for cross-team agent transfers.

### Foundational security rules (R26-R40)

AMCOS internalizes the AI Maestro security-governance core, R26-R40 — normatively `design/specs/governance-spec.md` on `Emasoft/ai-maestro@governance-rules` (read from that repo, not a local path — this repo ships no specs corpus), with `docs/GOVERNANCE-RULES.md` in the same repo as provenance (the spec governs where they differ). The full per-rule table lives in the COS persona. Key invariants:

- **The MANAGER creates teams** (R29.1) — creating a team auto-spawns the COS + the **5-member base** (COS + ARCHITECT + ORCHESTRATOR + INTEGRATOR + MEMBER). The COS does not create/delete teams; it **completes & customizes** the team under a MANAGER mandate (R30), adding only extra MEMBER-titled agents.
- **5-base is invariant; incomplete teams FREEZE** (R30/R31) — a team missing any base member is frozen (only the COS active, others hibernated) until the base is complete.
- **Agents never sudo** (R32) — authorization is AID → title → portfolio token (R28); a sudo password is requested only of the USER via the UI, never held or passed by an agent.
- **Identity is immutable** (R26), the signed ledger is the source of truth (R33/R34), foreign agents/users need MAESTRO approval (R35/R40), there is one MAESTRO per host and agents obey only the active MAESTRO (R36/R37), and users (no terminal) act through an ASSISTANT agent (R38/R39).

## Validation

### Requirements/Dependencies

- AI Maestro v0.26.0+
- Claude Code v2.1.139+ (pinned for hook stability and `args` exec form — see notes below)
- External skills: `ai-maestro-agents-management` and `ai-maestro-plugin:agent-messaging` (provided by AI Maestro core)

#### Claude Code version notes

- **v2.1.139** is the floor because v2.1.136/v2.1.139 fixed `Stop` and `UserPromptSubmit` hooks failing after plugin cache cleanup (both events are wired by this plugin) and unlocked the `args: string[]` hook exec form that this plugin now uses for path-safe script invocation.
- **v2.1.143 Stop-hook block cap**: Claude Code force-ends a turn after 8 consecutive `{"decision":"block"}` returns from a Stop hook. `amcos-stop-check` returns one block per invocation, so the cap engages only when a user attempts to exit 9+ times in a row with unresolved coordination work. Override with the `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` environment variable (positive integer, or `0` to disable). `SessionEnd` still fires on force-exit, so `amcos-session-end` preserves state regardless.

```bash
cd ai-maestro-chief-of-staff
uvx --from git+https://github.com/Emasoft/claude-plugins-validation \
    --with pyyaml cpv-remote-validate plugin . --strict
```

This plugin ships **no local validator scripts** — validation always runs the
remote CPV validator (the same `--strict` gate `scripts/publish.py` enforces),
so the rules can never drift from upstream. Findings are fixed by devitalizing
or removing the offending content, never by suppressing or exempting a rule.


## Claude Code compatibility notes (Sep–Oct 2026, CC 2.1.259–2.1.287)

- **v2.1.277 AGENTS.md**: when a project has no `CLAUDE.md`, Claude Code 2.1.277+ reads `AGENTS.md` instead (configurable via `/config` → Project instructions).
- **v2.1.284/v2.1.280 model defaults**: Sonnet 5.5 (`claude-sonnet-5-5`) and Opus 5.5 (`claude-opus-5-5`) are now the CC defaults; the plugin pins no model ids, so no change needed here.
- **v2.1.275 claude.ai skill/plugin sync**: enabled skills sync to terminal sessions; opt out with `syncClaudeAiSkills: false` / `syncClaudeAiPlugins: false` in settings.json — fleet operators may see synced skills alongside amcos-* skills.
- **v2.1.265 `--plugin-dir`**: accepts a folder of plugins — point it at a folder of plugin clones for local dev.
- **v2.1.274 v2 MCP client**: default on Bedrock/Vertex/Foundry and telemetry-disabled installs; opt out with `MCP_SDK_GENERATION=v1`. The plugin ships no MCP servers.
- **v2.1.281 attribution**: `"attribution": false` in settings.json hides commit/PR attribution; older CLI versions skip a settings file holding it, so keep it in the settings object form.
