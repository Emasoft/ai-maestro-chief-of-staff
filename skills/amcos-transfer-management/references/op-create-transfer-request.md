# OP: Create Transfer Request

## Table of Contents

- [Purpose](#purpose)
- [Prerequisites](#prerequisites)
- [Procedure](#procedure)
- [Parameters](#parameters)
- [Response](#response)
- [Error Conditions](#error-conditions)

## Purpose

Create a new TransferRequest to move an agent from the source team to a target team. Creating it moves nothing.

## Prerequisites

- Agent must be an active member of the source team
- Requester is the MANAGER or a Chief-of-Staff
- Target team must exist and have capacity
- The source team is a closed team; the server refuses requests for open teams

## Procedure

1. **Validate agent membership** - Confirm the agent belongs to the current (source) team
2. **Validate target team** - Confirm target team exists and can accept the agent
3. **Submit request** - Run `aimaestro-governance.sh transfer create --agent <uuid> --from-team <uuid> --to-team <uuid> [--note <text>]` (export `AID_AUTH` first)
4. **Ask** - Ask the COS of the target team by AMP. When it accepted, ask the MANAGER with `amcos_approval_manager.py create --type transfer-agent`. See [op-approve-transfer-request.md](op-approve-transfer-request.md)

## Parameters

| Flag | Required | Description |
|------|----------|-------------|
| `--agent` | yes | UUID of the agent to transfer |
| `--from-team` | yes | UUID of the agent's current team |
| `--to-team` | yes | UUID of the destination team |
| `--note` | no | Justification, at most 1000 characters |

The server takes the requester from `AID_AUTH`.

## Response

`{"success": true, "request": {…}}`, with these fields in `request`:

| Field | Value |
|-------|-------|
| `id` | Unique TransferRequest ID |
| `status` | `pending` |
| `createdAt` | Timestamp |

## Error Conditions

- `400` - An id is not a UUID, both teams are the same, the agent is not in the source team, the agent is a Chief-of-Staff, or the team is open
- `403` - Requester is neither the MANAGER nor a Chief-of-Staff
- `404` - A team was not found
- `409` - Agent already has a pending transfer between these teams
