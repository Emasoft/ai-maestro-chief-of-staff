---
name: amcos-agent-termination
description: Use when terminating agents or performing clean shutdown. Trigger with agent termination or stop requests. Loaded by ai-maestro-chief-of-staff-main-agent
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

# Agent Termination

## Overview

Handles clean shutdown of agent instances including work verification, state preservation, termination execution, and registry cleanup. Use when an agent's work is complete, when reclaiming resources, or during cleanup.

## Prerequisites

- AI Maestro running, `ai-maestro-agents-management` skill and the `ai-maestro-plugin:agent-messaging` skill available
- Target agent in RUNNING or HIBERNATED state
- Team registry accessible through `amcos_team_registry.py`

## Instructions

### Termination Procedure (PROCEDURE 2)

1. **Request GovernanceRequest approval** - Submit termination request to sourceManager via `amcos-permission-management` skill. BLOCK until approved. Do NOT proceed without approval.
2. **Verify work complete** - Confirm no pending tasks or uncommitted work
3. **Save final state** - Request agent to save context/progress to handoff file
4. **Send termination warning** via the `amp-send` CLI: `amp-send <recipient> "<subject>" "<message>" --type hibernation-warning`
5. **Execute termination** via `ai-maestro-agents-management` skill (requires confirmation)
6. **Update registry** - `uv run python scripts/amcos_team_registry.py remove-agent`
7. **Cleanup resources** - Verify tmux session gone, temp directories cleaned
8. **Log termination** - Record timestamp, reason, outcome in lifecycle log

### Graceful vs Forced

| Type | When | Procedure |
|------|------|-----------|
| Graceful | Agent responsive, work done | Full 8-step procedure |
| Forced | Unresponsive 5+ min | Skip steps 2-4, force-terminate tmux |

Always attempt graceful first.

### Quality Standards

- Terminated agents MUST be cleaned from registry
- ALWAYS hibernate instead of terminate when agent may be needed again
- ALWAYS save state before termination
- Log every termination per [record-keeping](references/record-keeping.md)

## Output

| Step | Expected Output |
|------|----------------|
| Termination | tmux session destroyed, process stopped |
| Registry | Agent removed, status "terminated" |
| Cleanup | Resources freed, log entry written |

## Error Handling

| Issue | Resolution |
|-------|-----------|
| Uncommitted work | Request commit/push first. Do NOT proceed until confirmed |
| tmux persists | `tmux kill-session -t <name>` |
| Registry update fails | Retry 3x, then remove via `ai-maestro-agents-management` skill |

## Examples

### Graceful Termination

```bash
# 1. Send status request via the amp-send CLI
# 2. After confirmation, terminate via ai-maestro-agents-management skill
# 3. Update registry
uv run python scripts/amcos_team_registry.py remove-agent --team svgbbox-team --agent-name ampa-svgbbox-impl
# 4. Verify
tmux has-session -t ampa-svgbbox-impl 2>/dev/null && echo "RUNNING" || echo "TERMINATED"
```

### Forced Termination

```bash
# After 5 min no response:
tmux kill-session -t ampa-stuck-agent
uv run python scripts/amcos_team_registry.py remove-agent --team svgbbox-team --agent-name ampa-stuck-agent
```

## Checklist

Copy this checklist and track your progress:
- [ ] Request GovernanceRequest approval before termination
- [ ] Verify work complete and state saved
- [ ] Execute termination and remove from registry
- [ ] Cleanup resources and log event

## Resources

- [record-keeping](references/record-keeping.md) — Lifecycle logs, registries, session state formats, log queries
  - [Lifecycle Log](#lifecycle-log)
  - [Approval Requests Log](#approval-requests-log)
  - [Team Assignments Log](#team-assignments-log)
  - [Project: svgbbox-library](#project-svgbbox-library)
  - [Project: auth-service](#project-auth-service)
  - [Operation Audit Trail](#operation-audit-trail)
  - [Log Maintenance](#log-maintenance)
  - [Log Access](#log-access)
  - [Agent Registry Structures](#agent-registry-structures)
    - [Central Agent Registry](#central-agent-registry)
    - [Team Registry (Project-Level)](#team-registry-project-level)
  - [Session State Formats](#session-state-formats)
    - [Hibernation State Snapshot](#hibernation-state-snapshot)
    - [Health Check Response Format](#health-check-response-format)
    - [Team Status Report Format](#team-status-report-format)
  - [Log Query Examples](#log-query-examples)
    - [Get recent spawns](#get-recent-spawns)
    - [Find all operations for specific agent](#find-all-operations-for-specific-agent)
    - [Check hibernation/wake cycles](#check-hibernationwake-cycles)
    - [Get approval decisions from current month](#get-approval-decisions-from-current-month)
    - [Trace specific operation by request ID](#trace-specific-operation-by-request-id)
  - [Best Practices](#best-practices)

