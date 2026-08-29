"""Real (non-mocked) guard tests that script failures reach the operator.

TRDD-MFLFDHF5. Two defects of the same class — an error was produced and then
not shown:

  A) amcos_team_registry.py main()'s catch-all reported through
     AmcosOutput.log(), which writes to the log FILE only. Any exception
     escaping main() exited 1 with zero stdout and zero stderr.
  B) amcos_bump_version.py's --dry-run scan did `except Exception: pass`,
     while the real update path records (False, "Error updating ..."), so the
     preview silently omitted the files that would fail for real.

Both are exercised against the real code — A by running the actual CLI as a
subprocess with its frozen-CLI env var pointed at a nonexistent binary (no
network, no AI Maestro hub required), B by calling the real function over a
real temp tree containing a genuinely unreadable file.
"""

from __future__ import annotations

import os
import stat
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


def test_bump_version_dry_run_reports_unreadable_files(tmp_path: Path) -> None:
    """--dry-run reports an unreadable file instead of omitting it silently.

    The dry-run scan lives inline in main(), so this drives the real CLI over a
    real temp plugin root holding a genuinely unreadable .py file.
    """
    manifest = tmp_path / ".claude-plugin" / "plugin.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text('{"name": "t", "version": "1.0.0"}\n', encoding="utf-8")
    (tmp_path / "good.py").write_text('__version__ = "1.0.0"\n', encoding="utf-8")
    bad = tmp_path / "bad.py"
    bad.write_text('__version__ = "1.0.0"\n', encoding="utf-8")
    bad.chmod(0o000)  # genuinely unreadable — no mocking

    if os.access(bad, os.R_OK):  # running as root: the premise cannot hold
        bad.chmod(stat.S_IRUSR | stat.S_IWUSR)
        return
    try:
        proc = subprocess.run(
            [
                sys.executable,
                str(_SCRIPTS / "amcos_bump_version.py"),
                "--patch",
                "--dry-run",
                "--plugin-dir",
                str(tmp_path),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
    finally:
        bad.chmod(stat.S_IRUSR | stat.S_IWUSR)

    # The per-file detail is written to the run's log file; the summary names it.
    log_line = [
        ln for ln in (proc.stdout + proc.stderr).splitlines() if ln.startswith("Log: ")
    ]
    assert log_line, f"no log path in output: {proc.stdout + proc.stderr!r}"
    log_text = Path(log_line[0][len("Log: ") :].strip()).read_text(encoding="utf-8")

    assert "bad.py" in log_text, (
        "dry-run silently omitted an unreadable file the real run would report "
        f"(TRDD-MFLFDHF5 finding B); log was:\n{log_text}"
    )
    assert "Error updating" in log_text, (
        f"dry-run did not mirror the real path's error wording; log was:\n{log_text}"
    )
