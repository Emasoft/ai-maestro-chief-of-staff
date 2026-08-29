#!/usr/bin/env python3
"""
AI Maestro Chief of Staff - Notify Agent Script (amcos_notify_agent.py)

Sends an AI Maestro message to an agent via AMP CLI (amp-send.sh).

Resolves the agent name via the immutable CLI (aimaestro-agent.sh resolve)
when available, otherwise falls back to sending directly by session name.

Usage:
    python amcos_notify_agent.py my-agent --subject "Update" --message "Requirements changed"
    python amcos_notify_agent.py my-agent -s "Task" -m "Please review" -p high
    python amcos_notify_agent.py my-agent -s "Info" -m "Done" --type ack

Output: Human-readable status lines + JSON summary on success
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

from amcos_output_utils import AmcosOutput


def resolve_agent(agent_name: str) -> str | None:
    """
    Resolve agent name to session name via the immutable CLI layer (#20).

    Calls `aimaestro-agent.sh resolve <agent_name> --json` — the CLI wraps the
    agents API and resolves auth internally (no direct server-API call). Returns the
    session name if found, None otherwise; on None the caller falls back to
    sending directly by session name (same degrade as before).
    """
    cli = os.environ.get("AIMAESTRO_CLI", "aimaestro-agent.sh")

    try:
        result = subprocess.run(
            [cli, "resolve", agent_name, "--json"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode != 0:
            return None

        # `aimaestro-agent.sh resolve <name> --json` returns ONE object:
        # {agentId, name, tmuxSessionName, workingDirectory, status}. The CLI's
        # tmuxSessionName already falls back to .name server-side when the agent
        # has no live session, so it is the session name to send AMP to. (The old
        # agents-name query endpoint could return a list; `resolve` never does —
        # hence no list branch. Field is tmuxSessionName, NOT session_name.)
        data = json.loads(result.stdout)
        if isinstance(data, dict):
            return data.get("tmuxSessionName") or data.get("name")
    except (subprocess.SubprocessError, json.JSONDecodeError, OSError):
        pass

    return None


def send_message(
    to: str,
    subject: str,
    message: str,
    priority: str = "normal",
    msg_type: str = "notification",
) -> bool:
    """
    Send a message via AMP CLI (amp-send).

    Args:
        to: Target agent session name
        subject: Message subject
        message: Message content
        priority: Message priority (low, normal, high, urgent)
        msg_type: Message type (notification, request, acknowledgment, etc.)

    Returns:
        True if message was sent successfully, False otherwise.
    """
    try:
        result = subprocess.run(
            [
                "amp-send",
                to,
                subject,
                message,
                "--priority",
                priority,
                "--type",
                msg_type,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0 and result.stderr:
            print(f"amp-send stderr: {result.stderr.strip()}", file=sys.stderr)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("Error: amp-send timed out after 30s", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("Error: amp-send not found on PATH", file=sys.stderr)
        return False
    except OSError as exc:
        print(f"Error running amp-send: {exc}", file=sys.stderr)
        return False


def main() -> int:
    """Main entry point for CLI."""
    out = AmcosOutput("amcos_notify_agent")
    parser = argparse.ArgumentParser(
        description="Send an AI Maestro message to an agent via AMP CLI"
    )
    parser.add_argument(
        "agent_name",
        help="Agent session name or registered name (e.g. libs-svg-svgbbox)",
    )
    parser.add_argument("--subject", "-s", required=True, help="Message subject")
    parser.add_argument("--message", "-m", required=True, help="Message content")
    parser.add_argument(
        "--priority",
        "-p",
        choices=["low", "normal", "high", "urgent"],
        default="normal",
        help="Message priority (default: normal)",
    )
    parser.add_argument(
        "--type",
        "-t",
        dest="msg_type",
        choices=[
            "request",
            "response",
            "notification",
            "task",
            "status",
            "alert",
            "update",
            "handoff",
            "ack",
            "system",
        ],
        default="notification",
        help="Message type (default: notification). Mirrors the amp-send "
        "executable's frozen 10-value enum so a bad type fails here, not silently downstream.",
    )

    args = parser.parse_args()

    # Try to resolve agent name via the AI Maestro API
    session_name = resolve_agent(args.agent_name)
    if session_name:
        out.log(f"Resolved '{args.agent_name}' -> session '{session_name}'")
    else:
        # Fall back to using the provided name directly as session name
        session_name = args.agent_name
        out.log(f"API lookup failed; sending directly to '{session_name}'")

    # Send message
    timestamp = datetime.now(timezone.utc).isoformat()
    out.log(f"Sending message to '{session_name}' at {timestamp} ...")

    sent = send_message(
        to=session_name,
        subject=args.subject,
        message=args.message,
        priority=args.priority,
        msg_type=args.msg_type,
    )

    if sent:
        summary = {
            "status": "sent",
            "to": session_name,
            "subject": args.subject,
            "priority": args.priority,
            "type": args.msg_type,
            "timestamp": timestamp,
        }
        out.log_json(summary, label="sent")
        print(json.dumps(summary, separators=(",", ":")))
        out.summary("DONE", f"Message sent to '{session_name}'")
        out.close()
        return 0

    msg = "Failed to send message. Check AI Maestro service status."
    out.log(msg)
    # The success path above calls out.summary(); without the matching call here
    # a send failure exits 1 with no output at all (TRDD-MFLFDHF5).
    out.summary("FAILED", msg)
    out.close()
    return 1


if __name__ == "__main__":
    sys.exit(main())
