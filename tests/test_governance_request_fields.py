"""`amcos_approval_manager.py` and its docs against the real approval paths (#35).

The server's request queue serves other hosts only: it refuses its own host and
any type outside its list. Same-host approvals go to the MANAGER by AMP. The
script sent every request to the server without the flags the CLI requires, and
its message had a type amp-send refuses, so a request reached nobody.

The script runs for real. The two CLIs are replaced by stubs that answer with the
record of types/governance-request.ts. They refuse a missing flag, AID_AUTH or
agentId, the own host, an unknown request type and an unknown message type.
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

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "amcos_approval_manager.py"
REFS = ROOT / "skills/amcos-permission-management/references"
SERVER_ID = "0b7c1a52-1111-4222-8333-444455556666"
RECORD = {
    "id": SERVER_ID,
    "type": "configure-agent",
    "requestedBy": "uuid-cos",
    "payload": {"agentId": "uuid-a"},
    "status": "pending",
    "createdAt": "2025-02-05T10:00:00.123Z",
    "updatedAt": "2025-02-05T10:00:00.123Z",
}
PAYLOAD = '{"agentId": "uuid-a", "configuration": {"operation": "add-plugin", "scope": "local"}}'
LOCAL = ("create", "--type", "spawn", "--agent", "impl-01", "--reason", "r", "--requester", "cos")
REMOTE = (
    "create", "--type", "configure-agent", "--agent", "impl-01", "--reason", "r", "--requester", "cos",
    "--target-host", "other-host", "--payload-json", PAYLOAD,
)  # fmt: skip

GOV_STUB = """#!/bin/sh
printf '%s\\n' "$*" >> "{dir}/gov.argv"
[ -e "{dir}/server-down" ] && {{ echo "Error: request failed (network)" >&2; exit 1; }}
case "$1" in
  request)
    case "$*" in *"--target-host "*"--role "*) ;; *) echo "Error: --type, --target-host and --role are required" >&2; exit 1 ;; esac
    case "$3" in add-to-team|remove-from-team|assign-cos|remove-cos|transfer-agent|configure-agent) ;; *) echo "Error: HTTP 400 type" >&2; exit 1 ;; esac
    case "$*" in *"--target-host this-host "*) echo "Error: HTTP 400 Target host cannot be self" >&2; exit 1 ;; esac
    case "$*" in *'"agentId"'*) ;; *) echo "Error: HTTP 400 payload.agentId" >&2; exit 1 ;; esac
    [ -n "$AID_AUTH" ] || {{ echo "Error: --password and --requested-by are required without AID_AUTH" >&2; exit 1; }}
    cat "{dir}/record.json" ;;
  requests)
    all="$*"; want="${{all##*--status }}"; want="${{want%% *}}"
    case "$all" in *"--status "*) grep -q "\\"status\\": \\"$want\\"" "{dir}/record.json" || {{ echo '[]'; exit 0; }} ;; esac
    printf '[%s]' "$(cat "{dir}/record.json")" ;;
  status) cat "{dir}/status.json" ;;
  approve|reject) [ -e "{dir}/refuse" ] && {{ echo "Error: HTTP 403 An agent cannot approve its own governance request" >&2; exit 1; }}; cat "{dir}/record.json" ;;
  *) exit 1 ;;
esac
"""
AMP_STUB = """#!/bin/sh
[ -e "{dir}/amp-down" ] && exit 1
to="$1"; text="$3"
while [ $# -gt 0 ]; do [ "$1" = --type ] && kind="$2"; shift; done
case "$kind" in request|response|notification|task|status|alert|update|handoff|ack|system) ;; *) echo "Error: Invalid type" >&2; exit 1 ;; esac
echo "$to $kind" >> "{dir}/amp.sent"
printf '%s\\n' "$text" > "{dir}/amp.text"
"""


@pytest.fixture
def host(tmp_path: Path) -> Path:
    """A project folder with both CLIs up."""
    (tmp_path / "status.json").write_text('{"hasManager": true, "managerName": "boss"}', encoding="utf-8")
    (tmp_path / "record.json").write_text(json.dumps(RECORD), encoding="utf-8")
    for name, text in (("gov-cli", GOV_STUB), ("amp-send", AMP_STUB)):
        (tmp_path / name).write_text(text.format(dir=tmp_path), encoding="utf-8")
        (tmp_path / name).chmod(0o755)
    return tmp_path


def _run(host: Path, *args: str, **extra_env: str) -> dict[str, object]:
    env = {k: v for k, v in os.environ.items() if k != "AMCOS_MANAGER_SESSION"}
    env.update(
        PATH=f"{host}{os.pathsep}{os.environ['PATH']}",
        AIMAESTRO_GOVERNANCE_CLI=str(host / "gov-cli"),
        AIMAESTRO_AGENT_DIR=str(host),
        CLAUDE_PROJECT_DIR=str(host),
        **{"AID_AUTH": "test-token", **extra_env},
    )
    proc = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, timeout=60, env=env)
    line = next((x for x in proc.stdout.splitlines() if x.startswith("{")), None)
    assert line, proc.stdout + proc.stderr
    result: dict[str, object] = json.loads(line)
    assert proc.returncode == (0 if result["success"] else 1)
    return result


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def test_a_same_host_request_goes_to_the_manager_only(host: Path) -> None:
    result = _run(host, *LOCAL)
    assert (result["success"], result["message_sent"], result["api_synced"]) == (True, True, False)
    assert _lines(host / "amp.sent") == ["boss request"], "the server names the manager"
    assert _lines(host / "gov.argv") == ["status"], "the server refuses a request to its own host"


def test_create_fails_when_nobody_could_be_asked(host: Path) -> None:
    (host / "amp-down").touch()
    result = _run(host, *LOCAL)
    assert result["success"] is False
    assert "neither the manager nor the server" in str(result["error"])
    assert Path(str(result["filepath"])).exists()


def test_create_fails_when_the_host_has_no_manager(host: Path) -> None:
    """A guessed name would be accepted by amp-send and read by nobody."""
    (host / "status.json").write_text('{"hasManager": false, "managerName": null}', encoding="utf-8")
    result = _run(host, *LOCAL)
    assert (result["success"], result["manager"]) == (False, None)
    assert _lines(host / "amp.sent") == []


@pytest.mark.parametrize(("status", "decided"), [("local-approved", False), ("dual-approved", False), ("executed", True)])
def test_wait_needs_both_managers_for_another_host(host: Path, status: str, decided: bool) -> None:
    _run(host, *REMOTE)
    (host / "record.json").write_text(json.dumps({**RECORD, "status": status}), encoding="utf-8")
    result = _run(host, "wait", "--id", SERVER_ID, "--timeout", "0")
    assert (result["success"], result["status"]) == (decided, status if decided else "timeout")


def test_the_answer_of_the_manager_is_recorded_without_the_server(host: Path) -> None:
    request_id = str(_run(host, *LOCAL)["request_id"])
    _run(host, "respond", "--id", request_id, "--decision", "approved", "--comment", "go")
    assert _run(host, "status", "--id", request_id)["status"] == "local-approved"
    assert _lines(host / "amp.sent") == ["boss request", "cos response"]
    assert _lines(host / "gov.argv") == ["status"]


def test_a_cross_host_request_is_filed_with_what_the_server_requires(host: Path) -> None:
    result = _run(host, *REMOTE)
    assert (result["request_id"], result["api_synced"]) == (SERVER_ID, True)
    assert _lines(host / "gov.argv") == [
        f"request --type configure-agent --target-host other-host --role chief-of-staff --payload-json {PAYLOAD}",
        "status",
    ]
    assert f"aimaestro-governance.sh approve {SERVER_ID}" in (host / "amp.text").read_text(encoding="utf-8")


@pytest.mark.parametrize(("target", "auth"), [("this-host", "test-token"), ("other-host", "")])
def test_create_warns_when_the_server_did_not_take_the_request(host: Path, target: str, auth: str) -> None:
    args = [target if a == "other-host" else a for a in REMOTE]
    result = _run(host, *args, AID_AUTH=auth)
    assert (result["success"], result["api_synced"]) == (True, False)
    assert "did not take the request" in str(result["warning"])
    assert "Not on the server yet" in (host / "amp.text").read_text(encoding="utf-8")


def test_create_warns_when_only_the_server_has_the_request(host: Path) -> None:
    (host / "amp-down").touch()
    result = _run(host, *REMOTE)
    assert (result["success"], result["message_sent"]) == (True, False)
    assert "the manager was not told" in str(result["warning"])


def test_a_decision_the_server_refuses_is_not_recorded(host: Path) -> None:
    """The server refuses the approval of an agent's own request."""
    _run(host, *REMOTE)
    (host / "refuse").touch()
    sent = _lines(host / "amp.sent")
    result = _run(host, "respond", "--id", SERVER_ID, "--decision", "approved", "--comment", "go")
    assert result["success"] is False
    assert "did not take the decision" in str(result["error"])
    assert _run(host, "status", "--id", SERVER_ID)["status"] == "pending"
    assert _lines(host / "amp.sent") == sent, "a decision was announced that the server does not have"


@pytest.mark.parametrize(
    ("args", "cause"),
    [
        (("--type", "spawn", "--payload-json", PAYLOAD), "no cross-host type 'spawn'"),
        (("--type", "configure-agent"), "agentId"),
        (("--type", "configure-agent", "--payload-json", '{"operation": "x"}'), "agentId"),
    ],
)
def test_a_cross_host_request_the_server_would_refuse_is_not_sent(host: Path, args: tuple[str, ...], cause: str) -> None:
    result = _run(host, "create", "--agent", "a", "--reason", "r", "--target-host", "other-host", *args)
    assert result["success"] is False
    assert cause in str(result["error"])
    assert _lines(host / "gov.argv") == _lines(host / "amp.sent") == []


def test_a_filed_request_is_listed_once_with_local_names(host: Path) -> None:
    _run(host, *REMOTE)
    listing = _run(host, "list", "--status", "pending")
    assert listing["total_count"] == 1
    request = listing["requests"][0]  # type: ignore[index]
    assert (request["request_id"], request["requester"], request["agent_name"], request["created_at"]) == (
        SERVER_ID,
        "cos",
        "impl-01",
        "2025-02-05T10:00:00.123Z",
    )


def test_an_id_given_to_the_manager_still_works_after_a_sync(host: Path) -> None:
    """The server assigns its own id later; decisions must use that one."""
    (host / "server-down").touch()
    request_id = str(_run(host, *REMOTE, AMCOS_MANAGER_SESSION="boss")["request_id"])
    assert request_id != SERVER_ID
    (host / "server-down").unlink()
    (host / "gov.argv").unlink()
    assert _run(host, "sync")["synced"] == 1
    filed = next(x for x in _lines(host / "gov.argv") if x.startswith("request "))
    assert filed.endswith(PAYLOAD), "the payload was damaged in the local file"
    told = (host / "amp.text").read_text(encoding="utf-8")
    assert request_id in told and f"approve {SERVER_ID}" in told, "the manager cannot approve without the server's id"
    assert _run(host, "list", "--status", "pending")["total_count"] == 1
    _run(host, "respond", "--id", request_id, "--decision", "approved", "--comment", "go")
    assert _lines(host / "gov.argv")[-1] == f"approve {SERVER_ID}"
    assert _run(host, "status", "--id", request_id)["success"] is True


def test_the_pending_list_holds_only_requests_that_wait_for_an_answer(host: Path) -> None:
    """It returned everything in the pending folder, where an approved request stays until it is done (#37)."""
    fresh, remote = (str(_run(host, *args)["request_id"]) for args in (LOCAL, REMOTE))

    def pending() -> list[object]:
        return sorted(x["request_id"] for x in _run(host, "list", "--status", "pending")["requests"])  # type: ignore[attr-defined]

    assert pending() == sorted([fresh, remote])
    _run(host, "respond", "--id", fresh, "--decision", "approved", "--comment", "go")
    assert pending() == [remote]
    (host / "server-down").touch()
    assert pending() == [remote], "an unreachable server decides nothing"
    (host / "server-down").unlink()
    (host / "record.json").write_text(json.dumps(RECORD | {"status": "executed"}), encoding="utf-8")
    assert pending() == [], "the server decided it"
    (host / ".claude/approvals/pending/GR-broken.yaml").write_text(": [", encoding="utf-8")
    assert pending() == ["GR-broken"], "an unreadable record must stay visible"


def test_sync_leaves_same_host_requests_to_the_manager(host: Path) -> None:
    _run(host, *LOCAL)
    result = _run(host, "sync")
    assert (result["success"], result["manager_only"], result["synced"], result["failed"]) == (True, 1, 0, 0)
    assert not [x for x in _lines(host / "gov.argv") if x.startswith("request ")]


@pytest.mark.skipif(shutil.which("jq") is None, reason="jq is not installed")
@pytest.mark.parametrize(("doc", "count"), [("op-handle-approval-timeout.md", 1)])
def test_the_documented_jq_filters_find_an_old_request(tmp_path: Path, doc: str, count: int) -> None:
    """Every filter on the server's list runs on a real record and finds it."""
    data = tmp_path / "pending.json"
    data.write_text(json.dumps([RECORD]), encoding="utf-8")
    text = (REFS / doc).read_text(encoding="utf-8")
    options = r"(?:-r |--argjson now \"[^\"]*(?:\"[^\"]*\")?[^\"]*\" |--arg id \S+ |\\\n\s*)*"
    filters = [f for f in re.findall(rf"jq {options}'([^']+)'", text) if "content.decision" not in f]
    assert len(filters) == count, filters
    for expr in filters:
        argv = ["jq", "-r", "--argjson", "now", "1900000000", "--arg", "id", SERVER_ID, expr, str(data)]
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=30)
        assert proc.returncode == 0, f"{expr}: {proc.stderr}"
        assert proc.stdout.strip() and "null" not in proc.stdout, f"{expr} found nothing: {proc.stdout!r}"


def _page_commands(step: str) -> list[str]:
    """The bash blocks of one step of op-track-pending-approvals.md."""
    text = (REFS / "op-track-pending-approvals.md").read_text(encoding="utf-8")
    section = text[text.index(f"\n### {step}:") :]
    return re.findall(r"```bash\n(.*?)```", section[: section.index("\n#", 2)], re.S)


def _shell(host: Path, command: str, *args: str) -> list[str]:
    (host / "uv").write_text(f'#!/bin/sh\nshift 2; s="$1"; shift; exec "{sys.executable}" "{ROOT}/$s" "$@"\n', encoding="utf-8")
    (host / "uv").chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k != "AMCOS_MANAGER_SESSION"}
    env.update(PATH=f"{host}{os.pathsep}{os.environ['PATH']}", AIMAESTRO_GOVERNANCE_CLI=str(host / "gov-cli"), AIMAESTRO_AGENT_DIR=str(host), CLAUDE_PROJECT_DIR=str(host), AID_AUTH="t")
    proc = subprocess.run(["bash", "-euo", "pipefail", "-c", command, "page", *args], capture_output=True, text=True, timeout=60, env=env)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout.split("\n")[:-1]


@pytest.mark.skipif(shutil.which("jq") is None, reason="jq is not installed")
def test_the_tracking_page_escalates_each_waiting_request_once_per_waiting_time(host: Path) -> None:
    """The page's own commands: same host and another host, no repeat, then due again (#37)."""
    fresh, remote = (str(_run(host, *args)["request_id"]) for args in (LOCAL, REMOTE))
    due, note = _page_commands("Step 5")
    assert _shell(host, due) == [remote], "the request made just now is not due"
    mine = host / ".claude/approvals/pending" / f"{fresh}.yaml"
    mine.write_text(re.sub(r"(?m)^created_at: .*$", "created_at: '2026-01-01T10:00:00.123456+00:00'", mine.read_text(encoding="utf-8")), encoding="utf-8")
    assert sorted(_shell(host, due)) == sorted([fresh, remote])
    _shell(host, note, fresh)
    assert _shell(host, due) == [remote], "an escalated request must not be escalated again at once"
    notes = host / "docs_dev/state/amcos-escalated.json"
    notes.write_text(json.dumps({fresh: json.loads(notes.read_text(encoding="utf-8"))[fresh] - 3601}), encoding="utf-8")
    assert sorted(_shell(host, due)) == sorted([fresh, remote]), "due again after one more waiting time"
    (record,) = _page_commands("Step 6")
    _shell(host, record, fresh, "approved")
    assert _shell(host, due) == [remote], "an answered request is never escalated"
    (host / "record.json").write_text(json.dumps(RECORD | {"status": "executed"}), encoding="utf-8")
    assert _shell(host, due) == [], "a request decided on the server is never escalated"


@pytest.mark.skipif(shutil.which("jq") is None, reason="jq is not installed")
def test_the_tracking_page_lists_and_reports_both_kinds_of_request(host: Path) -> None:
    fresh, remote = (str(_run(host, *args)["request_id"]) for args in (LOCAL, REMOTE))
    (listing,) = _page_commands("Step 3")
    shown = "\n".join(_shell(host, listing))
    assert fresh in shown and remote in shown
    _run(host, "respond", "--id", fresh, "--decision", "approved", "--comment", "go")
    (report,) = _page_commands("Step 7")
    lines = _shell(host, report)
    assert "configure-agent: 1 pending" in lines and "spawn impl-01: local-approved" in lines, lines
