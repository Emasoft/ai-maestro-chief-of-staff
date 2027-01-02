# OP: Approve Transfer Request

## Table of Contents

- [Purpose](#purpose)
- [Prerequisites](#prerequisites)
- [Approval Matrix](#approval-matrix)
- [Procedure](#procedure)
- [States](#states)
- [Error Conditions](#error-conditions)

## Purpose

End a pending TransferRequest. **`approve` moves the agent at once.** The server asks nobody else, so collect the other answers first.

## Prerequisites

- The TransferRequest is `pending`
- The MANAGER approved the transfer, and the COS of the target team accepted the agent. Both answers name this transfer
- You are the COS of the **source** team, or the MANAGER

## Approval Matrix

| Who | How they answer | Can run `transfer resolve` |
|-----|-----------------|----------------------------|
| Target COS, asked first | AMP answer to the source COS | No, the server answers `403` |
| MANAGER, asked second | AMP answer to `amcos_approval_manager.py create` | Yes, but that moves the agent at once, also if the target COS did not answer yet |
| Source COS | Runs the command, last | Yes |

The server checks none of these answers (ai-maestro#196). Without both, do not run `approve`.

## Procedure

1. **Retrieve request** - Get the TransferRequest by ID: `aimaestro-governance.sh transfer list | jq '.requests[] | select(.id == "<id>")'`
2. **Check the answers** - The MANAGER approved the `request_id`, and the target COS accepted the transfer `id`
3. **Move the agent** - Run `aimaestro-governance.sh transfer resolve <id> --action approve` (export `AID_AUTH` first)
4. **Or reject** - If one of them refused: `aimaestro-governance.sh transfer resolve <id> --action reject --reject-reason "<why>"`

## States

| Current State | Event | New State |
|---------------|-------|-----------|
| `pending` | Source COS or MANAGER runs `--action approve` | `approved`, and the agent is in the target team |
| `pending` | Source COS or MANAGER runs `--action reject` | `rejected`, and nothing moved |

There are no other states.

## Error Conditions

- `404` - TransferRequest, source team or target team not found
- `403` - Caller is neither the source COS nor the MANAGER
- `409` - Request already `approved` or `rejected`, or the agent is in another closed team
