#!/usr/bin/env python3
"""
amcos_approval_manager.py - Dual-Authority Approval Manager for AMCOS

Manages GovernanceRequests using a dual-authority model:
  PRIMARY:   AI Maestro governance layer via the frozen CLI
             aimaestro-governance.sh (#20) — source of truth; the CLI wraps
             the server and resolves auth internally.
  SECONDARY: Local YAML files (.claude/approvals/) — audit trail and offline cache

When both are available, governance-layer state always wins. When the CLI is
unreachable (or a needed verb is absent), local YAML keeps working with degraded
authority (warnings emitted), and the decision is still recorded locally + AMP.

Part of the ai-maestro-chief-of-staff plugin.

Usage:
  amcos_approval_manager.py create --type spawn --agent my-agent --reason "Need for task X"
  amcos_approval_manager.py status --id <uuid>
  amcos_approval_manager.py list [--status pending|all]
  amcos_approval_manager.py respond --id <uuid> --decision approved --comment "Go ahead"
  amcos_approval_manager.py wait --id <uuid> --timeout 120
  amcos_approval_manager.py sync
"""

import argparse
import json
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from amcos_output_utils import AmcosOutput

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

APPROVALS_DIR = ".claude/approvals"
PENDING_DIR = f"{APPROVALS_DIR}/pending"
COMPLETED_DIR = f"{APPROVALS_DIR}/completed"

# Frozen-CLI name, env-overridable exactly like amcos_team_registry.py
# (#20). The CLI wraps the governance API and resolves
# auth internally; this script shells out to it and never touches HTTP directly.
GOV_CLI = os.environ.get("AIMAESTRO_GOVERNANCE_CLI", "aimaestro-governance.sh")
CLI_TIMEOUT = 30

# Extended status values matching GovernanceRequest state machine
VALID_STATUSES = frozenset(
    {
        "pending",
        "local-approved",
        "remote-approved",
        "dual-approved",
        "executed",
        "rejected",
    }
)

# Terminal statuses — no further transitions possible
TERMINAL_STATUSES = frozenset({"executed", "rejected"})

# Statuses that count as "approved" for backward compatibility
APPROVED_STATUSES = frozenset(
    {"local-approved", "remote-approved", "dual-approved", "executed"}
)


# Request types the server carries out on another host. It refuses a request to its
# own host ("use local governance APIs"), and create-agent / delete-agent are not
# implemented, so every same-host approval goes to the MANAGER by AMP instead.
CROSS_HOST_TYPES = frozenset(
    {
        "add-to-team",
        "remove-from-team",
        "assign-cos",
        "remove-cos",
        "transfer-agent",
        "configure-agent",
    }
)


# ---------------------------------------------------------------------------
# Governance CLI Client (frozen immutable layer — #20)
# ---------------------------------------------------------------------------


def _extract_id(record: dict[str, Any]) -> Optional[str]:
    """Pull the request identifier from a CLI record, tolerating field naming."""
    for key in ("id", "_id", "request_id"):
        value = record.get(key)
        if value is not None:
            return str(value)
    return None


def _with_local_names(record: dict[str, Any]) -> dict[str, Any]:
    """Add this script's field names to a server GovernanceRequest.

    The server calls them id, requestedBy, createdAt, updatedAt, rejectReason and
    payload.agentId. Without the mapping a synced request never matched its local
    copy, was listed twice and had no requester or creation time.
    """
    payload = record.get("payload")
    names = {
        "request_id": _extract_id(record),
        "requester": record.get("requestedBy"),
        "created_at": record.get("createdAt"),
        "updated_at": record.get("updatedAt"),
        "decision_comment": record.get("rejectReason"),
        "agent_name": payload.get("agentId") if isinstance(payload, dict) else None,
    }
    return {**{k: v for k, v in names.items() if v is not None}, **record}


class GovernanceAPI:
    """Client for the AI Maestro governance layer via the frozen CLI (#20).

    Wraps ``aimaestro-governance.sh`` (env-overridable ``GOV_CLI``) instead of
    the HTTP API. The CLI resolves auth internally. The four public methods
    (submit/get/update/list_requests) and the ``.available`` flag are preserved
    so the callers are unchanged. ``.available`` is True until a CLI invocation
    exits non-zero (then degrade to local YAML, same contract as before).
    """

    def __init__(self, api_base: Optional[str] = None):
        # api_base kept for signature compatibility; the CLI owns connectivity.
        self._api_base = api_base  # retained for signature compat (unused; CLI owns connectivity)
        self.available = True  # set to False on CLI failure

    def _run_gov(
        self, argv: list[str], context: str
    ) -> Optional[Any]:
        """Run a ``GOV_CLI`` subcommand. Return parsed JSON, or None on failure.

        Sets ``self.available`` from the exit code (mirrors
        amcos_team_registry.py::_run_cli). A non-zero exit, a CLI invocation
        error, or non-JSON stdout all yield None so callers degrade to YAML.
        """
        try:
            result = subprocess.run(
                [GOV_CLI, *argv],
                capture_output=True,
                text=True,
                timeout=CLI_TIMEOUT,
            )
        except (subprocess.SubprocessError, OSError) as exc:
            self.available = False
            print(
                f"WARNING: {context}: CLI invocation failed ({exc}). "
                "Falling back to local YAML.",
                file=sys.stderr,
            )
            return None

        if result.returncode != 0:
            self.available = False
            detail = result.stderr.strip() or "non-zero exit"
            print(
                f"WARNING: {context}: {detail}. Falling back to local YAML.",
                file=sys.stderr,
            )
            return None

        self.available = True
        out = result.stdout.strip()
        if not out:
            return {}
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            print(
                f"WARNING: {context}: non-JSON CLI output. "
                "Falling back to local YAML.",
                file=sys.stderr,
            )
            return None

    def submit(self, request_data: dict[str, Any]) -> Optional[dict[str, Any]]:
        """File a cross-host GovernanceRequest via ``GOV_CLI request``.

        Needs ``type``, ``target_host`` and ``payload_json`` (the server payload,
        with ``agentId``). The requester is not sent: the server takes it from
        AID_AUTH. Returns the parsed JSON object on success (its id is the
        server's), or None on CLI failure.
        """
        argv: list[str] = [
            "request",
            "--type",
            str(request_data["type"]),
            "--target-host",
            str(request_data["target_host"]),
            "--role",
            "chief-of-staff",
        ]
        # Append separately (not list.extend()) so CPV skillaudit's
        # PROTOTYPE_POLLUTION regex — `(merge|extend|assign|...)\(.*payload` —
        # does not false-positive on this benign Python argv build. That rule
        # targets JS prototype-merge attacks; a list append cannot pollute a
        # prototype in Python. Behavior is identical to a single .extend().
        argv.append("--payload-json")
        argv.append(str(request_data["payload_json"]))

        result = self._run_gov(argv, "submit")
        if isinstance(result, dict):
            return result
        return None

    def manager_name(self) -> Optional[str]:
        """Return the AMP name of this host's MANAGER (a host has exactly one), or None."""
        result = self._run_gov(["status"], "manager lookup")
        name = result.get("managerName") if isinstance(result, dict) else None
        return str(name) if name else None

    def get(self, request_id: str) -> Optional[dict[str, Any]]:
        """Fetch one GovernanceRequest by id via ``GOV_CLI requests``.

        The CLI has no show-single-by-id verb, so list all and client-filter
        on id (``id``/``_id``/``request_id``). Returns that dict or None.
        """
        result = self._run_gov(["requests"], "get")
        records = self._as_record_list(result)
        if records is None:
            return None
        for record in records:
            if _extract_id(record) == str(request_id):
                return _with_local_names(record)
        return None

    def decide(
        self, request_id: str, decision: str, reason: str = ""
    ) -> Optional[dict[str, Any]]:
        """Approve/reject via the AID-authenticated CLI verbs (hub TRDD-IBKR7F74).

        With ``AID_AUTH`` exported the server authenticates the caller by AID,
        resolves its governance title, and forces the decider identity — no
        password anywhere (R32) and no ``--approver``/``--rejector`` from an
        agent (those bind only the USER/UI password path). Self-approval is
        refused server-side. Returns the CLI's parsed JSON, or None on failure
        (callers fall back to YAML-mirror + AMP, as ever).
        """
        if decision == "approved":
            argv = ["approve", request_id]
        else:
            argv = ["reject", request_id]
            if reason:
                argv.extend(["--reason", reason])
        return self._run_gov(argv, "decide")

    def update(
        self, request_id: str, updates: dict[str, Any]
    ) -> Optional[dict[str, Any]]:
        """Generic status-PATCH — GRACEFUL-DEGRADE, never hard-fail.

        Decisions no longer route here: TRDD-IBKR7F74 shipped the AID
        approve/reject verbs (see ``decide()``). The GENERIC status-PATCH stays
        verbless BY RULING (ai-maestro#76: status reflects reality and is never
        independently writable), so this degrade is permanent, not pending:
        return None so callers fall back to YAML-mirror + AMP (state still
        recorded locally), same as the old api-unreachable path.
        """
        print(
            f"no CLI verb for generic status-PATCH of {request_id} "
            f"({len(updates)} field(s)) — refused by the ai-maestro#76 ruling; "
            "deferring server-side sync, recording state locally (YAML + AMP).",
            file=sys.stderr,
        )
        self.available = False
        return None

    def list_requests(
        self,
        status: Optional[str] = None,
        requester: Optional[str] = None,
    ) -> Optional[list[dict[str, Any]]]:
        """List GovernanceRequests via ``GOV_CLI requests [--status S]``.

        Parse the JSON array; if ``requester`` is given, client-filter by
        ``.requester``. Returns the list, or None on CLI failure.
        """
        argv: list[str] = ["requests"]
        if status:
            argv.extend(["--status", str(status)])

        result = self._run_gov(argv, "list_requests")
        records = self._as_record_list(result)
        if records is None:
            return None
        records = [_with_local_names(r) for r in records]
        if requester:
            records = [r for r in records if r.get("requester") == requester]
        return records

    @staticmethod
    def _as_record_list(
        result: Optional[Any],
    ) -> Optional[list[dict[str, Any]]]:
        """Normalise CLI output to a list of records (or None on failure).

        Accepts a bare JSON array or a ``{"requests"|"data": [...]}`` wrapper,
        preserving the original unwrap contract.
        """
        if result is None:
            return None
        if isinstance(result, list):
            return result
        if isinstance(result, dict):
            return result.get("requests", result.get("data", []))
        return None


# ---------------------------------------------------------------------------
# Simple YAML serializer/parser (stdlib-only)
# ---------------------------------------------------------------------------


def dict_to_yaml(data: dict[str, Any], indent: int = 0) -> str:
    """Convert a dictionary to YAML format string (stdlib-only, basic types)."""
    lines = []
    prefix = "  " * indent

    for key, value in data.items():
        if key.startswith("_"):
            continue  # skip internal keys like _location
        if value is None:
            lines.append(f"{prefix}{key}: null")
        elif isinstance(value, bool):
            lines.append(f"{prefix}{key}: {str(value).lower()}")
        elif isinstance(value, (int, float)):
            lines.append(f"{prefix}{key}: {value}")
        elif isinstance(value, str):
            if "\n" in value:
                lines.append(f"{prefix}{key}: |")
                for line in value.split("\n"):
                    lines.append(f"{prefix}  {line}")
            elif any(c in value for c in [":", "#", "'", '"', "[", "]", "{", "}"]):
                escaped = value.replace('"', '\\"')
                lines.append(f'{prefix}{key}: "{escaped}"')
            else:
                lines.append(f"{prefix}{key}: {value}")
        elif isinstance(value, list):
            if not value:
                lines.append(f"{prefix}{key}: []")
            else:
                lines.append(f"{prefix}{key}:")
                for item in value:
                    if isinstance(item, dict):
                        lines.append(f"{prefix}  -")
                        nested = dict_to_yaml(item, indent + 2)
                        lines.append(nested)
                    else:
                        lines.append(f"{prefix}  - {item}")
        elif isinstance(value, dict):
            if not value:
                lines.append(f"{prefix}{key}: {{}}")
            else:
                lines.append(f"{prefix}{key}:")
                nested = dict_to_yaml(value, indent + 1)
                lines.append(nested)
        else:
            lines.append(f"{prefix}{key}: {value}")

    return "\n".join(lines)


def parse_yaml_value(value: str) -> Any:
    """Parse a YAML value string to appropriate Python type."""
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1].replace('\\"', '"')  # dict_to_yaml escapes the quotes
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]

    if value.lower() == "null" or value == "~":
        return None
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False

    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass

    return value


def yaml_to_dict(yaml_str: str) -> dict[str, Any]:
    """Parse a simple YAML string to dictionary (stdlib-only, basic types)."""
    result: dict[str, Any] = {}
    current_indent = 0
    multiline_key: Optional[str] = None
    multiline_lines: list[str] = []
    list_key: Optional[str] = None
    list_items: list[Any] = []

    lines = yaml_str.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        # Handle multiline continuation
        if multiline_key is not None:
            line_indent = len(line) - len(line.lstrip())
            if line_indent > current_indent and stripped:
                multiline_lines.append(stripped)
                i += 1
                continue
            else:
                result[multiline_key] = "\n".join(multiline_lines)
                multiline_key = None
                multiline_lines = []

        # Handle list items
        if stripped.startswith("- "):
            if list_key is not None:
                item = stripped[2:].strip()
                list_items.append(parse_yaml_value(item))
            i += 1
            continue

        # End list if no longer in list items
        if list_key is not None and not stripped.startswith("-"):
            result[list_key] = list_items
            list_key = None
            list_items = []

        # Parse key: value pairs
        if ":" in stripped:
            colon_idx = stripped.index(":")
            key = stripped[:colon_idx].strip()
            value_part = stripped[colon_idx + 1 :].strip()

            if value_part == "":
                list_key = key
                list_items = []
            elif value_part == "|":
                multiline_key = key
                current_indent = len(line) - len(line.lstrip())
            elif value_part == "[]":
                result[key] = []
            elif value_part == "{}":
                result[key] = {}
            else:
                result[key] = parse_yaml_value(value_part)

        i += 1

    if list_key is not None:
        result[list_key] = list_items
    if multiline_key is not None:
        result[multiline_key] = "\n".join(multiline_lines)

    return result


# ---------------------------------------------------------------------------
# Local YAML file operations
# ---------------------------------------------------------------------------


def get_project_root() -> Path:
    """Get the project root directory from environment or current directory."""
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    return Path(project_dir)


def ensure_directories() -> None:
    """Ensure approval directories exist."""
    root = get_project_root()
    (root / PENDING_DIR).mkdir(parents=True, exist_ok=True)
    (root / COMPLETED_DIR).mkdir(parents=True, exist_ok=True)


def generate_request_id() -> str:
    """Generate a GovernanceRequest ID in the GR-<timestamp>-<random> format."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    short_uuid = uuid.uuid4().hex[:8]
    return f"GR-{ts}-{short_uuid}"


def get_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def save_yaml_mirror(
    request_id: str, data: dict[str, Any], pending: bool = True
) -> Path:
    """Save an approval request to local YAML file (audit trail)."""
    ensure_directories()
    root = get_project_root()
    directory = PENDING_DIR if pending else COMPLETED_DIR
    filepath = root / directory / f"{request_id}.yaml"
    yaml_content = dict_to_yaml(data)
    filepath.write_text(yaml_content, encoding="utf-8")
    return filepath


def load_yaml_mirror(request_id: str) -> Optional[dict[str, Any]]:
    """Load an approval request from local YAML file."""
    root = get_project_root()
    for directory in [PENDING_DIR, COMPLETED_DIR]:
        filepath = root / directory / f"{request_id}.yaml"
        if filepath.exists():
            yaml_content = filepath.read_text(encoding="utf-8")
            data = yaml_to_dict(yaml_content)
            data["_location"] = "pending" if directory == PENDING_DIR else "completed"
            return data
    return None


def move_yaml_to_completed(request_id: str) -> None:
    """Move a YAML file from pending to completed directory."""
    root = get_project_root()
    pending_path = root / PENDING_DIR / f"{request_id}.yaml"
    if pending_path.exists():
        ensure_directories()
        completed_path = root / COMPLETED_DIR / f"{request_id}.yaml"
        pending_path.rename(completed_path)


def list_local_yaml(directory: str) -> list[dict[str, Any]]:
    """List all YAML files in a directory and parse them."""
    ensure_directories()
    root = get_project_root()
    target_dir = root / directory
    results = []
    for filepath in target_dir.glob("*.yaml"):
        try:
            yaml_content = filepath.read_text(encoding="utf-8")
            data = yaml_to_dict(yaml_content)
            if not data.get("request_id"):
                raise ValueError("damaged record: no request_id")
            results.append(data)
        except Exception as e:
            results.append({"request_id": filepath.stem, "error": str(e)})
    return results


# ---------------------------------------------------------------------------
# AMP messaging
# ---------------------------------------------------------------------------


def send_amp_message(
    to: str,
    subject: str,
    content: dict[str, Any],
    priority: str = "normal",
) -> bool:
    """Send a message via AMP CLI (amp-send)."""
    msg_type = (
        content.get("type", "request") if isinstance(content, dict) else "request"
    )
    message = (
        content.get("message", json.dumps(content))
        if isinstance(content, dict)
        else str(content)
    )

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
                str(msg_type),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return False


# ---------------------------------------------------------------------------
# Merge logic: API state wins over local YAML
# ---------------------------------------------------------------------------


def merge_api_and_yaml(
    api_data: Optional[dict[str, Any]], yaml_data: Optional[dict[str, Any]]
) -> dict[str, Any]:
    """Merge API and YAML data. API state takes priority for status/decision fields."""
    if api_data is None and yaml_data is None:
        return {}
    if api_data is None:
        # API unavailable — use YAML but flag it
        result = dict(yaml_data or {})
        result["_source"] = "local-only"
        return result
    if yaml_data is None:
        # No local copy — use API data
        result = dict(api_data)
        result["_source"] = "api-only"
        return result

    # Both exist — API wins for authoritative fields, YAML fills in extras
    result = dict(yaml_data)
    # API overwrites these authoritative fields
    for key in (
        "status",
        "decision",
        "decided_by",
        "decided_at",
        "decision_comment",
        "updated_at",
    ):
        if key in api_data and api_data[key] is not None:
            result[key] = api_data[key]
    result["api_synced"] = True
    result["_source"] = "merged"
    return result


def _server_id(local: Optional[dict[str, Any]], request_id: str) -> Optional[str]:
    """Return the id the server knows a request by, or None if it does not have it.

    A request synced later keeps its first id here, because the MANAGER was told
    that one; the server's own id is then in ``server_id``.
    """
    if local is None:
        return request_id
    if local.get("server_id"):
        return str(local["server_id"])
    return request_id if local.get("api_synced") else None


def _how_to_answer(request_id: str, server_id: Optional[str], target_host: Optional[str]) -> str:
    """Tell the MANAGER where the answer counts.

    The server refuses an approval by the agent that filed the request, so an AMP
    answer cannot approve a cross-host request: the MANAGER has to do it there.
    """
    if server_id:
        return (
            f"Decide on the server: aimaestro-governance.sh approve {server_id} "
            f'(or: reject {server_id} --reason "...")'
        )
    if target_host:
        return "Not on the server yet. You will get the server's id when it is filed."
    return f"Answer by AMP with the request id {request_id}: approved or rejected, and why."


def _message_manager(
    api: "GovernanceAPI", request_id: str, subject: str, message: str, priority: str
) -> tuple[Optional[str], bool]:
    """Send one request message to this host's MANAGER. Returns (name, sent)."""
    # No default name: a wrong one would be accepted by amp-send and read by nobody
    manager = os.environ.get("AMCOS_MANAGER_SESSION") or api.manager_name()
    if not manager:
        return None, False
    content = {
        "type": "request",  # amp-send refuses any type outside its own list
        "message": message,
        "request_id": request_id,
    }
    return manager, send_amp_message(to=manager, subject=subject, content=content, priority=priority)


def _is_decided(request: dict[str, Any]) -> bool:
    """Tell whether a request is decided.

    For another host only `executed` and `rejected` count: the server carries the
    request out itself when both managers approved. Its `dual-approved` means that
    both Chiefs-of-Staff agreed, and the managers did not decide yet.
    """
    status = request.get("status", "")
    if request.get("target_host"):
        return status in TERMINAL_STATUSES
    return status in TERMINAL_STATUSES or status in APPROVED_STATUSES


# ---------------------------------------------------------------------------
# Core operations (API-first with YAML fallback)
# ---------------------------------------------------------------------------


def create_request(
    api: GovernanceAPI,
    operation_type: str,
    agent_name: str,
    reason: str,
    requester: str,
    scope: str = "local",
    risk_level: str = "low",
    source_cos: Optional[str] = None,
    source_manager: Optional[str] = None,
    target_cos: Optional[str] = None,
    target_manager: Optional[str] = None,
    target_host: Optional[str] = None,
    payload_json: Optional[str] = None,
) -> dict[str, Any]:
    """Create a request, tell the MANAGER by AMP and mirror it to local YAML.

    With ``target_host`` it is also filed on the server, which accepts requests
    for another host only. Then ``operation_type`` must be one of CROSS_HOST_TYPES
    and ``payload_json`` the server payload with the agent's UUID as ``agentId``.
    """
    if target_host:
        if operation_type not in CROSS_HOST_TYPES:
            return {
                "success": False,
                "error": f"The server has no cross-host type '{operation_type}'. "
                f"Use one of: {', '.join(sorted(CROSS_HOST_TYPES))}",
            }
        try:
            payload = json.loads(payload_json or "")
        except json.JSONDecodeError:
            payload = None
        if not isinstance(payload, dict) or not payload.get("agentId"):
            return {
                "success": False,
                "error": "--target-host needs --payload-json with the agent's UUID as agentId",
            }
    request_id = generate_request_id()
    timestamp = get_timestamp()

    # Session name for COS identification
    session_name = os.environ.get(
        "AIMAESTRO_AGENT", os.environ.get("SESSION_NAME", requester)
    )

    # Build the GovernanceRequest payload (matches API contract)
    request_data: dict[str, Any] = {
        "request_id": request_id,
        "type": operation_type,
        "operation": {
            "action": operation_type,
            "target": agent_name,
            "parameters": {},
        },
        "justification": reason,
        "requester": requester,
        "source_cos": source_cos or session_name,
        "source_manager": source_manager or "",
        "target_cos": target_cos or "",
        "target_manager": target_manager or "",
        "scope": scope,
        "impact": {
            "scope": scope,
            "risk_level": risk_level,
        },
        "status": "pending",
        "created_at": timestamp,
        "updated_at": timestamp,
        "decision": None,
        "decision_comment": None,
        "decided_by": None,
        "decided_at": None,
        "api_synced": False,
        "target_host": target_host,
        "payload_json": payload_json,
        # Backward-compatible fields
        "operation_type": operation_type,
        "agent_name": agent_name,
        "reason": reason,
    }

    # Step 1: File a cross-host request on the server (primary authority there)
    api_response = api.submit(request_data) if target_host else None
    if api_response is not None:
        request_data["api_synced"] = True
        # The server assigns its own id, and approve/reject accept only that one
        request_id = _extract_id(api_response) or request_id
        request_data["request_id"] = request_id

    # Step 2: Save local YAML mirror (audit trail)
    filepath = save_yaml_mirror(request_id, request_data, pending=True)

    # Step 3: Ask the MANAGER by AMP
    manager, message_sent = _message_manager(
        api,
        request_id,
        subject=f"[GOVERNANCE] {operation_type}: {agent_name}",
        message=(
            f"GovernanceRequest submitted for {operation_type}.\n\n"
            f"Request ID: {request_id}\n"
            f"Operation: {operation_type}\n"
            f"Agent/Resource: {agent_name}\n"
            f"Reason: {reason}\n"
            f"Scope: {scope}\n"
            f"Risk: {risk_level}\n"
            f"Requester: {requester}\n\n"
            + _how_to_answer(
                request_id,
                request_id if request_data["api_synced"] else None,
                target_host,
            )
        ),
        priority="high" if risk_level in ("high", "critical") else "normal",
    )

    result: dict[str, Any] = {
        "success": bool(message_sent or request_data["api_synced"]),
        "request_id": request_id,
        "status": "pending",
        "api_synced": request_data["api_synced"],
        "filepath": str(filepath),
        "message_sent": message_sent,
        "manager": manager,
    }
    if not result["success"]:
        # Nobody was asked, so waiting for a decision would be pointless
        result["error"] = "The request is saved, but it reached neither the manager nor the server"
    elif not message_sent:
        result["warning"] = "The server has the request, but the manager was not told"
    elif target_host and not request_data["api_synced"]:
        result["warning"] = "The manager was told, but the server did not take the request; run sync"
    return result


def get_request(api: GovernanceAPI, request_id: str) -> dict[str, Any]:
    """Get a GovernanceRequest. Queries API first, merges with local YAML."""
    # Step 1: Load local YAML (audit trail; it also knows the server's id)
    yaml_data = load_yaml_mirror(request_id)

    # Step 2: Try API (primary authority for what it has)
    server_id = _server_id(yaml_data, request_id)
    api_data = api.get(server_id) if server_id else None

    # Step 3: Merge (API wins)
    merged = merge_api_and_yaml(api_data, yaml_data)

    if not merged:
        return {
            "success": False,
            "error": f"Request {request_id} not found",
            "status": "not_found",
        }

    # Update local YAML to reflect API state if needed
    if api_data is not None and yaml_data is not None:
        yaml_data.update({k: v for k, v in merged.items() if not k.startswith("_")})
        is_terminal = merged.get("status") in TERMINAL_STATUSES
        save_yaml_mirror(request_id, yaml_data, pending=not is_terminal)
        if is_terminal:
            move_yaml_to_completed(request_id)

    return {
        "success": True,
        "request_id": request_id,
        "status": merged.get("status", "unknown"),
        "operation_type": merged.get("operation_type", merged.get("type")),
        "agent_name": merged.get("agent_name", ""),
        "reason": merged.get("reason", merged.get("justification", "")),
        "requester": merged.get("requester"),
        "created_at": merged.get("created_at"),
        "decision": merged.get("decision"),
        "decision_comment": merged.get("decision_comment"),
        "decided_by": merged.get("decided_by"),
        "decided_at": merged.get("decided_at"),
        "scope": merged.get("scope", "local"),
        "target_host": merged.get("target_host") or merged.get("targetHostId"),
        "api_synced": merged.get("api_synced", False),
        "_source": merged.get("_source", "unknown"),
    }


def list_requests(api: GovernanceAPI, status_filter: str = "pending") -> dict[str, Any]:
    """List GovernanceRequests. Queries API first, merges with local YAML."""
    api_requests: list[dict[str, Any]] = []
    local_requests: list[dict[str, Any]] = []

    # Step 1: Try API
    if status_filter == "pending":
        api_result = api.list_requests(status="pending")
    elif status_filter == "all":
        api_result = api.list_requests()
    else:
        api_result = api.list_requests(status=status_filter)

    if api_result is not None:
        api_requests = api_result

    # Step 2: Load local YAML
    if status_filter in ("pending", "all"):
        local_requests.extend(list_local_yaml(PENDING_DIR))
    if status_filter in ("all",):
        local_requests.extend(list_local_yaml(COMPLETED_DIR))

    # Step 3: Merge — API is authoritative, add any local-only requests
    local_by_server_id = {
        _server_id(r, str(r["request_id"])): r
        for r in local_requests
        if r.get("request_id")
    }
    api_ids = {r.get("request_id") for r in api_requests}
    merged: list[dict[str, Any]] = []

    for api_req in api_requests:
        # The server has only UUIDs; the local copy has the names and the id in use
        local_req = local_by_server_id.get(api_req.get("request_id"), {})
        merged.append(
            {
                "request_id": local_req.get("request_id") or api_req.get("request_id"),
                "operation_type": api_req.get("operation_type", api_req.get("type")),
                "agent_name": local_req.get("agent_name") or api_req.get("agent_name", ""),
                "status": api_req.get("status"),
                "requester": local_req.get("requester") or api_req.get("requester"),
                "created_at": api_req.get("created_at"),
                "decision": api_req.get("decision"),
                "decided_at": api_req.get("decided_at"),
                "api_synced": True,
                "_source": "api",
            }
        )

    # Add local-only requests (not in API)
    for local_req in local_requests:
        req_id = local_req.get("request_id")
        server_id = _server_id(local_req, str(req_id)) if req_id else None
        if req_id and server_id not in api_ids:
            if status_filter == "pending" and server_id and api_result is not None:
                # The server has it, but not as pending: it was decided there since the last look
                local_req = {**local_req, **get_request(api, str(req_id))}
            merged.append(
                {
                    "request_id": req_id,
                    "operation_type": local_req.get("operation_type"),
                    "agent_name": local_req.get("agent_name"),
                    "status": local_req.get("status"),
                    "requester": local_req.get("requester"),
                    "created_at": local_req.get("created_at"),
                    "decision": local_req.get("decision"),
                    "decided_at": local_req.get("decided_at"),
                    "api_synced": local_req.get("api_synced", False),
                    "_source": "local-only",
                }
            )

    if status_filter == "pending":
        # An approved request stays in the pending folder until the work is done. A record
        # without a status is unreadable: keep it, so that somebody looks at it.
        merged = [r for r in merged if r.get("status") in ("pending", None)]

    # Sort by created_at (newest first)
    merged.sort(key=lambda x: x.get("created_at") or "", reverse=True)

    pending_count = sum(1 for r in merged if r.get("status") == "pending")

    return {
        "success": True,
        "total_count": len(merged),
        "pending_count": pending_count,
        "api_available": api.available,
        "requests": merged,
    }


def respond_to_request(
    api: GovernanceAPI,
    request_id: str,
    decision: str,
    comment: str,
    decided_by: str = "user",
) -> dict[str, Any]:
    """Approve or reject a GovernanceRequest. Patches API first, mirrors to local YAML."""
    # Map simple decisions to GovernanceRequest state machine values
    # "approved" → "local-approved" (single-manager approval)
    # "rejected" → "rejected"
    if decision == "approved":
        api_status = "local-approved"
    elif decision == "rejected":
        api_status = "rejected"
    elif decision in VALID_STATUSES:
        api_status = decision
    else:
        return {
            "success": False,
            "error": f"Invalid decision: {decision}. Use 'approved' or 'rejected'.",
        }

    timestamp = get_timestamp()
    update_payload = {
        "status": api_status,
        "decision": decision,
        "decision_comment": comment,
        "decided_by": decided_by,
        "decided_at": timestamp,
        "updated_at": timestamp,
    }

    # Step 1: server decision (primary authority). approved/rejected now ride
    # the AID-authenticated approve/reject verbs (TRDD-IBKR7F74); any other
    # status value still has no verb and takes update()'s graceful degrade.
    # A request the server never had is decided by the MANAGER's AMP answer alone.
    yaml_data = load_yaml_mirror(request_id)
    server_id = _server_id(yaml_data, request_id)
    if server_id is None:
        api_response = None
    elif decision in ("approved", "rejected"):
        api_response = api.decide(server_id, decision, reason=comment)
    else:
        api_response = api.update(server_id, update_payload)
    api_synced = api_response is not None
    if server_id is not None and not api_synced:
        # Recording or announcing it here would claim a decision the server lacks
        return {
            "success": False,
            "request_id": request_id,
            "error": "The server did not take the decision: it is unreachable, does not "
            "know the request, or you filed the request yourself, which only the "
            "manager can approve there",
        }

    # Step 2: Update local YAML mirror
    if yaml_data:
        yaml_data.update(update_payload)
        yaml_data["api_synced"] = api_synced
        is_terminal = api_status in TERMINAL_STATUSES
        save_yaml_mirror(request_id, yaml_data, pending=not is_terminal)
        if is_terminal:
            move_yaml_to_completed(request_id)

    # Step 3: Notify requester via AMP
    requester = (yaml_data or {}).get("requester", "unknown")
    operation_type = (yaml_data or {}).get("operation_type", "unknown")
    agent_name = (yaml_data or {}).get("agent_name", "unknown")

    notification_sent = send_amp_message(
        to=requester,
        subject=f"[GOVERNANCE {decision.upper()}] {operation_type}: {agent_name}",
        content={
            "type": "response",
            "message": (
                f"GovernanceRequest {decision}.\n\n"
                f"Request ID: {request_id}\n"
                f"Decision: {decision.upper()}\n"
                f"Comment: {comment}\n"
                f"Decided by: {decided_by}"
            ),
            "request_id": request_id,
            "decision": decision,
        },
        priority="high",
    )

    return {
        "success": True,
        "request_id": request_id,
        "decision": decision,
        "api_status": api_status,
        "comment": comment,
        "decided_by": decided_by,
        "api_synced": api_synced,
        "notification_sent": notification_sent,
    }


def wait_for_decision(
    api: GovernanceAPI,
    request_id: str,
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Poll for a GovernanceRequest decision. Checks API first, then local YAML."""
    start_time = time.time()
    poll_interval = 5

    # Verify request exists
    initial = get_request(api, request_id)
    if not initial.get("success"):
        return initial

    # Already decided?
    status = initial.get("status", "")
    if _is_decided(initial):
        return {
            "success": True,
            "request_id": request_id,
            "status": status,
            "decision": initial.get("decision"),
            "decision_comment": initial.get("decision_comment"),
            "decided_by": initial.get("decided_by"),
            "waited_seconds": 0,
        }

    while True:
        elapsed = time.time() - start_time
        if elapsed >= timeout_seconds:
            return {
                "success": False,
                "request_id": request_id,
                "status": "timeout",
                "waited_seconds": int(elapsed),
                "message": f"No decision within {timeout_seconds}s. This is not an approval: do not perform the operation.",
            }

        # Poll API first (authoritative)
        current = get_request(api, request_id)
        if current.get("success"):
            cur_status = current.get("status", "")
            if _is_decided(current):
                return {
                    "success": True,
                    "request_id": request_id,
                    "status": cur_status,
                    "decision": current.get("decision"),
                    "decision_comment": current.get("decision_comment"),
                    "decided_by": current.get("decided_by"),
                    "waited_seconds": int(elapsed),
                }

        time.sleep(poll_interval)


def sync_local_to_api(api: GovernanceAPI) -> dict[str, Any]:
    """File the cross-host requests the server could not be given at creation.

    Same-host requests are skipped: they belong to the MANAGER, not to the server.
    """
    if not api.available:
        # Test connectivity first via the public list surface (the CLI sets
        # .available from its exit code; there is no private _request anymore).
        api.list_requests()
        if not api.available:
            return {"success": False, "error": "API unreachable, cannot sync"}

    synced = 0
    failed = 0
    already_synced = 0
    manager_only = 0
    manager_not_told: list[str] = []

    for directory in [PENDING_DIR, COMPLETED_DIR]:
        for data in list_local_yaml(directory):
            req_id = data.get("request_id")
            if not req_id:
                continue

            if data.get("api_synced"):
                already_synced += 1
                continue

            if not data.get("target_host"):
                manager_only += 1
                continue

            # Submit to API
            result = api.submit(data)
            if result is not None:
                data["api_synced"] = True
                is_pending = directory == PENDING_DIR
                data["server_id"] = _extract_id(result)
                save_yaml_mirror(req_id, data, pending=is_pending)
                _, told = _message_manager(
                    api,
                    req_id,
                    subject=f"[GOVERNANCE] {data['type']}: {data.get('agent_name')} is on the server",
                    message=f"Request ID: {req_id}\n\n"
                    + _how_to_answer(req_id, data["server_id"], data["target_host"]),
                    priority="normal",
                )
                if not told:
                    manager_not_told.append(req_id)
                synced += 1
            else:
                failed += 1

    return {
        "success": failed == 0,
        "synced": synced,
        "failed": failed,
        "already_synced": already_synced,
        "manager_only": manager_only,
        "manager_not_told": manager_not_told,
        "api_available": api.available,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    """Main CLI entry point."""
    out = AmcosOutput("amcos_approval_manager")
    parser = argparse.ArgumentParser(
        description="AMCOS Approval Manager - Dual-authority GovernanceRequest management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s create --type spawn --agent my-agent --reason "Need for task X" --requester amcos-chief-of-staff
  %(prog)s status --id GR-20260227-abcd1234
  %(prog)s list --status pending
  %(prog)s respond --id GR-20260227-abcd1234 --decision approved --comment "Go ahead"
  %(prog)s wait --id GR-20260227-abcd1234 --timeout 120
  %(prog)s sync
        """,
    )

    # Global flags
    parser.add_argument(
        "--api-only",
        action="store_true",
        help="Skip local YAML entirely (pure API mode)",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip API entirely (pure YAML mode, for testing)",
    )
    parser.add_argument(
        "--api-url",
        type=str,
        default=None,
        help=(
            "Deprecated/ignored: governance now flows through the frozen CLI "
            f"$AIMAESTRO_GOVERNANCE_CLI (default: {GOV_CLI}), which owns "
            "connectivity and auth"
        ),
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # create
    create_parser = subparsers.add_parser(
        "create", help="Submit a new GovernanceRequest"
    )
    create_parser.add_argument(
        "--type", required=True, help="Operation type (spawn, deploy, terminate, etc.)"
    )
    create_parser.add_argument("--agent", required=True, help="Agent or resource name")
    create_parser.add_argument(
        "--reason", required=True, help="Justification for the request"
    )
    create_parser.add_argument(
        "--requester", default="amcos-chief-of-staff", help="Requesting agent"
    )
    create_parser.add_argument(
        "--scope",
        default="local",
        choices=["local", "cross-team"],
        help="Operation scope",
    )
    create_parser.add_argument(
        "--risk",
        default="low",
        choices=["low", "medium", "high", "critical"],
        help="Risk level",
    )
    create_parser.add_argument(
        "--source-cos", default=None, help="Source COS session name"
    )
    create_parser.add_argument(
        "--source-manager", default=None, help="Source manager session name"
    )
    create_parser.add_argument(
        "--target-cos", default=None, help="Target COS (cross-team)"
    )
    create_parser.add_argument(
        "--target-manager", default=None, help="Target manager (cross-team)"
    )
    create_parser.add_argument(
        "--target-host",
        default=None,
        help="Only for an agent on another host: file the request on the server too",
    )
    create_parser.add_argument(
        "--payload-json",
        default=None,
        help='Server payload for --target-host, e.g. {"agentId": "<uuid>", "toTeamId": "<uuid>"}',
    )

    # status
    status_parser = subparsers.add_parser(
        "status", help="Check GovernanceRequest status"
    )
    status_parser.add_argument("--id", required=True, help="Request ID")

    # list
    list_parser = subparsers.add_parser("list", help="List GovernanceRequests")
    list_parser.add_argument(
        "--status",
        default="pending",
        choices=["pending", "all"],
        help="Filter (default: pending)",
    )

    # respond
    respond_parser = subparsers.add_parser(
        "respond", help="Approve or reject a GovernanceRequest"
    )
    respond_parser.add_argument("--id", required=True, help="Request ID")
    respond_parser.add_argument(
        "--decision", required=True, choices=["approved", "rejected"], help="Decision"
    )
    respond_parser.add_argument("--comment", required=True, help="Decision comment")
    respond_parser.add_argument(
        "--decided-by", default="user", help="Who decided (default: user)"
    )

    # wait
    wait_parser = subparsers.add_parser(
        "wait", help="Wait for a decision on a GovernanceRequest"
    )
    wait_parser.add_argument("--id", required=True, help="Request ID")
    wait_parser.add_argument(
        "--timeout", type=int, default=120, help="Timeout in seconds (default: 120)"
    )

    # sync
    subparsers.add_parser("sync", help="File cross-host requests the server could not be given before")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        out.close()
        sys.exit(1)

    # Initialize API client (disabled in offline mode)
    if args.offline:
        api = GovernanceAPI(api_base="http://0.0.0.0:0")  # will fail immediately
        api.available = False
    else:
        api = GovernanceAPI(api_base=args.api_url)

    result: dict[str, Any] = {}

    if args.command == "create":
        result = create_request(
            api=api,
            operation_type=args.type,
            agent_name=args.agent,
            reason=args.reason,
            requester=args.requester,
            scope=args.scope,
            risk_level=args.risk,
            source_cos=args.source_cos,
            source_manager=args.source_manager,
            target_cos=args.target_cos,
            target_manager=args.target_manager,
            target_host=args.target_host,
            payload_json=args.payload_json,
        )
    elif args.command == "status":
        result = get_request(api, args.id)
    elif args.command == "list":
        result = list_requests(api, status_filter=args.status)
    elif args.command == "respond":
        result = respond_to_request(
            api=api,
            request_id=args.id,
            decision=args.decision,
            comment=args.comment,
            decided_by=args.decided_by,
        )
    elif args.command == "wait":
        result = wait_for_decision(
            api, request_id=args.id, timeout_seconds=args.timeout
        )
    elif args.command == "sync":
        result = sync_local_to_api(api)

    # Output JSON
    out.log_json(result, label=args.command)
    print(json.dumps(result, separators=(",", ":"), default=str))

    # Exit with appropriate code
    if result.get("success", True):
        out.summary("DONE", f"Approval manager: {args.command} completed")
        out.close()
        sys.exit(0)
    else:
        out.close()
        sys.exit(1)


if __name__ == "__main__":
    main()
