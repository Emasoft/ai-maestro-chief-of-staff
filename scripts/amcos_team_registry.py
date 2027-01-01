#!/usr/bin/env python3
"""
AMCOS Team Registry Manager

Manages team registries via the immutable AI Maestro CLI layer (#20).
Creates, updates, and queries teams and their agent memberships by calling
the frozen-interface CLIs (aimaestro-teams.sh / aimaestro-agent.sh), which
wrap the server API and resolve auth internally — never the HTTP API directly.

Usage:
    python amcos_team_registry.py create --team <name> --repo <url> [--project-board <url>]
    python amcos_team_registry.py add-agent --team <name> --agent-name <name> --role <role> --plugin <plugin> --host <host>
    python amcos_team_registry.py remove-agent --team <name> --agent-name <name>
    python amcos_team_registry.py update-status --team <name> --agent-name <name> --status <status>
    python amcos_team_registry.py list [--team <name>]
    python amcos_team_registry.py kanban-velocity --team <name>
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any

from amcos_kanban import ensure_kanban_columns, kanban_velocity
from amcos_output_utils import AmcosOutput

# Frozen-CLI names, env-overridable exactly like amcos_notify_agent.py (#20).
# The CLIs wrap the teams/agents API and resolve auth internally; this script
# shells out to them and never touches the HTTP API.
TEAMS_CLI = os.environ.get("AIMAESTRO_TEAMS_CLI", "aimaestro-teams.sh")
AGENT_CLI = os.environ.get("AIMAESTRO_AGENT_CLI", "aimaestro-agent.sh")
AMP_KANBAN_LIST_CLI = os.environ.get("AMP_KANBAN_LIST_CLI", "amp-kanban-list.sh")


# Role constraints for team composition validation.
# All worker roles map to governance role "member".
class RoleConstraint:
    """Role constraint data."""

    def __init__(
        self,
        min_count: int,
        max_count: int,
        plugin: str,
        governance_role: str = "member",
    ):
        self.min = min_count
        self.max = max_count
        self.plugin = plugin
        # Governance role used when registering the agent with the CLI
        self.governance_role = governance_role


ROLE_CONSTRAINTS: dict[str, RoleConstraint] = {
    "orchestrator": RoleConstraint(1, 1, "ai-maestro-orchestrator-agent", "member"),
    "architect": RoleConstraint(1, 1, "ai-maestro-architect-agent", "member"),
    "integrator": RoleConstraint(0, 10, "ai-maestro-integrator-agent", "member"),
    "programmer": RoleConstraint(1, 20, "ai-maestro-programmer-agent", "member"),
}


def get_timestamp() -> str:
    """Get current ISO8601 timestamp."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _run_cli(argv: list[str], context: str) -> dict[str, Any]:
    """Run a frozen-CLI command, returning a result dict.

    Preserves the caller contract used throughout this module:
      - success: {"success": True} with parsed JSON under "data" (object/array)
        or the raw text under "raw" (when stdout is non-JSON but non-empty);
      - failure: {"success": False, "error": "<context>: <detail>"}.
    The CLI resolves auth internally and prints "Error: ..." to stderr on
    non-zero exit (see aimaestro-teams.sh / aimaestro-agent.sh).
    """
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=30)
    except (subprocess.SubprocessError, OSError) as exc:
        return {"success": False, "error": f"{context}: CLI invocation failed: {exc}"}
    if result.returncode != 0:
        return {
            "success": False,
            "error": f"{context}: {result.stderr.strip() or 'non-zero exit'}",
        }
    out = result.stdout.strip()
    if not out:
        return {"success": True}
    if out.startswith(("{", "[")):
        try:
            return {"success": True, "data": json.loads(out)}
        except json.JSONDecodeError:
            return {"success": True, "raw": out}
    return {"success": True, "raw": out}


def _parse_repo_url(repo_url: str) -> tuple[str, str]:
    """Decompose a GitHub repo URL into (owner, repo).

    Accepts https://github.com/<owner>/<repo> or the same with a trailing
    '.git'. Strips scheme/host and the optional '.git' suffix. Raises
    ValueError when the URL does not contain an <owner>/<repo> pair.
    """
    # Drop scheme (anything up to '://') if present, then drop the host segment.
    path = repo_url.split("://", 1)[-1]
    if "/" in path:
        path = path.split("/", 1)[1]  # strip the host (e.g. github.com)
    path = path.strip("/")
    if path.endswith(".git"):
        path = path[: -len(".git")]
    parts = [p for p in path.split("/") if p]
    if len(parts) < 2:
        raise ValueError(
            f"Cannot parse owner/repo from repository URL: {repo_url!r}"
        )
    return parts[0], parts[1]


def validate_team_name(name: str) -> tuple[bool, str]:
    """Validate team name format: <repo>-<type>-team."""
    if not name.endswith("-team"):
        return False, "Team name must end with '-team'"

    parts = name.rsplit("-", 2)
    if len(parts) < 3:
        return False, "Team name must be: <repo-name>-<project-type>-team"

    return True, "Valid"


def _parse_project_board_url(board_url: str) -> tuple[str, int, str | None]:
    """Decompose a GitHub Projects-v2 URL into (owner, number, repo_or_None).

    The board NUMBER is the identity — `owner` alone names no board, which is why
    the server requires `number` and why the CLI refuses `--gh-owner` without
    `--gh-number`. Three accepted shapes:

        github.com/<owner>/<repo>/projects/<n>   -> (owner, n, repo)  full CRUD
        github.com/orgs/<owner>/projects/<n>     -> (owner, n, None)  browse-only
        github.com/users/<owner>/projects/<n>    -> (owner, n, None)  browse-only

    `repo` is returned as None — NEVER substituted — for an org/user board. The
    server treats a repo-less link as browse-only precisely because task CRUD has
    to file issues into a real repo; inventing one (the `repo = owner` fallback
    that ai-maestro#133 deleted from the UI) yields a link that validates and then
    points at a repo-scoped board that does not exist. A caller's separate repo
    URL is NOT folded in here either: doing so would silently promote a
    browse-only board to CRUD-capable based on an input the board URL never
    named.

    Raises ValueError on anything else, rather than guessing — a malformed board
    URL that silently produced no board is how the old code path stayed broken
    without anyone noticing.
    """
    path = board_url.split("://", 1)[-1]
    if "/" in path:
        path = path.split("/", 1)[1]  # strip the host (e.g. github.com)
    parts = [p for p in path.strip("/").split("/") if p]

    # ORDER IS LOAD-BEARING: orgs|users/<owner>/projects/<n> is ALSO 4 segments
    # with "projects" at index 2, so it matches the repo-scoped shape below. Test
    # it first or an org board parses as owner="orgs", repo=<the real owner> — a
    # link that validates and points nowhere, which is the exact failure this
    # helper exists to prevent.
    repo: str | None
    if len(parts) == 4 and parts[0] in ("orgs", "users") and parts[2] == "projects":
        owner, repo, number = parts[1], None, parts[3]
    # <owner>/<repo>/projects/<n>
    elif len(parts) == 4 and parts[2] == "projects":
        owner, repo, number = parts[0], parts[1], parts[3]
    else:
        raise ValueError(
            f"Cannot parse a GitHub Projects-v2 board from URL: {board_url!r}. "
            "Expected github.com/<owner>/<repo>/projects/<n>, "
            "github.com/orgs/<owner>/projects/<n>, or "
            "github.com/users/<owner>/projects/<n>."
        )

    if not number.isdigit() or int(number) < 1:
        raise ValueError(
            f"Board number must be a positive integer, got {number!r} "
            f"from URL: {board_url!r}"
        )
    return owner, int(number), repo


def create_team(
    team_name: str, repo_url: str, project_board_url: str | None = None
) -> dict[str, Any]:
    """Create a new team via the immutable CLI (aimaestro-teams.sh create)."""
    # Validate team name format locally before invoking the CLI
    valid, msg = validate_team_name(team_name)
    if not valid:
        raise ValueError(msg)

    # Parsed for validation only — a malformed repo URL must still fail loudly
    # here, even though it no longer feeds githubProject (see below).
    owner, repo = _parse_repo_url(repo_url)
    argv = [TEAMS_CLI, "create", "--name", team_name]

    # `created_by` is dropped: the server infers the creator from CLI/AID auth.
    #
    # githubProject is built ONLY from the board URL. It used to be built from
    # repo_url as {owner, repo} with no number — which the server has rejected
    # since de060a50, because `number` is required and the object is .strict().
    # So this path could not succeed; ai-maestro#137 fixed the CLI half and this
    # is the caller half.
    #
    # repo_url is deliberately NOT folded in as a fallback repo. The board URL is
    # the only thing that says which repo backs the board, and supplying a
    # different one would silently promote a browse-only org board to
    # CRUD-capable — the same fabrication ai-maestro#133 removed from the UI.
    if project_board_url:
        board_owner, board_number, board_repo = _parse_project_board_url(
            project_board_url
        )
        argv += ["--gh-owner", board_owner, "--gh-number", str(board_number)]
        if board_repo is not None:
            argv += ["--gh-repo", board_repo]
        else:
            print(
                f"Note: {project_board_url} is an org/user-level board — the team "
                "kanban will be browse-only (task CRUD needs a repo-scoped board "
                "so issues have somewhere to be filed).",
                file=sys.stderr,
            )
    else:
        # Loud, because the previous code SILENTLY attached owner/repo here and
        # the caller had no way to know the association never landed. The server
        # models the repo only inside githubProject, so with no board there is
        # nowhere to put it.
        print(
            f"Note: no project board URL given, so {owner}/{repo} is not recorded "
            "on the team — the server carries a repo only inside githubProject, "
            "which requires a board number. Pass a /projects/<n> URL to link one.",
            file=sys.stderr,
        )
    result = _run_cli(argv, f"Create team '{team_name}'")
    if not result.get("success"):
        return result

    # COS#11 / #26: after a successful create, ensure the new board carries the
    # canonical 22-column set (the TRDD `column:` enum, which COS owns).
    # design (c) verify-and-correct: this GETs the board and only --sets on
    # drift, so the common case (server default already matches) is a no-op.
    # Fail-fast — propagate any CLI error from the column-ensure as the create
    # result so a half-configured team is never reported as a clean success.
    team_id = _extract_created_team_id(result.get("data"))
    if team_id is None:
        return {
            "success": False,
            "error": (
                f"Create team '{team_name}': succeeded but could not resolve the "
                "new team id from the CLI response to ensure kanban columns "
                f"(got: {result.get('data')!r})"
            ),
        }
    kanban_result = ensure_kanban_columns(team_id, _run_cli, TEAMS_CLI)
    if not kanban_result.get("success"):
        return kanban_result
    result["kanban"] = kanban_result
    return result


def _extract_created_team_id(create_data: Any) -> str | None:
    """Resolve the new team's id from `aimaestro-teams.sh create` output.

    The server returns `{team: {id, ...}, needsChiefOfStaff} ` (verified:
    ai-maestro services/teams-service.ts createTeam → POST /api/teams). Also
    tolerate a bare team object `{id, ...}` in case the wire shape ever
    flattens, mirroring _resolve_team_id's id/_id/name tolerance. Returns the
    id string, or None when it cannot be resolved (caller fails fast).
    """
    if not isinstance(create_data, dict):
        return None
    team = create_data.get("team")
    if not isinstance(team, dict):
        team = create_data  # bare team object fallback
    tid = team.get("id") or team.get("_id")
    return str(tid) if tid else None


def add_agent(
    team_id: str,
    agent_name: str,
    role: str,
    plugin: str,
    host: str,
    ai_maestro_address: str | None = None,
) -> dict[str, Any]:
    """Add an agent to a team via the immutable CLI (aimaestro-agent.sh create).

    Cross-CLI: team membership for a brand-new agent is created through the
    agent CLI's `create` (which accepts --team/--title/--plugin/--label).
    """
    # Validate role locally
    if role not in ROLE_CONSTRAINTS:
        raise ValueError(
            f"Invalid role: {role}. Valid roles: {list(ROLE_CONSTRAINTS.keys())}"
        )

    # Check plugin matches role
    expected_plugin = ROLE_CONSTRAINTS[role].plugin
    if plugin != expected_plugin:
        raise ValueError(
            f"Role '{role}' requires plugin '{expected_plugin}', got '{plugin}'"
        )

    governance_role = ROLE_CONSTRAINTS[role].governance_role

    # UNBLOCKED by hub TRDD-IBKR7F74 (82839c34, verified in the deployed
    # agent-commands.sh cmd_create): --dir is now OPTIONAL, defaulting to
    # ~/agents/<name>/ (the only location the server accepts anyway), and
    # create carries --title/--team/--plugin. --no-session = register only
    # ("just register" per the CLI's own help) — a registry add must never
    # spawn a live session as a side effect. host/ai_maestro_address stay
    # server-inferred (dropped).
    _ = (host, ai_maestro_address)  # server-inferred; kept in the signature for callers
    argv = [
        AGENT_CLI, "create", agent_name,
        "--no-session",
        "--team", team_id,
        "--title", governance_role,
        "--plugin", plugin,
    ]
    return _run_cli(argv, f"Add agent '{agent_name}' to team '{team_id}'")


def remove_agent(team: dict[str, Any], agent_id: str) -> dict[str, Any]:
    """Remove an agent from a team by sending the remaining members.

    Not `aimaestro-teams.sh remove-agent`: that verb reads the current members
    from the wrong level of the response, so it sends an empty list and drops
    everybody (ai-maestro#194). `update --agents` takes the whole list from us.
    """
    team_id = str(team["id"])
    remaining = [str(a) for a in team.get("agentIds", []) if a != agent_id]
    argv = [TEAMS_CLI, "update", team_id, "--agents", ",".join(remaining)]
    return _run_cli(argv, f"Remove agent '{agent_id}' from team '{team_id}'")


def update_team(team_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    """Update a team via the immutable CLI (aimaestro-teams.sh update).

    Maps known `updates` keys to verified flags; unknown keys are skipped
    with a stderr warning (never crash).
    """
    # Verified aimaestro-teams.sh update flag surface.
    key_to_flag = {
        "name": "--name",
        "description": "--description",
        "agents": "--agents",
        "orchestrator": "--orchestrator",
    }
    argv = [TEAMS_CLI, "update", team_id]
    for key, value in updates.items():
        flag = key_to_flag.get(key)
        if flag is None:
            print(
                f"Warning: update_team: unknown key '{key}' has no "
                "aimaestro-teams.sh update flag — skipped.",
                file=sys.stderr,
            )
            continue
        argv.extend([flag, str(value)])
    return _run_cli(argv, f"Update team '{team_id}'")


def list_teams() -> dict[str, Any]:
    """List all teams via the immutable CLI (aimaestro-teams.sh list).

    Returns {"success": True, "teams": [...]} so callers keep doing
    data.get("teams", []); on failure returns {"success": False, "error": ...}.
    The CLI may return a plain array or a {"teams": [...]} wrapper.
    """
    result = _run_cli([TEAMS_CLI, "list"], "List teams")
    if not result.get("success"):
        return result
    data = result.get("data")
    if isinstance(data, list):
        teams = data
    elif isinstance(data, dict):
        teams = data.get("teams", [])
    else:
        teams = []
    return {"success": True, "teams": teams}


def get_team_by_name(team_name: str) -> dict[str, Any] | None:
    """Find a team by name from the CLI. Returns the team dict or None.

    Raises if the teams cannot be read: "no such team" would be a false answer.
    """
    data = list_teams()
    if not data.get("success"):
        raise RuntimeError(data.get("error", "List teams failed"))
    teams = data.get("teams", [])
    for team in teams:
        if team.get("name") == team_name:
            return team
    return None


def _resolve_team_id(team_name: str) -> str:
    """Resolve a team name to its id. Raises if not found."""
    team = get_team_by_name(team_name)
    if team is None:
        raise ValueError(f"Team '{team_name}' not found")
    # The registry may use 'id', '_id', or 'name' as identifier
    return str(team.get("id") or team.get("_id") or team["name"])


def _agents_by_id() -> dict[str, dict[str, Any]]:
    """Index every registered agent by UUID (aimaestro-agent.sh list --json).

    A team record holds only `agentIds`; names, titles and hosts live on the
    agent records. Raises if the registry cannot be read: a roster without
    names would look like a real answer.
    """
    result = _run_cli([AGENT_CLI, "list", "--json"], "List agents")
    if not result.get("success"):
        raise RuntimeError(result.get("error", "List agents failed"))
    agents = result.get("data")
    if not isinstance(agents, list):
        raise RuntimeError("List agents: expected a JSON array")
    return {str(a["id"]): a for a in agents if a.get("id")}


def _agent_states() -> tuple[dict[str, str], str | None]:
    """Map agent UUID to running | hibernated | crashed | never_woken.

    Agent.status cannot tell these apart: a hibernated and a crashed agent both
    read "offline". Returns (states, None), or ({}, error) when the roster
    cannot be read, so the caller can still list the members and say why the
    states are missing.
    """
    result = _run_cli([AGENT_CLI, "hibernation", "--json"], "Read agent states")
    if not result.get("success"):
        return {}, str(result.get("error", "Read agent states failed"))
    data = result.get("data")
    if not isinstance(data, dict) or not isinstance(data.get("agents"), list):
        return {}, "Read agent states: unexpected response shape"
    return {
        str(a["agentId"]): str(a.get("state", "unknown"))
        for a in data["agents"]
        if a.get("agentId")
    }, None


def _resolve_agent_id(team: dict[str, Any], agent_name: str) -> str:
    """Resolve an agent name to its UUID within a team. Raises if not found."""
    agents = _agents_by_id()
    for agent_id in team.get("agentIds", []):
        if agents.get(agent_id, {}).get("name") == agent_name:
            return str(agent_id)
    raise ValueError(
        f"Agent '{agent_name}' not found in team '{team.get('name', '?')}'"
    )


def format_team_list(
    team: dict[str, Any],
    agents: dict[str, dict[str, Any]],
    states: dict[str, str],
) -> str:
    """Format a single team's members as a readable table."""
    github = team.get("githubProject") or {}
    repository = "/".join(str(github[k]) for k in ("owner", "repo") if github.get(k))
    lines = [
        f"Team: {team.get('name', 'unknown')}",
        f"Repository: {repository or 'N/A'}",
        "",
        "Agents:",
        "-" * 80,
        f"{'Name':<30} {'Title':<18} {'Host':<18} {'State':<12}",
        "-" * 80,
    ]
    for agent_id in team.get("agentIds", []):
        agent = agents.get(agent_id)
        if agent is None:
            lines.append(f"{agent_id} (not in the agent registry)")
            continue
        host = agent.get("hostName") or agent.get("hostId") or "?"
        lines.append(
            f"{agent.get('name', '?'):<30} {agent.get('governanceTitle') or '-':<18} "
            f"{host:<18} {states.get(agent_id, 'unknown'):<12}"
        )
    lines.append("")
    lines.append(f"Last Updated: {team.get('updatedAt', 'N/A')}")
    return "\n".join(lines)


def format_listing(teams: list[dict[str, Any]]) -> str:
    """Format the members of every given team, resolving names and states once."""
    if not teams:
        return "No teams registered."
    agents = _agents_by_id()
    states, states_error = _agent_states()
    blocks = [format_team_list(team, agents, states) for team in teams]
    if states_error:
        blocks.append(f"States unknown. {states_error}")
    return "\n\n".join(blocks)


def main() -> int:
    out = AmcosOutput("amcos_team_registry")
    parser = argparse.ArgumentParser(
        description="AMCOS Team Registry Manager (immutable CLI layer)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Create a new team
    python amcos_team_registry.py create --team svgbbox-library-team \\
        --repo https://github.com/Emasoft/svgbbox \\
        --project-board https://github.com/orgs/Emasoft/projects/12

    # Add an agent
    python amcos_team_registry.py add-agent --team svgbbox-library-team \\
        --agent-name svgbbox-programmer-001 --role programmer \\
        --plugin ai-maestro-programmer-agent --host macbook-dev-01

    # Remove an agent
    python amcos_team_registry.py remove-agent --team svgbbox-library-team \\
        --agent-name svgbbox-programmer-001

    # Update agent status
    python amcos_team_registry.py update-status --team svgbbox-library-team \\
        --agent-name svgbbox-programmer-001 --status hibernated

    # List all teams
    python amcos_team_registry.py list

    # List a specific team
    python amcos_team_registry.py list --team svgbbox-library-team
        """,
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Create command
    create_parser = subparsers.add_parser("create", help="Create a new team")
    create_parser.add_argument("--team", required=True, help="Team name")
    create_parser.add_argument("--repo", required=True, help="GitHub repository URL")
    create_parser.add_argument("--project-board", help="GitHub Projects board URL")

    # Add agent command
    add_parser = subparsers.add_parser("add-agent", help="Add agent to team")
    add_parser.add_argument("--team", required=True, help="Team name")
    add_parser.add_argument("--agent-name", required=True, help="Agent name")
    add_parser.add_argument("--role", required=True, help="Agent role")
    add_parser.add_argument("--plugin", required=True, help="Plugin name")
    add_parser.add_argument("--host", required=True, help="Host machine")
    add_parser.add_argument(
        "--address", help="AI Maestro address (default: agent name)"
    )

    # Remove agent command
    remove_parser = subparsers.add_parser("remove-agent", help="Remove agent from team")
    remove_parser.add_argument("--team", required=True, help="Team name")
    remove_parser.add_argument(
        "--agent-name", required=True, help="Agent name to remove"
    )

    # Update status command
    status_parser = subparsers.add_parser("update-status", help="Update agent status")
    status_parser.add_argument("--team", required=True, help="Team name")
    status_parser.add_argument("--agent-name", required=True, help="Agent name")
    status_parser.add_argument("--status", required=True, help="New status")

    # List command
    list_parser = subparsers.add_parser("list", help="List teams and agents")
    list_parser.add_argument("--team", help="Team name (omit to list all teams)")

    # Kanban velocity command (COS#11 parts 2-4): read-only per-column /
    # per-assignee task distribution over the team board.
    velocity_parser = subparsers.add_parser(
        "kanban-velocity", help="Per-column / per-assignee task counts for a team"
    )
    velocity_parser.add_argument("--team", required=True, help="Team name")

    args = parser.parse_args()

    try:
        if args.command == "create":
            result = create_team(args.team, args.repo, args.project_board)
            out.log(f"Created team: {args.team}")
            out.log_json(result, label="create")
            print(json.dumps(result, separators=(",", ":")))
            out.summary("DONE", f"Team '{args.team}' created")
            out.close()
            return 0 if result.get("success") else 1

        elif args.command == "add-agent":
            team_id = _resolve_team_id(args.team)
            result = add_agent(
                team_id,
                args.agent_name,
                args.role,
                args.plugin,
                args.host,
                args.address,
            )
            out.log(f"Add agent '{args.agent_name}' to team '{args.team}'")
            out.log_json(result, label="add-agent")
            print(json.dumps(result, separators=(",", ":")))
            if result.get("success"):
                out.summary("DONE", f"Agent '{args.agent_name}' added to '{args.team}'")
                out.close()
                return 0
            out.summary("FAILED", result.get("error", "add-agent failed"))
            out.close()
            return 1

        elif args.command == "remove-agent":
            team = get_team_by_name(args.team)
            if team is None:
                raise ValueError(f"Team '{args.team}' not found")
            agent_id = _resolve_agent_id(team, args.agent_name)
            result = remove_agent(team, agent_id)
            out.log(f"Remove agent '{args.agent_name}' from team '{args.team}'")
            out.log_json(result, label="remove-agent")
            print(json.dumps(result, separators=(",", ":")))
            if result.get("success"):
                out.summary(
                    "DONE", f"Agent '{args.agent_name}' removed from '{args.team}'"
                )
                out.close()
                return 0
            out.summary("FAILED", result.get("error", "remove-agent failed"))
            out.close()
            return 1

        elif args.command == "update-status":
            team = get_team_by_name(args.team)
            if team is None:
                raise ValueError(f"Team '{args.team}' not found")

            valid_statuses = ["active", "hibernated", "offline", "terminated"]
            if args.status not in valid_statuses:
                raise ValueError(
                    f"Invalid status: {args.status}. Valid: {valid_statuses}"
                )

            # REFUSED by the ai-maestro#76 ruling (reaffirmed at TRDD-IBKR7F74
            # close, 6679475f): registry status must REFLECT REALITY and is
            # never independently writable — no status-set verb will ever ship.
            # Change the reality instead, via lifecycle ACTIONS (hibernate /
            # wake / delete); the status then follows. Permanent, not pending.
            result = {
                "success": False,
                "error": (
                    "update-status REFUSED (ai-maestro#76 ruling): agent status "
                    "reflects reality and is never independently writable. Use "
                    "the lifecycle actions instead — amcos_hibernate_agent.py / "
                    "amcos_wake_agent.py / aimaestro-agent.sh delete."
                ),
            }
            out.log(f"update-status '{args.agent_name}' -> '{args.status}'")
            out.log_json(result, label="update-status")
            print(json.dumps(result, separators=(",", ":")))
            out.summary("FAILED", result["error"])
            out.close()
            return 1

        elif args.command == "list":
            if args.team:
                team = get_team_by_name(args.team)
                if team is None:
                    raise ValueError(f"Team '{args.team}' not found")
                teams = [team]
            else:
                data = list_teams()
                if not data.get("success"):
                    raise RuntimeError(data.get("error", "List teams failed"))
                teams = data["teams"]
            listing = format_listing(teams)
            out.log(listing)
            print(listing)
            out.summary("DONE", "Team listing complete")
            out.close()
            return 0

        elif args.command == "kanban-velocity":
            team_id = _resolve_team_id(args.team)
            result = kanban_velocity(team_id, _run_cli, AMP_KANBAN_LIST_CLI)
            out.log(f"kanban-velocity for team '{args.team}'")
            out.log_json(result, label="kanban-velocity")
            print(json.dumps(result, separators=(",", ":")))
            if result.get("success"):
                out.summary("DONE", f"velocity for '{args.team}': {result.get('total', 0)} tasks")
                out.close()
                return 0
            out.summary("FAILED", result.get("error", "kanban-velocity failed"))
            out.close()
            return 1

    except Exception as e:
        out.log(f"Error: {e}")
        # summary() is the only AmcosOutput method that reaches stdout; log()
        # writes to the timestamped log file alone. Without this line an
        # exception here exits 1 with zero stdout AND zero stderr, so the
        # operator sees nothing at all (TRDD-MFLFDHF5).
        out.summary("FAILED", f"Error: {e}")
        out.close()
        return 1

    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
