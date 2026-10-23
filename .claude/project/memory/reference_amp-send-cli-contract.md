---
name: reference_amp-send-cli-contract
description: "amp-send / aimaestro-agent CLI call failed silently / 'Invalid type' / send returned exit 1 / which --type values are valid / cross-agent message retrieval returns []"
ocd: 2026-06-14
lmd: 2026-10-23
metadata:
  node_type: memory
  type: reference
  tier: component
publish-globally: true
---
^M2DPS4FQ [desc: "amp-send is the send-only runtime contract this plugin's Python scripts call; --type validates against EXACTLY ten values (request response notification task status alert update handoff ack system).", keywords: amp-send executable send-only runtime contract --type validation ten values allow-list amp-send.sh symlink L152 regex, ocd: 2026-06-14, lmd: 2026-10-07]
The `amp-send` executable (`~/.local/bin/amp-send` → symlink to `amp-send.sh`)
is the runtime contract this plugin's Python scripts call. It is **send-only**
and validates `--type` against EXACTLY these **ten** values (L152 regex):

`request response notification task status alert update handoff ack system` [^1]

^HPDQ2CLZ [desc: "An out-of-list --type prints 'Error: Invalid type' and exits 1; callers that swallow the non-zero exit fail silently — the message is never sent — the root cause of the #19 arg-drift bugs.", keywords: Invalid type exit 1 swallowed non-zero silent failure message never sent arg-drift root cause 19 fixer, ocd: 2026-06-14, lmd: 2026-10-06]
An out-of-list `--type` → `amp-send` prints `Error: Invalid type` and exits 1.
Callers that swallow the non-zero exit (return False/[]) then **fail silently** —
the message is never sent. This was the root cause of the #19 arg-drift bugs.

^L8HQMSF3 [desc: "amp-send's signature is POSITIONAL: recipient, subject, message; the --to/--subject/--message flag form is REJECTED.", keywords: positional signature --to --subject --message flag form rejected argument order CLI syntax amp-send, ocd: 2026-06-14, lmd: 2026-10-06]
Signature is **positional**: `amp-send "<recipient>" "<subject>" "<message>"
[--priority <low|normal|high|urgent>] [--type <valid>]`. The flag form
`--to/--subject/--message` is REJECTED.

^M326Z784 [desc: "amp-send is send-only: there is NO CLI to retrieve another agent's inbox (no messages subcommand; dead get_agent_messages() removed in v2.17.0); cross-agent retrieval must use the AMP API.", keywords: retrieve_another_agent's_inbox cross-agent_message_retrieval empty_list no_CLI messages_subcommand removed_v2.17.0 AMP_API get_agent_messages aimaestro-agent.sh amp-send_send-only read_other_agent_messages, ocd: 2026-06-14, lmd: 2026-10-23]
**There is no CLI for retrieving ANOTHER agent's inbox** — `amp-send` is
send-only and `aimaestro-agent.sh` has no `messages` subcommand (the dead
`get_agent_messages()` that called it was removed in v2.17.0). Cross-agent
retrieval, if ever needed, must go via the AMP API, not the CLI.

## Notes and lessons learned

[^1]: [ocd:2026-06-14 lmd:2026-06-14] Verify the `--type` allow-list against the
  EXECUTABLE, never the `amp-send.md` command doc — the doc (ai-maestro-plugin
  v2.7.2) claims "exactly seven values" and omits handoff/ack/system, but the
  executable accepts ten. A fixer trusting the stale doc would wrongly "correct"
  valid `handoff`/`ack` calls and reintroduce the silent failure. WHY: docs drift
  from binaries; the binary's validation regex is the ground truth. (Filed the
  doc-staleness as ai-maestro-plugin#10.)
