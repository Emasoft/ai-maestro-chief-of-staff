"""`amcos_team_registry.py list` and `remove-agent` against the real record shapes.

The server's Team record holds `agentIds` (UUIDs) and no member objects, and
Agent.status reads "offline" for a hibernated and for a crashed agent alike.
The script used to read a `team["agents"]` field that does not exist, and wrote
its table to the log file only, so `list` printed no members and `remove-agent`
never found a name (#34).

The script runs for real as a subprocess; only the two frozen CLIs are replaced,
by stubs that answer with the shapes of types/team.ts, types/agent.ts and
GET /api/agents/hibernation.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REGISTRY = Path(__file__).resolve().parent.parent / "scripts" / "amcos_team_registry.py"

TEAMS = {
    "teams": [
        {
            "id": "team-1",
            "name": "svgbbox-library-team",
            "agentIds": ["uuid-a", "uuid-b", "uuid-gone"],
            "githubProject": {"owner": "Emasoft", "repo": "svgbbox", "number": 3},
            "updatedAt": "2027-01-01T10:00:00Z",
        },
        {"id": "team-2", "name": "other-api-team", "agentIds": ["uuid-c"]},
    ]
}
AGENTS = [
    {"id": "uuid-a", "name": "svgbbox-impl-01", "governanceTitle": "member", "hostName": "mac-mini", "status": "offline"},
    {"id": "uuid-b", "name": "svgbbox-tester-01", "governanceTitle": None, "hostId": "local", "status": "offline"},
    {"id": "uuid-c", "name": "other-impl-01", "hostId": "local", "status": "active"},
]
ROSTER = {
    "agents": [
        {"agentId": "uuid-a", "name": "svgbbox-impl-01", "state": "hibernated"},
        {"agentId": "uuid-b", "name": "svgbbox-tester-01", "state": "crashed"},
        {"agentId": "uuid-c", "name": "other-impl-01", "state": "running"},
    ],
    "counts": {},
}


def _stub(path: Path, answers: dict[str, object]) -> Path:
    """Write a CLI that logs its argv and answers by first argument; unknown verbs fail."""
    cases = ""
    for verb, answer in answers.items():
        data = path.with_name(f"{path.name}-{verb}.json")
        data.write_text(json.dumps(answer), encoding="utf-8")
        cases += f'  {verb}) cat "{data}" ;;\n'
    path.write_text(
        f'#!/bin/sh\necho "$@" >> "{path}.argv"\ncase "$1" in\n{cases}'
        '  *) echo "Error: $1 unavailable" >&2; exit 1 ;;\nesac\n',
        encoding="utf-8",
    )
    path.chmod(0o755)
    return path


def _run(
    tmp_path: Path,
    *args: str,
    teams: dict[str, object] | None = None,
    agents: dict[str, object] | None = None,
) -> subprocess.CompletedProcess[str]:
    teams_cli = _stub(tmp_path / "teams-cli", {"list": TEAMS, "update": {"ok": True}} if teams is None else teams)
    agent_cli = _stub(tmp_path / "agent-cli", {"list": AGENTS, "hibernation": ROSTER} if agents is None else agents)
    env = dict(
        os.environ,
        AIMAESTRO_TEAMS_CLI=str(teams_cli),
        AIMAESTRO_AGENT_CLI=str(agent_cli),
        AIMAESTRO_AGENT_DIR=str(tmp_path),
    )
    return subprocess.run(
        [sys.executable, str(REGISTRY), *args], capture_output=True, text=True, timeout=60, env=env
    )


def _row(stdout: str, name: str) -> list[str]:
    rows = [line.split() for line in stdout.splitlines() if line.startswith(name)]
    assert len(rows) == 1, f"expected one row for {name}: {stdout!r}"
    return rows[0]


def test_list_prints_each_member_with_its_real_state(tmp_path: Path) -> None:
    """Members reach stdout, and hibernated is told apart from crashed."""
    proc = _run(tmp_path, "list", "--team", "svgbbox-library-team")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert _row(proc.stdout, "svgbbox-impl-01") == ["svgbbox-impl-01", "member", "mac-mini", "hibernated"]
    assert _row(proc.stdout, "svgbbox-tester-01") == ["svgbbox-tester-01", "-", "local", "crashed"]
    assert "Repository: Emasoft/svgbbox" in proc.stdout
    assert "other-impl-01" not in proc.stdout, "another team's member leaked into the listing"


def test_list_names_a_member_missing_from_the_agent_registry(tmp_path: Path) -> None:
    """A dangling UUID is shown, not dropped."""
    proc = _run(tmp_path, "list", "--team", "svgbbox-library-team")
    assert "uuid-gone (not in the agent registry)" in proc.stdout


def test_list_without_team_prints_every_team(tmp_path: Path) -> None:
    proc = _run(tmp_path, "list")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert _row(proc.stdout, "svgbbox-impl-01")[-1] == "hibernated"
    assert _row(proc.stdout, "other-impl-01")[-1] == "running"


def test_list_says_so_when_states_cannot_be_read(tmp_path: Path) -> None:
    """No state is invented from Agent.status when the roster call fails."""
    proc = _run(tmp_path, "list", "--team", "svgbbox-library-team", agents={"list": AGENTS})
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert _row(proc.stdout, "svgbbox-impl-01")[-1] == "unknown"
    assert "States unknown. Read agent states: Error: hibernation unavailable" in proc.stdout


@pytest.mark.parametrize(
    ("broken", "cause"),
    [({"teams": {}}, "List teams"), ({"agents": {}}, "List agents")],
)
def test_list_fails_when_a_registry_cannot_be_read(
    tmp_path: Path, broken: dict[str, dict[str, object]], cause: str
) -> None:
    """An unreadable registry is an error, never "team not found" or an empty table."""
    proc = _run(tmp_path, "list", "--team", "svgbbox-library-team", **broken)
    assert proc.returncode == 1
    assert cause in proc.stdout
    assert "not found" not in proc.stdout


def test_remove_agent_keeps_every_other_member(tmp_path: Path) -> None:
    """Only the named member goes. The CLI's own `remove-agent` would drop them all (ai-maestro#194)."""
    proc = _run(tmp_path, "remove-agent", "--team", "svgbbox-library-team", "--agent-name", "svgbbox-impl-01")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    argv = (tmp_path / "teams-cli.argv").read_text(encoding="utf-8").splitlines()
    assert argv == ["list", "update team-1 --agents uuid-b,uuid-gone"]


def test_remove_agent_refuses_an_agent_of_another_team(tmp_path: Path) -> None:
    proc = _run(tmp_path, "remove-agent", "--team", "svgbbox-library-team", "--agent-name", "other-impl-01")
    assert proc.returncode == 1
    assert "not found in team" in proc.stdout
    argv = (tmp_path / "teams-cli.argv").read_text(encoding="utf-8")
    assert "update" not in argv, "the removal was sent for a non-member"
