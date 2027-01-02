#!/usr/bin/env python3
"""
amcos_generate_team_report.py - Generate team assignments report.

Fetches team data via the immutable CLI (aimaestro-teams.sh list).
and generates a report with team summaries, agent assignments, role coverage,
and unassigned roles.

Dependencies: Python 3.8+ stdlib only

Usage:
    amcos_generate_team_report.py [--output FILE] [--format text|json|md]

Exit codes:
    0 - Success
    1 - Error (API unavailable, parse error)
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from amcos_output_utils import AmcosOutput
from amcos_team_registry import agent_states, agents_by_id

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Governance titles that should be filled in a complete team
ALL_ROLES = frozenset(
    {
        "architect",
        "orchestrator",
        "integrator",
        "member",
    }
)

DEFAULT_FORMAT = "md"
VALID_FORMATS = ("text", "json", "md")


# ---------------------------------------------------------------------------
# API data fetching
# ---------------------------------------------------------------------------


def fetch_teams_via_cli() -> list[dict[str, Any]]:
    """Fetch team data via the immutable CLI (aimaestro-teams.sh list).

    Calls `aimaestro-teams.sh list` — the CLI wraps the teams API and resolves
    auth internally (no direct server-API call, #20).

    Returns:
        List of team dicts returned by the CLI.

    Raises:
        SystemExit: If the CLI is unavailable or returns an unexpected response.
    """
    cli = os.environ.get("AIMAESTRO_CLI", "aimaestro-teams.sh")
    try:
        result = subprocess.run(
            [cli, "list"],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (subprocess.SubprocessError, OSError) as exc:
        print(f"ERROR: Cannot run '{cli} list': {exc}", file=sys.stderr)
        sys.exit(1)

    if result.returncode != 0:
        print(f"ERROR: '{cli} list' failed: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON from '{cli} list': {exc}", file=sys.stderr)
        sys.exit(1)

    # CLI may return a plain list or a wrapper object with a "teams" key
    if isinstance(data, list):
        return data  # type: ignore[return-value]
    if isinstance(data, dict):
        teams = data.get("teams", data.get("data", []))
        if isinstance(teams, list):
            return teams  # type: ignore[return-value]

    print(f"ERROR: Unexpected response structure from '{cli} list'", file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------


def aggregate_registries(
    registries: list[dict[str, Any]],
    agents_index: dict[str, dict[str, Any]],
    states: dict[str, str],
) -> dict[str, Any]:
    """Aggregate data from multiple team registries fetched from the API.

    A team record holds only `agentIds`, so names, titles and hosts are looked up
    in the agent records. A member missing there is reported under its UUID.

    Args:
        registries: List of team dicts returned by the AI Maestro API.
        agents_index: Agent records by UUID.
        states: Agent state (running, hibernated, crashed, never_woken) by UUID.

    Returns:
        Aggregated report data dict.
    """
    total_agents = 0
    all_agents: list[dict[str, Any]] = []
    team_summaries: list[dict[str, Any]] = []
    agent_assignments: dict[str, list[str]] = {}  # agent_name -> list of team names
    all_filled_roles: set[str] = set()

    for data in registries:
        team_name = data.get("team_name", data.get("name", "unknown"))
        agent_ids = [str(i) for i in data.get("agentIds", [])]
        github = data.get("githubProject") or {}
        project = "/".join(str(github[k]) for k in ("owner", "repo") if github.get(k))

        team_roles: set[str] = set()
        team_agent_names: list[str] = []

        for agent_id in agent_ids:
            agent = agents_index.get(agent_id)
            if agent is None:
                agent, status = {}, "not registered"
            else:
                status = states.get(agent_id, "unknown")
            agent_name = str(agent.get("name") or agent_id)
            title = agent.get("governanceTitle")
            role = str(title) if title else "-"

            total_agents += 1
            if title:
                team_roles.add(role)
                all_filled_roles.add(role)
            team_agent_names.append(agent_name)

            all_agents.append(
                {
                    "name": agent_name,
                    "role": role,
                    "team": team_name,
                    "status": status,
                    "host": agent.get("hostName") or agent.get("hostId") or "",
                }
            )

            # Track agent -> teams mapping
            if agent_name not in agent_assignments:
                agent_assignments[agent_name] = []
            agent_assignments[agent_name].append(team_name)

        missing_roles = sorted(ALL_ROLES - team_roles)
        # Use the API-provided team id or name as the identifier
        team_id = data.get("id", data.get("team_id", team_name))

        team_summaries.append(
            {
                "team_name": team_name,
                "team_id": str(team_id),
                "project": project,
                "agent_count": len(agent_ids),
                "agents": team_agent_names,
                "roles_filled": sorted(team_roles),
                "roles_missing": missing_roles,
            }
        )

    unassigned_roles_global = sorted(ALL_ROLES - all_filled_roles)

    return {
        "total_teams": len(registries),
        "total_agents": total_agents,
        "teams": team_summaries,
        "agents": all_agents,
        "agent_assignments": agent_assignments,
        "unassigned_roles_global": unassigned_roles_global,
    }


# ---------------------------------------------------------------------------
# Report formatters
# ---------------------------------------------------------------------------


def format_json(report: dict[str, Any]) -> str:
    """Format report as JSON."""
    output = {
        "success": True,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "report": report,
    }
    return json.dumps(output, indent=2, default=str)


def format_markdown(report: dict[str, Any]) -> str:
    """Format report as Markdown."""
    lines: list[str] = []
    lines.append("# Team Assignments Report")
    lines.append("")
    lines.append(
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
    )
    lines.append("")

    # Summary
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **Total teams**: {report['total_teams']}")
    lines.append(f"- **Total agents**: {report['total_agents']}")
    if report["unassigned_roles_global"]:
        lines.append(
            f"- **Globally unassigned roles**: {', '.join(report['unassigned_roles_global'])}"
        )
    else:
        lines.append("- **All roles assigned** across at least one team")
    lines.append("")

    # Per-team breakdown
    lines.append("## Per-Team Breakdown")
    lines.append("")

    for team in report["teams"]:
        lines.append(f"### {team['team_name']}")
        lines.append("")
        if team["project"]:
            lines.append(f"- **Project**: {team['project']}")
        lines.append(f"- **Team ID**: `{team['team_id']}`")
        lines.append(f"- **Agent count**: {team['agent_count']}")
        lines.append(
            f"- **Roles filled**: {', '.join(team['roles_filled']) if team['roles_filled'] else 'none'}"
        )
        if team["roles_missing"]:
            lines.append(f"- **Roles missing**: {', '.join(team['roles_missing'])}")
        lines.append(
            f"- **Agents**: {', '.join(team['agents']) if team['agents'] else 'none'}"
        )
        lines.append("")

    # Agent assignment matrix
    lines.append("## Agent Assignment Matrix")
    lines.append("")

    if report["agents"]:
        lines.append("| Agent | Role | Team | Status |")
        lines.append("|-------|------|------|--------|")
        for agent in sorted(
            report["agents"], key=lambda a: (a["team"], a["role"], a["name"])
        ):
            lines.append(
                f"| {agent['name']} | {agent['role']} | {agent['team']} | {agent['status']} |"
            )
        lines.append("")

        # Multi-team agents
        multi_team = {
            name: teams
            for name, teams in report["agent_assignments"].items()
            if len(teams) > 1
        }
        if multi_team:
            lines.append("### Multi-Team Agents")
            lines.append("")
            for name, teams in sorted(multi_team.items()):
                lines.append(f"- **{name}**: {', '.join(teams)}")
            lines.append("")
    else:
        lines.append("No agents found in any team registry.")
        lines.append("")

    # Unassigned roles
    lines.append("## Unassigned Roles")
    lines.append("")

    any_missing = False
    for team in report["teams"]:
        if team["roles_missing"]:
            any_missing = True
            lines.append(
                f"- **{team['team_name']}**: {', '.join(team['roles_missing'])}"
            )

    if not any_missing:
        lines.append("All roles are filled in all teams.")
    lines.append("")

    return "\n".join(lines)


def format_text(report: dict[str, Any]) -> str:
    """Format report as plain text."""
    lines: list[str] = []
    lines.append("TEAM ASSIGNMENTS REPORT")
    lines.append("=" * 60)
    lines.append("")
    lines.append(
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
    )
    lines.append(f"Total teams: {report['total_teams']}")
    lines.append(f"Total agents: {report['total_agents']}")
    lines.append("")

    for team in report["teams"]:
        lines.append(f"--- {team['team_name']} ---")
        if team["project"]:
            lines.append(f"  Project: {team['project']}")
        lines.append(f"  Agents ({team['agent_count']}):")
        for agent_name in team["agents"]:
            lines.append(f"    - {agent_name}")
        lines.append(f"  Roles filled: {', '.join(team['roles_filled'])}")
        if team["roles_missing"]:
            lines.append(f"  Roles missing: {', '.join(team['roles_missing'])}")
        lines.append("")

    if report["unassigned_roles_global"]:
        lines.append(
            f"GLOBALLY UNASSIGNED ROLES: {', '.join(report['unassigned_roles_global'])}"
        )
    else:
        lines.append("All roles assigned across at least one team.")
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    """Main entry point.

    Returns:
        Exit code: 0 for success, 1 for error.
    """
    out = AmcosOutput("amcos_generate_team_report")
    parser = argparse.ArgumentParser(
        description="Generate team assignments report via the aimaestro-teams.sh CLI"
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output file path (defaults to stdout)",
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=VALID_FORMATS,
        default=DEFAULT_FORMAT,
        help=f"Output format (default: {DEFAULT_FORMAT})",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print progress to stderr",
    )

    args = parser.parse_args()

    if args.verbose:
        print("Fetching team data via: aimaestro-teams.sh list", file=sys.stderr)

    # Fetch teams via the immutable CLI (exits on CLI/parse error)
    teams = fetch_teams_via_cli()

    if args.verbose:
        print(f"Received {len(teams)} team(s) from API", file=sys.stderr)

    if not teams:
        result = {
            "success": True,
            "warning": "No teams returned by the API",
            "report": {
                "total_teams": 0,
                "total_agents": 0,
                "teams": [],
                "agents": [],
                "agent_assignments": {},
                "unassigned_roles_global": sorted(ALL_ROLES),
            },
        }
        if args.format == "json":
            out.log_json(result, label="empty-report")
            print(json.dumps(result, separators=(",", ":")))
        else:
            out.log("No teams returned by the AI Maestro API.")
        out.summary("DONE", "No teams found")
        out.close()
        return 0

    # Aggregate
    try:
        agents_index = agents_by_id()
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    states, states_error = agent_states()
    if states_error:
        print(f"WARNING: agent states unknown. {states_error}", file=sys.stderr)
    report = aggregate_registries(teams, agents_index, states)

    # Format output
    if args.format == "json":
        output_text = format_json(report)
    elif args.format == "md":
        output_text = format_markdown(report)
    else:
        output_text = format_text(report)

    # Write or print
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output_text + "\n", encoding="utf-8")
        if args.verbose:
            out.log(f"Wrote report to: {output_path}")
        # Print a brief summary to stdout
        summary = {
            "success": True,
            "total_teams": report["total_teams"],
            "total_agents": report["total_agents"],
            "output_file": str(output_path),
        }
        out.log_json(summary, label="summary")
        print(json.dumps(summary, separators=(",", ":")))
    else:
        out.log(output_text)
        print(output_text)

    out.summary("DONE", f"Report generated: {report['total_teams']} teams, {report['total_agents']} agents")
    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
