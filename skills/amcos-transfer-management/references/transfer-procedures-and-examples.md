# Transfer Procedures and Examples

## Table of Contents

- [Initiating a Transfer (Outbound - from YOUR team)](#initiating-a-transfer-outbound---from-your-team)
- [Answering a Transfer (Inbound - into YOUR team)](#answering-a-transfer-inbound---into-your-team)
- [Rejecting a Transfer](#rejecting-a-transfer)
- [Transfer Checklist](#transfer-checklist)
- [AMP Notification Format](#amp-notification-format)
- [Example 1: Outbound Transfer](#example-1-outbound-transfer-moving-an-agent-out-of-your-team)
- [Example 2: Inbound Transfer](#example-2-inbound-transfer-accepting-an-agent-into-your-team)
- [Example 3: Rejecting a Transfer](#example-3-rejecting-a-transfer)

---

> **`transfer resolve <id> --action approve` moves the agent at once.** One call by the source COS or the MANAGER is
> enough for the server, and it asks nobody else. So ask the target COS first, then the MANAGER, and run it last.

## Initiating a Transfer (Outbound - from YOUR team)

1. **Validate the agent** - Confirm the agent is an active member of YOUR team using the team registry
2. **Validate the target** - Confirm the target team exists and has capacity by inspecting the teams list: `aimaestro-teams.sh list | jq '.teams[] | select(.id == "<target-team-uuid>")'`
3. **Check for existing requests** - Ensure the agent does not already have a pending TransferRequest: `aimaestro-governance.sh transfer list --agent <agent-uuid> --status pending`
4. **Create the TransferRequest** - Submit via the frozen governance CLI (export `AID_AUTH` first — the server reads `requestedBy` from the authenticated identity). This moves nothing:
   ```bash
   aimaestro-governance.sh transfer create \
     --agent "<agent-uuid>" \
     --from-team "<your-team-uuid>" \
     --to-team "<target-team-uuid>" \
     --note "<justification for the transfer>"
   ```
5. **Record the TransferRequest ID** - Save `.request.id` of the answer
6. **Ask the target COS** - Send AMP message:
   ```bash
   amp-send.sh "<target-cos-session>" "Incoming transfer request" \
     "TransferRequest <id>: agent <agent-name> would join your team from <source-team>. Reason: <reason>. Please answer accept or refuse, with this id." --priority high --type request
   ```
7. **Ask the MANAGER, when the target COS accepted** - Use the approval script and keep its `request_id`:
   ```bash
   uv run python scripts/amcos_approval_manager.py create --type transfer-agent --scope cross-team \
     --agent <agent-name> --reason "TransferRequest <id>: to team <target-team>, whose COS accepted. <reason> Please answer by AMP; I run the transfer."
   ```
8. **Wait for the answer** - Look in `amp-inbox`. Record it with `amcos_approval_manager.py respond`
9. **Move the agent** - Only when both said yes:
   ```bash
   aimaestro-governance.sh transfer resolve <id> --action approve
   ```
   If one refused, run it with `--action reject --reject-reason "<why>"`
10. **Verify** - `aimaestro-governance.sh transfer list --agent <agent-uuid> --status approved`, and the agent is in the target team's `agentIds`. The server changed both teams; write nothing to the registry

## Answering a Transfer (Inbound - into YOUR team)

1. **Receive the transfer notification** - Check your AMP inbox for a message that names a TransferRequest
2. **Review the request** - Retrieve the TransferRequest details from the list:
   ```bash
   aimaestro-governance.sh transfer list | jq '.requests[] | select(.id == "<id>")'
   ```
3. **Evaluate fitness** - Assess whether the agent fits your team's needs and whether you have capacity
4. **Answer the source COS by AMP** - Say accept or refuse, and name the `id`. You cannot run `transfer resolve` for it: the server allows only the source COS and the MANAGER

## Rejecting a Transfer

The source COS or the MANAGER ends a pending request without a move:

```bash
aimaestro-governance.sh transfer resolve <id> --action reject --reject-reason "Reason for rejection"
```

After rejection, notify all involved parties via AMP that the transfer has been denied. An `approved` transfer cannot be rejected any more; moving the agent back needs a new transfer.

## Transfer Checklist

Copy this checklist and track your progress:

- [ ] Identify agent and target team
- [ ] Verify agent is in current team roster
- [ ] Create TransferRequest with justification
- [ ] Ask the target COS by AMP
- [ ] It accepted: ask the MANAGER with the approval script
- [ ] Both said yes, and both answers name this transfer
- [ ] Run `transfer resolve <id> --action approve` (moves the agent)
- [ ] Verify the agent in the target team
- [ ] Notify the agent and the target COS
- [ ] Update local audit trail

## AMP Notification Format

`amp-send` takes the recipient, the subject and the message, then `--priority` and `--type`:

| `--type` | When Used |
|----------|-----------|
| `request` | Asking the target COS to accept the agent |
| `response` | Answering such a request |
| `notification` | The transfer was rejected, or the agent was moved |

Name the TransferRequest `id` in every message.

## Example 1: Outbound Transfer (Moving an agent OUT of your team)

**Scenario:** You are COS of team `team-alpha`. Agent `ampa-alpha-backend` has completed their project and is needed by `team-beta`.

```bash
# Step 1: Create the transfer request (export AID_AUTH first). Nothing moves yet
aimaestro-governance.sh transfer create \
  --agent "<agent-uuid>" --from-team "<alpha-uuid>" --to-team "<beta-uuid>" \
  --note "Backend work complete on alpha project. Agent skillset matches beta team needs."
# Response: {"success": true, "request": {"id": "<transfer-uuid>", "status": "pending", ...}}

# Step 2: Ask the target COS
amp-send.sh "amcos-beta" "Incoming transfer: ampa-alpha-backend" \
  "TransferRequest <transfer-uuid>: ampa-alpha-backend from team-alpha would join team-beta. Please answer accept or refuse, with this id." --priority high --type request

# Step 3: It accepted. Ask the MANAGER
uv run python scripts/amcos_approval_manager.py create --type transfer-agent --scope cross-team \
  --agent ampa-alpha-backend --reason "TransferRequest <transfer-uuid>: to team-beta, whose COS accepted. Backend work on alpha is complete. Please answer by AMP; I run the transfer."

# Step 4: Both said yes. Record the MANAGER's answer, then move the agent
uv run python scripts/amcos_approval_manager.py respond --id <request_id> --decision approved --comment "<the MANAGER's answer>"
aimaestro-governance.sh transfer resolve <transfer-uuid> --action approve

# Step 5: Verify, then notify
aimaestro-governance.sh transfer list --agent <agent-uuid> --status approved
amp-send.sh "ampa-alpha-backend" "Transfer complete" \
  "You have been transferred to team-beta. Your new COS is amcos-beta." --priority high --type notification
```

## Example 2: Inbound Transfer (Accepting an agent INTO your team)

**Scenario:** You are COS of team `team-beta`. `amcos-alpha` asks you to take `ampa-alpha-backend`.

```bash
# Step 1: Check your inbox via the amp-inbox CLI
amp-inbox

# Step 2: Review the transfer request details
aimaestro-governance.sh transfer list | jq '.requests[] | select(.id == "<transfer-uuid>")'
# Verify: agent capabilities match your team needs, you have capacity

# Step 3: Answer the source COS, who runs the transfer
amp-send.sh "amcos-alpha" "Transfer accepted: ampa-alpha-backend" \
  "TransferRequest <transfer-uuid>: accepted for team-beta." --priority high --type response
```

## Example 3: Rejecting a Transfer

**Scenario:** You are COS of team `team-alpha`. The target COS refused the agent.

```bash
# End the request with the reason
aimaestro-governance.sh transfer resolve <transfer-uuid> --action reject \
  --reject-reason "Team-beta is at full capacity. No open roles matching agent capabilities."

# Tell the target COS
amp-send.sh "amcos-beta" "Transfer closed: ampa-alpha-backend" \
  "TransferRequest <transfer-uuid> is rejected, as you asked. Nothing moved." --priority normal --type notification
```
