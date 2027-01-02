---
name: amcos-agent-coordination
description: Use when managing team registry, inter-agent messaging, role boundaries, or sub-agent delegation. Trigger with team coordination tasks. Loaded by ai-maestro-chief-of-staff-main-agent
user-invocable: false
license: Apache-2.0
compatibility: Requires AI Maestro installed.
metadata:
  author: Emasoft
  version: 1.0.0
context: fork
background: false
agent: ai-maestro-chief-of-staff-main-agent
---

# Agent Coordination

## Overview

Manages team registry, messaging, role boundaries, and delegation.

## Prerequisites

- AI Maestro running with the `amp-send`/`amp-inbox`/`amp-read`/`amp-reply` CLIs
- Registry via `aimaestro-teams.sh show <team-id>` (team object includes its agents)
- Script: `uv run python scripts/amcos_team_registry.py`

## Instructions

1. Identify the coordination action needed (registry, messaging, delegation)
2. Execute the action using the appropriate procedure below
3. Verify the result and update team registry
4. Log the operation and notify affected agents

### Team Registry

Commands: `create`, `add-agent`, `remove-agent`, `list`, `kanban-velocity`. An agent's status is never set by hand: it follows hibernate, wake and delete

**Steps:** Identify type -> Execute -> Verify via `list`

### Inter-Agent Messaging

Send via the `amp-send` CLI: `amp-send <recipient> "<subject>" "<message>" --type T --priority P`. Always use FULL session names (e.g., `amoa-svgbbox-orchestrator`).

**Message types:** `role-assignment`, `project-assignment`, `task-delegation`, `status-request`, `status-report`, `team-notification`, `hibernation-warning`, `wake-notification`, `registry-update`

**Standards:** Include `from` field. Acknowledge role assignments. Retry 3x before escalating.

### Role Boundaries (CRITICAL)

- AMCOS is TEAM-SCOPED (one per team)
- AMCOS CREATES agents and ASSIGNS to teams
- AMCOS does NOT assign tasks (AMOA's job)
- AMCOS does NOT manage kanban (AMOA's job)
- AMCOS does NOT create projects (AMAMA's job)
- AMCOS NEVER spawns a copy of itself

### Agent vs Sub-Agent

| Term | Definition |
|------|------------|
| **Agent** | Separate process in own tmux session. Own context, hibernates/terminates independently. |
| **Sub-agent** | Spawned via Task tool inside parent. Shares context, terminates with parent. |

### Cross-Host Awareness

Remote ops require GovernanceRequest + ConfigOperationType. Messages route via API.

### Workflow Checklists

See the workflow checklists in Resources for agent lifecycle procedures.

## Output

Registry update -> state reflected. Message -> delivery confirmed. Role assignment -> acknowledged.

## Error Handling

| Issue | Resolution |
|-------|-----------|
| Maestro unavailable | File-based fallback, retry 30s |
| Delivery fails | Retry 3x/10s, escalate to AMAMA |
| Registry fails | Retry 3x, escalate to AMAMA; never `aimaestro-teams.sh add-agent` (can wipe members, ai-maestro#194) |
| Boundary violation | Log, reject, notify AMAMA |
| Not in registry | Verify FULL name, check if terminated |

## Examples

### Update Registry After Spawn

```bash
uv run python scripts/amcos_team_registry.py add-agent \
  --team svgbbox-team --agent-name ampa-svgbbox-impl --role programmer --plugin ai-maestro-programmer-agent --host "$(hostname)"
uv run python scripts/amcos_team_registry.py list --team svgbbox-team
```

### Send Team Notification

```bash
amp-send amoa-svgbbox-orchestrator "Agent online" "Agent online" --type notification --priority normal
```

## Checklist

Copy this checklist and track your progress:
- [ ] Identify registry update type (add, remove, or status change)
- [ ] Execute registry command and verify via list
- [ ] Send inter-agent message using FULL session name
- [ ] Log operation and notify affected agents

## Resources

- [op-update-team-registry](references/op-update-team-registry.md) — Team registry update procedures and examples
  - [When to Use](#when-to-use)
  - [Prerequisites](#prerequisites)
  - [Procedure](#procedure)
    - [Step 1: Identify Update Type](#step-1-identify-update-type)
    - [Step 2: Execute Registry Update](#step-2-execute-registry-update)
    - [Step 3: Verify Update](#step-3-verify-update)
    - [Step 4: Publish Update to Team (Optional)](#step-4-publish-update-to-team-optional)
    - [Step 5: Backup Registry (Recommended)](#step-5-backup-registry-recommended)
  - [Checklist](#checklist)
  - [Examples](#examples)
    - [Example: Complete Agent Addition Flow](#example-complete-agent-addition-flow)
    - [Example: Status Change After Hibernation](#example-status-change-after-hibernation)
  - [Error Handling](#error-handling)
  - [Related Operations](#related-operations)
- [workflow-checklists](references/workflow-checklists.md) — Agent lifecycle checklists
  - Checklist: Spawning New Agent
  - Checklist: Terminating Agent
  - Checklist: Hibernating Agent
  - Checklist: Waking Agent
  - Checklist: Completing the Team
  - Checklist: Updating Team Registry
