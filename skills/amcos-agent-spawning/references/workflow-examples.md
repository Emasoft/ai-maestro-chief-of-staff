# Agent Lifecycle Workflow Examples

## Table of Contents
- [1.1 Workflow 1: Setting Up a Development Team](#11-workflow-1-setting-up-a-development-team)
- [1.2 Workflow 2: Hibernating Idle Agents](#12-workflow-2-hibernating-idle-agents)
- [1.3 Workflow 3: Skill Reindex After Plugin Update](#13-workflow-3-skill-reindex-after-plugin-update)

## Use-Case TOC
- When setting up a new team for multi-service work -> [1.1 Workflow 1](#11-workflow-1-setting-up-a-development-team)
- When conserving resources by hibernating idle agents -> [1.2 Workflow 2](#12-workflow-2-hibernating-idle-agents)
- When plugins or skills have been updated -> [1.3 Workflow 3](#13-workflow-3-skill-reindex-after-plugin-update)

---

## 1.1 Workflow 1: Setting Up a Development Team

**Scenario:** A request — "implement a new feature across 3 microservices" — reaches the **MANAGER**, who creates the team + the COS + the 5 base members (R29.1) and **mandates** the COS to staff it with extra MEMBER agents for the work (R30). (A non-MAESTRO user cannot create teams — R38; the request routes to the MANAGER.)

**Step-by-Step Walkthrough:**

```
1. Route to amcos-staff-planner:
   - Input: "3 microservices, new feature implementation"
   - Output: "Recommend 3 developers + 1 reviewer, 4 agents total"

2. Check resources via amcos-resource-monitor:
   - Current: 1 active agent
   - Max: 5 agents
   - Available: 4 slots
   - Result: Approved

3. Route to amcos-lifecycle-manager (under the MANAGER's team-creation mandate — R30):
   - The 5 base members (COS+ARCH+ORCH+INT+MEMBER) were already created by the MANAGER (R29.1)
   - Add 4 EXTRA MEMBER agents (MEMBER-titled, on the member-agent role-plugin — R30.3) for this feature:
     - svgbbox-impl-01 (extra MEMBER)
     - svgbbox-impl-02 (extra MEMBER)
     - svgbbox-impl-03 (extra MEMBER)
     - svgbbox-reviewer-01 (extra MEMBER)

4. Confirm the new members (`amcos_team_registry.py list --team <team>`)

5. Send role assignments via AI Maestro:
   - svgbbox-impl-01: "Implement auth-service feature"
   - svgbbox-impl-02: "Implement user-service feature"
   - svgbbox-impl-03: "Implement api-gateway feature"
   - svgbbox-reviewer-01: "Review PRs from dev agents"

6. Report team composition to AMAMA
```

**Key Points:**
- Always check resource availability before spawning multiple agents
- Use --agent flag to inject main agent prompts
- Update team registry after all spawns
- Send role assignments via AI Maestro after agents are running

---

## 1.2 Workflow 2: Hibernating Idle Agents

**Scenario:** Resource monitor detects 3 agents idle for 30+ minutes.

**Step-by-Step Walkthrough:**

```
1. amcos-resource-monitor reports: ["svgbbox-impl-02", "svgbbox-impl-03", "svgbbox-reviewer-01"] idle

2. Send hibernation warnings via AI Maestro:
   - "You will be hibernated in 5 minutes unless active"

3. Wait 5 minutes, re-check activity

4. Route to amcos-lifecycle-manager:
   - Hibernate still-idle agents
   - Update tmux session states

5. Confirm the state `hibernated` for each agent (`amcos_team_registry.py list --team <team>`)

6. Report hibernation to AMAMA
```

**Key Points:**
- Always send warning before hibernation (grace period)
- Re-check activity after warning period
- Only hibernate agents that remain idle
- Write nothing to the registry; log the hibernation with a timestamp

---

## 1.3 Workflow 3: Skill Reindex After Plugin Update

**Scenario:** User updated skills in ai-maestro-orchestrator-agent plugin.

**Step-by-Step Walkthrough:**

```
1. Route to amcos-skill-validator:
   - Validate all skills in ./OUTPUT_SKILLS/ai-maestro-orchestrator-agent/skills/

2. If validation passes, trigger PSS reindex:
   - Execute: /pss-reindex-skills (if PSS plugin available)
   - Or: Run pss_build_skill_index.py directly

3. Notify all active agents of skill update:
   - Send AI Maestro broadcast: "Skills updated. Reload if needed."

4. Report completion to AMAMA
```

**Key Points:**
- Always validate skills before reindexing
- Only trigger PSS reindex if validation passes
- Notify all active agents of updates
- Report completion to AMAMA for tracking

---

**Version:** 1.0
**Last Updated:** 2025-02-03
