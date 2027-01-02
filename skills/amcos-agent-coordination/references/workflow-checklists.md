# Agent Lifecycle Workflow Checklists

## Table of Contents

- [Checklist: Spawning New Agent](#checklist-spawning-new-agent)
- [Checklist: Terminating Agent](#checklist-terminating-agent)
- [Checklist: Hibernating Agent](#checklist-hibernating-agent)
- [Checklist: Waking Agent](#checklist-waking-agent)
- [Checklist: Completing the Team](#checklist-completing-the-team)
- [Checklist: Updating Team Registry](#checklist-updating-team-registry)

---

## Checklist: Spawning New Agent

**Before submitting approval request:**
- [ ] Verify agent name not already in use: Use the `ai-maestro-agents-management` skill to list all agents and check the name is not taken
- [ ] Select appropriate role from available main-agents (e.g., `ai-maestro-orchestrator-agent-main-agent`, `ai-maestro-integrator-agent-main-agent`)
- [ ] Identify required plugins/skills for role
- [ ] Determine working directory (project-specific or shared)
- [ ] Prepare rollback plan (terminate agent, clean up directory)

**Submit approval request:**
- [ ] Request approval from AMAMA via amcos-approval-coordinator sub-agent
- [ ] Wait for the approval decision (no answer is not an approval; escalate after 60 min, urgent 10 min)
- [ ] If rejected, notify requester and STOP
- [ ] If approved, continue

**Execute spawn operation:**
- [ ] Use the `ai-maestro-agents-management` skill to create the agent with the specified name, working directory, task description, and main agent configuration
- [ ] Verify tmux session created
- [ ] Verify agent registered in AI Maestro
- [ ] Send health check message to new agent
- [ ] Wait for response (30s timeout)
- [ ] If no response, initiate rollback

**Post-spawn tasks:**
- [ ] Update team registry (if assigning to team)
- [ ] Notify AMOA of new agent availability (if project has AMOA)
- [ ] Log spawn in lifecycle log: `docs_dev/amcos-team/agent-lifecycle.log`
- [ ] Update cross-project tracking (if applicable)
- [ ] Notify requester of success

---

## Checklist: Terminating Agent

**Before submitting approval request:**
- [ ] Verify agent exists and status: Use the `ai-maestro-agents-management` skill to list agents and check the target agent's current status
- [ ] Check for in-progress tasks: Send message to agent asking for current task status
- [ ] Wait for agent response (30s timeout)
- [ ] If agent has critical work in progress, coordinate handoff first
- [ ] Prepare rollback plan (re-spawn agent with same configuration)

**Submit approval request:**
- [ ] Request approval from AMAMA via amcos-approval-coordinator
- [ ] Wait for the approval decision (no answer is not an approval; escalate after 60 min, urgent 10 min)
- [ ] If rejected, notify requester and STOP
- [ ] If approved, continue

**Notify agent of termination:**
- [ ] Send notification to agent: "You will be terminated in 120 seconds. Save your state, then reply 'state saved'."
- [ ] Wait until the agent confirms that its state is saved, up to 120 seconds, with reminders at 30, 60 and 90 seconds

**Execute termination:**
- [ ] Use the `ai-maestro-agents-management` skill to terminate the agent by name
- [ ] Verify tmux session removed
- [ ] Verify agent deregistered from AI Maestro
- [ ] Check for orphaned processes: `ps aux | grep <name>`
- [ ] Clean up working directory (if temporary)

**Post-termination tasks:**
- [ ] Remove agent from all team registries
- [ ] Log termination in lifecycle log
- [ ] Notify AMOA of agent removal (if project has AMOA)
- [ ] Update cross-project tracking
- [ ] Notify requester of success

---

## Checklist: Hibernating Agent

**Pre-hibernation checks:**
- [ ] Verify agent exists and is active
- [ ] Check agent idle time: Review AI Maestro message history
- [ ] Ensure agent has no critical tasks in progress
- [ ] Create hibernation directory: `mkdir -p $CLAUDE_PROJECT_DIR/.ai-maestro/hibernated-agents/<agent-name>/`

**Notify agent:**
- [ ] Send message to agent: "You will be hibernated due to inactivity. Save your state, then reply 'state saved'."
- [ ] Wait until the agent confirms that its state is saved, up to 120 seconds, with reminders at 30, 60 and 90 seconds

**Execute hibernation:**
- [ ] Save agent context to disk
- [ ] Hibernate the agent via the `ai-maestro-agents-management` skill
- [ ] Confirm the state is `hibernated` (the registry follows by itself)
- [ ] Configure agent to ignore messages (sleep mode)

**Post-hibernation:**
- [ ] Log hibernation in lifecycle log
- [ ] Notify AMOA of agent status change (if applicable)
- [ ] Set wake condition (time-based or event-based)

---

## Checklist: Waking Agent

**Pre-wake checks:**
- [ ] Verify agent exists and is hibernated
- [ ] Check hibernation snapshot exists: `test -f $CLAUDE_PROJECT_DIR/.ai-maestro/hibernated-agents/<agent-name>/context.json`
- [ ] Ensure working directory still accessible

**Execute wake:**
- [ ] Restore agent context from snapshot
- [ ] Wake the agent via the `ai-maestro-agents-management` skill
- [ ] Confirm the state is `running` (the registry follows by itself)
- [ ] Re-enable message processing

**Verify wake:**
- [ ] Send health check message
- [ ] Wait for response (30s timeout)
- [ ] Verify agent resumes from last known state

**Post-wake:**
- [ ] Log wake in lifecycle log
- [ ] Notify AMOA of agent availability (if applicable)
- [ ] Remove hibernation snapshot (cleanup)

---

## Checklist: Completing the Team

**Preparation:**
- [ ] Verify project directory exists
- [ ] Verify project has `.ai-maestro/` directory (create if missing)
- [ ] Identify team lead (typically AMOA - AI Maestro Orchestrator Agent)
- [ ] Identify team members and their roles

**Verify the MANAGER-created team** (R29.1 — the MANAGER creates the team + the COS + the 5 base members; the COS does NOT run `create`):
- [ ] Confirm the team exists via CLI: `aimaestro-teams.sh list | jq '.teams[].name'`
- [ ] If any of the 5 base members is missing, the team is FROZEN (R31) — completing the base (below) is your FIRST action, under the MANAGER's mandate (R30)

**Assign agents to team:**
- [ ] For each agent: `uv run python scripts/amcos_team_registry.py add-agent --team <team> --agent-name <agent-name> --role <role> --plugin <plugin> --host <host>`
- [ ] Verify each agent added to registry

**Notify team members:**
- [ ] Send message to each agent: "You have been assigned to <team-name> with role <role>. Team registry: <path>"
- [ ] Wait for acknowledgment from each agent

**Notify team lead (AMOA):**
- [ ] Send message to AMOA: "Team formed. Members: <list>. Registry: <path>"

**Finalize:**
- [ ] Log team formation in lifecycle log
- [ ] Update cross-project tracking

---

## Checklist: Updating Team Registry

**Before update:**
- [ ] Verify team registry accessible via CLI: `aimaestro-teams.sh list >/dev/null 2>&1 && echo reachable || echo unreachable`
- [ ] Verify agent exists (if adding agent)
- [ ] Record current registry state: `aimaestro-teams.sh list | jq . > docs_dev/team-registry-snapshot-<TIMESTAMP>.json` (expand `<TIMESTAMP>` yourself, e.g. `date +%Y%m%d%H%M%S`)

**Execute update:**
- [ ] Run appropriate command:
  - Add agent: `uv run python scripts/amcos_team_registry.py add-agent --team <team> --agent-name <agent-name> --role <role> --plugin <plugin> --host <host>`
  - Remove agent: `uv run python scripts/amcos_team_registry.py remove-agent --team <team> --agent-name <agent-name>`
  - Status: nothing to run. It follows hibernate, wake and delete
- [ ] Verify registry updated correctly: `uv run python scripts/amcos_team_registry.py list --team <team>`

**Notify affected agents:**
- [ ] Notify agent of registry change
- [ ] Notify AMOA of registry change

**Finalize:**
- [ ] Log update in lifecycle log
- [ ] Remove backup if successful
