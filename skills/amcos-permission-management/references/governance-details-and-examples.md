# Governance Request Details and Examples

## Table of Contents

- [GovernanceRequest Payload](#governancerequest-payload)
- [Simplified Local Approval](#simplified-local-approval)
- [Rate Limiting](#rate-limiting)
- [Audit Trail](#audit-trail)
- [Quick Checklist](#quick-checklist)
- [API Response (Primary)](#api-response-primary)
- [Offline Degradation](#offline-degradation)
- [Example 1: Spawn Agent (Local, Same Team)](#example-1-spawn-agent-local-same-team)
- [Example 2: Cross-Team Plugin Install](#example-2-cross-team-plugin-install)
- [Plugin Prefix Reference](#plugin-prefix-reference)

---

## GovernanceRequest Payload

This is the record you keep and send to the MANAGER by AMP. It is not the server's payload, which is
`{"agentId": "<uuid>", …}` and only exists for an agent on another host.

```json
{
  "request_id": "GR-<timestamp>-<random>",
  "type": "agent_spawn|agent_terminate|agent_hibernate|agent_wake|plugin_install|critical_operation",
  "sourceCOS": "<chief-of-staff-session>",
  "sourceManager": "<source-manager-session>",
  "targetCOS": "<target-chief-of-staff-session>",
  "targetManager": "<target-manager-session>",
  "operation": {"action": "...", "target": "...", "parameters": {}},
  "justification": "why this operation is needed",
  "impact": {"scope": "local|cross-team", "risk_level": "low|medium|high|critical"},
  "status": "pending"
}
```

## Critical Operations Authorization (R28/R32)

For **critical operations** (risk_level=critical), authorization is the R28 three-check —
**AID → TITLE → portfolio approval/mandate token** (resolved server-side from the COS's AID),
plus the MANAGER's approval (both managers' for an agent on another host). There is **no agent-held governance password** (R32): a sudo
password is requested **only of the USER, only via the UI**; the COS never holds, passes, or
submits one.

## Simplified Local Approval

When the agent is on the **same host** (also in another team: a host has one MANAGER):
- Only `sourceManager` approval needed
- State: `pending -> local-approved -> executed`
- No `targetCOS`/`targetManager` fields required

If the MANAGER does not answer: no answer is not an approval. The rule is in [approval-escalation.md](approval-escalation.md); the commands are in [op-track-pending-approvals.md](op-track-pending-approvals.md).

## Rate Limiting

The GovernanceRequest API may rate-limit submissions:
- `429 Too Many Requests` -- retry after `Retry-After` header value
- Max 10 requests/minute per COS agent
- Back off exponentially on repeated 429s

## Audit Trail

```yaml
audit_trail:
  - timestamp: "ISO-8601"
    request_id: "GR-..."
    operation: "spawn|terminate|hibernate|wake|plugin_install|critical"
    scope: "local|cross-team"
    status: "pending|local-approved|remote-approved|dual-approved|executed|rejected"
    sourceCOS: "..."
    sourceManager: "..."
    targetCOS: "..."
    targetManager: "..."
    decided_at: "ISO-8601"
    escalation_count: 0
```

**Audit file location:** `docs_dev/audit/amcos-governance-{date}.yaml`

## Quick Checklist

Copy this checklist and track your progress:

- [ ] Identify operation requiring approval and risk level
- [ ] Submit it with `amcos_approval_manager.py create` (asks the MANAGER by AMP; with `--target-host` it also files the request on the server)
- [ ] Check that `message_sent` is true
- [ ] Wait for the MANAGER's answer in `amp-inbox` and record it with `amcos_approval_manager.py respond`; for another host use `amcos_approval_manager.py wait`
- [ ] On approval: execute the operation
- [ ] On rejection: log reason and notify requester
- [ ] Update local YAML audit trail

## API Response (Primary)

For a request to another host, `amcos_approval_manager.py status --id <request_id>` merges the server's state, which always wins:

```json
{
  "request_id": "GR-20260227-abcd1234",
  "status": "local-approved",
  "decision": "approved",
  "decided_by": "user",
  "decided_at": "2026-02-27T10:30:00Z",
  "api_synced": true,
  "_source": "merged"
}
```

## Offline Degradation

A same-host request always shows `"api_synced": false` and `"_source": "local-only"`: the MANAGER has it, the
server does not. A cross-host request shows this only if the server was unreachable; run
`amcos_approval_manager.py sync` once it is back. Your `request_id` stays valid.

## Example 1: Spawn Agent (Local, Same Team)

```
PROCEDURE 1 -> amcos_approval_manager.py create --type spawn \
                 --agent worker-impl-03 --reason "..."   (scope: local)
PROCEDURE 2 -> amp-inbox: the MANAGER approved after 15s
            -> amcos_approval_manager.py respond --id <request_id> --decision approved --comment "..."
Result: status=local-approved (local ops need only sourceManager)
-> Proceed with agent spawn
```

## Example 2: Cross-Team Plugin Install

The agent is on another host, so the request also goes to the server.

> **Known limit:** as far as its code shows, the server does not send one host's approval to the other
> host, so such a request stays open (ai-maestro#195). If `wait` times out, report it to
> the MANAGER. Do not carry out the operation.

```
PROCEDURE 1 -> amcos_approval_manager.py create --type configure-agent --scope cross-team \
                 --agent api-impl-01 --reason "..." --target-host <maestro-api-host> \
                 --payload-json '{"agentId":"<uuid>","configuration":{"operation":"add-plugin","scope":"local","plugins":["<plugin>"]}}'
                 (sourceTeam: svgbbox-library-team, targetTeam: maestro-api-team)
PROCEDURE 2 -> amcos_approval_manager.py wait --id <request_id>: pending -> remote-approved -> executed
PROCEDURE 3 -> no answer after 60 min: one escalation to the MANAGER; nothing is installed meanwhile
Result: status=executed. The server installed the plugin; do not install it yourself
```

## Plugin Prefix Reference

| Role | Prefix |
|------|--------|
| Chief of Staff | `amcos-` |
| Assistant Manager | `amama-` |
| Architect | `amaa-` |
| Orchestrator | `amoa-` |
| Integrator | `amia-` |
