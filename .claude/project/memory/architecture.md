---
name: architecture
description: "how does ai-maestro-chief-of-staff work / what is AMCOS / overview of the chief-of-staff plugin / the main parts (main agent + sub-agents, skills, commands, hooks, rules) / where the PRRD TRDDs and the publish pipeline live / what is the CHIEF-OF-STAFF COS role / who routes team-internal proposals to the MANAGER / which plugin relays AMP messages / what does the ORCHESTRATOR-side dialog loop / where is the amcos publish script / which marketplace distributes the chief-of-staff / what does ai-maestro-chief-of-staff depend on / the 3-pillars scripts PRRD TRDD kanban / the Emasoft ai-maestro-plugins marketplace / R6 v3 sole entry point into a team"
ocd: 2026-06-14
lmd: 2026-10-06
metadata:
  node_type: memory
  type: project
  tier: hub
  functionality: architecture
  globs: ["agents/**", "skills/**", "commands/**", "hooks/**", "rules/**", "scripts/**"]
publish-globally: true
---
^5WLTN4CC [desc: "ai-maestro-chief-of-staff (AMCOS) is a Claude Code plugin implementing the CHIEF-OF-STAFF (COS) role: per R6 v3 the COS is the sole entry point into a team — it routes team-internal proposals up to the MANAGER, relays AMP messages, and owns the ORCHESTRATOR-side dialog loops; distributed via the Emasoft/ai-maestro-plugins marketplace (Layout A hub) and depends on ai-maestro-plugin (which ships the 3-pillars scripts: PRRD, TRDD, kanban).", keywords: AMCOS ai-maestro-chief-of-staff Claude Code plugin CHIEF-OF-STAFF COS R6 v3 sole entry point team routes team-internal proposals MANAGER relays AMP messages ORCHESTRATOR dialog loops Emasoft ai-maestro-plugins marketplace Layout A hub depends ai-maestro-plugin 3-pillars scripts PRRD TRDD kanban publish pipeline, ocd: 2026-06-14, lmd: 2026-10-06]
ai-maestro-chief-of-staff (AMCOS) is a Claude Code plugin in the AI Maestro fleet.
It implements the CHIEF-OF-STAFF (COS) role: per R6 v3 the COS is the sole entry
point into a team — it routes team-internal proposals up to the MANAGER, relays
AMP messages, and owns the ORCHESTRATOR-side dialog loops. It is distributed via
the `Emasoft/ai-maestro-plugins` marketplace (Layout A hub) and depends on
`ai-maestro-plugin` (which ships the 3-pillars scripts: PRRD, TRDD, kanban).

## Parts map
- (add component/aspect pages here as they're created — e.g. the main agent +
  sub-agent roster, the amcos-* skills, the strict publish pipeline
  `scripts/publish.py`, the 3-pillars governance under `design/`)

## Applies to
- (radiates down to the component/aspect pages of this functionality — empty until
  the first one is written; wire the reciprocal `## Governed by` on each)

## See also
- (lateral links to other functionality hubs, once they exist)

## Notes and lessons learned
