---
name: amcos-transfer-agent
description: "Transfer an agent to a target team, after the MANAGER and the target COS agreed"
argument-hint: "<agent-name> --to-team <team-id> [--reason <text>]"
allowed-tools: ["Bash", "Read"]
user-invocable: true
---

# /amcos-transfer-agent

## Usage

```
/amcos-transfer-agent <agent-name> --to-team <team-id>
```

## Parameters

| Parameter | Required | Description |
|-----------|----------|-------------|
| `<agent-name>` | yes | Name or ID of the agent to transfer |
| `--to-team <team-id>` | yes | Target team ID |
| `--reason <text>` | no | Justification (prompted if omitted) |

## Steps

1. **Validate agent** - Confirm `<agent-name>` is a member of the current team
2. **Create TransferRequest** - `aimaestro-governance.sh transfer create --agent <agent-uuid> --from-team <current-team-uuid> --to-team <team-uuid> [--note <reason>]`. This moves nothing (the immutable CLI wraps the transfers API; auth resolved internally — no manual token)
3. **Ask** - Ask the target COS by AMP. When it accepted, ask the MANAGER with `amcos_approval_manager.py create --type transfer-agent --scope cross-team`, for an answer by AMP
4. **Resolve** - Both said yes: `aimaestro-governance.sh transfer resolve <id> --action approve`. One refused: `--action reject --reject-reason "<why>"`
5. **Report outcome** - Print final state (`approved` or `rejected`) with details

## Example

```
/amcos-transfer-agent agent-alpha --to-team team-backend --reason "Rebalancing workload"
```

## Notes

- **`--action approve` moves the agent at once.** The server asks nobody else, so never run it before both answers
- Only the source COS or the MANAGER can run `transfer resolve`
- If rejected, the rejection reason is displayed
