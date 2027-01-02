"""`amcos_approval_manager.py` and its docs against the server's GovernanceRequest (#35).

The server names the fields id, requestedBy, createdAt and payload.agentId. The
script looked for request_id, requester and created_at, so it kept a local id that
approve and reject do not know, and listed every synced request twice.

The script runs for real; the frozen CLI is replaced by a stub that answers with
the record shape of types/governance-request.ts.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from test_team_registry_list import _stub

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "amcos_approval_manager.py"
TRACK_DOC = ROOT / "skills/amcos-permission-management/references/op-track-pending-approvals.md"
SERVER_ID = "0b7c1a52-1111-4222-8333-444455556666"
RECORD = {
    "id": SERVER_ID,
    "type": "create-agent",
    "requestedBy": "uuid-cos",
    "payload": {"agentId": "uuid-a"},
    "status": "pending",
    "createdAt": "2025-02-05T10:00:00.123Z",
    "updatedAt": "2025-02-05T10:00:00.123Z",
}


def _run(tmp_path: Path, *args: str, answers: dict[str, object]) -> dict[str, object]:
    for name in ("amp-send", "gov-cli"):
        _stub(tmp_path / name, answers if name == "gov-cli" else {})
    env = dict(
        os.environ,
        PATH=f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        AIMAESTRO_GOVERNANCE_CLI=str(tmp_path / "gov-cli"),
        AIMAESTRO_AGENT_DIR=str(tmp_path),
        CLAUDE_PROJECT_DIR=str(tmp_path),
    )
    proc = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, timeout=60, env=env)
    line = next((x for x in proc.stdout.splitlines() if x.startswith("{")), None)
    assert line, proc.stdout + proc.stderr
    return json.loads(line)


def _create(tmp_path: Path, answers: dict[str, object]) -> dict[str, object]:
    return _run(
        tmp_path, "create", "--type", "spawn", "--agent", "impl-01", "--reason", "r", "--requester", "cos", answers=answers
    )


def test_create_keeps_the_id_of_the_server(tmp_path: Path) -> None:
    result = _create(tmp_path, {"request": RECORD})
    assert result["request_id"] == SERVER_ID
    assert Path(str(result["filepath"])).name == f"{SERVER_ID}.yaml"


def test_a_synced_request_is_listed_once_with_its_details(tmp_path: Path) -> None:
    _create(tmp_path, {"request": RECORD})
    listing = _run(tmp_path, "list", "--status", "pending", answers={"requests": [RECORD]})
    assert listing["total_count"] == 1
    request = listing["requests"][0]  # type: ignore[index]
    assert (request["request_id"], request["requester"], request["agent_name"], request["created_at"]) == (
        SERVER_ID,
        "uuid-cos",
        "uuid-a",
        "2025-02-05T10:00:00.123Z",
    )


def test_sync_moves_a_local_request_to_the_id_of_the_server(tmp_path: Path) -> None:
    created = _create(tmp_path, {})
    local = Path(str(created["filepath"]))
    assert local.exists() and local.name != f"{SERVER_ID}.yaml"
    result = _run(tmp_path, "sync", answers={"requests": [], "request": RECORD})
    assert result["synced"] == 1
    assert [p.name for p in local.parent.glob("*.yaml")] == [f"{SERVER_ID}.yaml"]


@pytest.mark.skipif(shutil.which("jq") is None, reason="jq is not installed")
def test_the_documented_jq_filters_find_an_old_request(tmp_path: Path) -> None:
    """Every filter of the tracking procedure runs on a real record and finds it."""
    data = tmp_path / "pending.json"
    data.write_text(json.dumps([RECORD]), encoding="utf-8")
    filters = re.findall(r"jq (?:-r )?(?:--argjson now \S+ )?(?:\\\n\s*)?'([^']+)'", TRACK_DOC.read_text(encoding="utf-8"))
    filters = [f for f in filters if "content.decision" not in f]
    assert len(filters) >= 5, filters
    for expr in filters:
        proc = subprocess.run(
            ["jq", "-r", "--argjson", "now", "1900000000", expr, str(data)], capture_output=True, text=True, timeout=30
        )
        assert proc.returncode == 0, f"{expr}: {proc.stderr}"
        assert proc.stdout.strip() and "null" not in proc.stdout, f"{expr} found nothing: {proc.stdout!r}"
