"""The team report against the real team and agent records.

`aimaestro-agent.sh list --json` answers with a plain array, and a team holds only
`agentIds`. The report read an `agents` field that does not exist and always
counted 0 agents (#34).

The script runs for real; only the frozen CLIs are replaced, by the stubs of
test_team_registry_list.py.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from test_team_registry_list import AGENTS, ROSTER, TEAMS, _stub

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def _run(tmp_path: Path, script: str, *args: str, agents: dict[str, object] | None = None) -> subprocess.CompletedProcess[str]:
    teams_cli = _stub(tmp_path / "teams-cli", {"list": TEAMS})
    agent_cli = _stub(
        tmp_path / "agent-cli", {"list": AGENTS, "hibernation": ROSTER} if agents is None else agents
    )
    env = dict(
        os.environ,
        AIMAESTRO_CLI=str(teams_cli),
        AIMAESTRO_TEAMS_CLI=str(teams_cli),
        AIMAESTRO_AGENT_CLI=str(agent_cli),
        AIMAESTRO_AGENT_DIR=str(tmp_path),
    )
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, timeout=60, env=env
    )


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
