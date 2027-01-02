"""Real (non-mocked) guard tests that script failures reach the operator.

TRDD-MFLFDHF5. amcos_team_registry.py main()'s catch-all reported through
AmcosOutput.log(), which writes to the log FILE only. Any exception escaping
main() exited 1 with zero stdout and zero stderr.

Exercised against the real code: the actual CLI runs as a subprocess with its
frozen-CLI env var pointed at a nonexistent binary (no network, no AI Maestro
hub required).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

_SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
_REGISTRY = _SCRIPTS / "amcos_team_registry.py"


def _run_registry_list_with_broken_cli() -> subprocess.CompletedProcess[str]:
    """Run `amcos_team_registry.py list` with its teams CLI pointed at nothing.

    subprocess.run raises OSError inside _run_cli, which returns
    {"success": False}, which makes the list branch raise RuntimeError, which
    lands in main()'s catch-all — the code path under test, reached without
    any network or running hub.
    """
    env = dict(os.environ)
    env["AIMAESTRO_TEAMS_CLI"] = "/nonexistent/no-such-teams-cli"
    return subprocess.run(
        [sys.executable, str(_REGISTRY), "list"],
        capture_output=True,
        text=True,
        timeout=120,
        env=env,
    )


def test_registry_failure_is_visible_to_the_operator() -> None:
    """A failing team-registry subcommand prints its error, not just exit 1."""
    proc = _run_registry_list_with_broken_cli()
    combined = proc.stdout + proc.stderr
    assert combined.strip(), (
        "exit code alone with no output — the operator gets a silent failure "
        "(this is the exact TRDD-MFLFDHF5 regression)"
    )
    assert "FAILED" in combined, f"no FAILED summary line in output: {combined!r}"


def test_registry_failure_still_exits_nonzero() -> None:
    """Surfacing the error must not soften the fail-fast exit status."""
    proc = _run_registry_list_with_broken_cli()
    assert proc.returncode != 0, "a failed listing must still exit non-zero"


def test_registry_error_text_names_the_cause() -> None:
    """The surfaced summary carries the underlying cause, not a bare label."""
    proc = _run_registry_list_with_broken_cli()
    combined = proc.stdout + proc.stderr
    assert "List teams" in combined or "no-such-teams-cli" in combined, (
        f"surfaced text does not identify what failed: {combined!r}"
    )
