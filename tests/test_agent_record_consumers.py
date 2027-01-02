"""The team report and the broadcast against the real team and agent records.

`aimaestro-agent.sh list --json` answers with a plain array, and a team holds only
`agentIds`. The broadcast called `.get` on that array and crashed; the report read
an `agents` field that does not exist and always counted 0 agents (#34).

Both scripts run for real; only the frozen CLIs are replaced, by the stubs of
test_team_registry_list.py.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from test_team_registry_list import AGENTS, ROSTER, TEAMS, _stub

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
DELETED = {"id": "uuid-d", "name": "gone-impl-01", "governanceTitle": "member", "status": "deleted"}


def _run(tmp_path: Path, script: str, *args: str, agents: dict[str, object] | None = None) -> subprocess.CompletedProcess[str]:
    teams_cli = _stub(tmp_path / "teams-cli", {"list": TEAMS})
    agent_cli = _stub(
        tmp_path / "agent-cli", {"list": [*AGENTS, DELETED], "hibernation": ROSTER} if agents is None else agents
    )
    amp = tmp_path / "amp-send"
    amp.write_text(f'#!/bin/sh\necho "$1" >> "{amp}.to"\n', encoding="utf-8")
    amp.chmod(0o755)
    env = dict(
        os.environ,
        PATH=f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        AIMAESTRO_CLI=str(teams_cli),
        AIMAESTRO_TEAMS_CLI=str(teams_cli),
        AIMAESTRO_AGENT_CLI=str(agent_cli),
        AIMAESTRO_AGENT_DIR=str(tmp_path),
    )
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, timeout=60, env=env
    )


def _broadcast(tmp_path: Path, *args: str, agents: dict[str, object] | None = None) -> subprocess.CompletedProcess[str]:
    return _run(
        tmp_path, "amcos_notification_protocol.py", "broadcast", "--subject", "s", "--message", "m", *args, agents=agents
    )


def _recipients(tmp_path: Path) -> list[str]:
    log = tmp_path / "amp-send.to"
    return log.read_text(encoding="utf-8").split() if log.exists() else []


def test_broadcast_reaches_the_members_of_the_named_team_only(tmp_path: Path) -> None:
    proc = _broadcast(tmp_path, "--team", "svgbbox-library-team")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert _recipients(tmp_path) == ["svgbbox-impl-01", "svgbbox-tester-01"]


@pytest.mark.parametrize(
    ("args", "cause"), [((), "--agents or --team"), (("--team", "no-such-team"), "not found")]
)
def test_broadcast_never_falls_back_to_every_agent(tmp_path: Path, args: tuple[str, ...], cause: str) -> None:
    """The registry holds every agent of the host, other teams included."""
    proc = _broadcast(tmp_path, *args)
    assert proc.returncode == 1
    assert cause in json.loads(proc.stdout.splitlines()[0])["error"]
    assert _recipients(tmp_path) == []


def test_broadcast_filters_by_governance_title(tmp_path: Path) -> None:
    proc = _broadcast(tmp_path, "--team", "svgbbox-library-team", "--title", "member")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert _recipients(tmp_path) == ["svgbbox-impl-01"]


def test_broadcast_fails_when_the_registry_cannot_be_read(tmp_path: Path) -> None:
    """ "Sent to 0 agents" would look like a real answer."""
    proc = _broadcast(tmp_path, "--team", "svgbbox-library-team", agents={})
    assert proc.returncode == 1
    assert "List agents" in json.loads(proc.stdout.splitlines()[0])["error"]
    assert _recipients(tmp_path) == []


def _report(tmp_path: Path, **kwargs: dict[str, object]) -> tuple[subprocess.CompletedProcess[str], Path]:
    target = tmp_path / "report.json"
    return _run(tmp_path, "amcos_generate_team_report.py", "--format", "json", "--output", str(target), **kwargs), target


def test_report_counts_and_names_the_members(tmp_path: Path) -> None:
    proc, target = _report(tmp_path)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    report = json.loads(target.read_text(encoding="utf-8"))
    report = report.get("report", report)
    assert report["total_agents"] == 4
    team = report["teams"][0]
    assert team["agents"] == ["svgbbox-impl-01", "svgbbox-tester-01", "uuid-gone"]
    assert team["project"] == "Emasoft/svgbbox"
    assert team["roles_filled"] == ["member"]
    assert {a["name"]: a["status"] for a in report["agents"]} == {
        "svgbbox-impl-01": "hibernated",
        "svgbbox-tester-01": "crashed",
        "uuid-gone": "not registered",
        "other-impl-01": "running",
    }


def test_report_fails_when_the_agent_registry_cannot_be_read(tmp_path: Path) -> None:
    proc, target = _report(tmp_path, agents={})
    assert proc.returncode == 1
    assert "List agents" in proc.stderr
    assert not target.exists()


def test_report_reaches_stdout_without_an_output_file(tmp_path: Path) -> None:
    """The help promises stdout; the report used to go to the log file only."""
    proc = _run(tmp_path, "amcos_generate_team_report.py")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "| svgbbox-impl-01 | member | svgbbox-library-team | hibernated |" in proc.stdout
