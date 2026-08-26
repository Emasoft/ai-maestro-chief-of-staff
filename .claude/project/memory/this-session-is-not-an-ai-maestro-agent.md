---
name: this-session-is-not-an-ai-maestro-agent
description: "should this Claude Code session register itself with ai-maestro, call the server API, or act as an ai-maestro agent — no: a plugin-development session outside the harness is an ordinary external Claude project; registration happens only when the MAESTRO USER imports it via the server dashboard"
ocd: 2026-08-26
lmd: 2026-08-26
metadata:
  node_type: memory
  type: project
  tier: aspect
publish-globally: false
---

# this-session-is-not-an-ai-maestro-agent


^ATOM-0R8F-BISX [desc: "A Claude Code plugin-development session is NOT an ai-maestro agent and must never self-register; it coordinates with the ai-maestro Claude by SendMessage only.", keywords: register_with_ai-maestro am_I_an_ai-maestro_agent AMP_AIP_protocol_access call_the_ai-maestro_server_API aimaestro-agent.sh_from_this_project coordinate_with_the_ai-maestro_claude server_not_running, type: project, ocd: 2026-08-26, lmd: 2026-08-26]

A Claude Code session doing plugin development is **not** an ai-maestro agent. It becomes one only when BOTH hold in the future: it runs inside the ai-maestro harness, AND the MAESTRO USER imports the instance through the ai-maestro server dashboard. Import is what grants registration, AMP/AIP protocol access, and the ai-maestro scripts — all automatically.

Until then:

- **No registration of any kind** with ai-maestro may be performed by this (external) instance. Not roster registration, not a session record, not a team entry.
- The only sanctioned channel to ai-maestro is **SendMessage** to the ai-maestro Claude — itself an ordinary Claude instance outside the harness (ai-maestro cannot be developed from inside ai-maestro), not an agent. Coordinate; do not enlist.
- This project is an **ordinary external Claude project**, independent of whether the ai-maestro server, its API, or its services are running. A down server is never a blocker here, and a reachable one is never an invitation to register.

## Notes and lessons learned
