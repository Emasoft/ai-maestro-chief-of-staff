"""Tests for the publish gate steps CPV v5.39.8 requires (secret scan, one CPV pin).

CI has no trufflehog, so the exit-code handling runs against a stand-in
executable. What is under test is OUR reading of the exit code and output, not
the scanner itself.

Stdlib + pytest only, matching the rest of the suite.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

import publish  # noqa: E402

RAW_VALUE = "stand-in-value"
FINDING = json.dumps(
    {
        "DetectorName": "AWS",
        "Raw": RAW_VALUE,
        "SourceMetadata": {"Data": {"Filesystem": {"file": "a.txt", "line": 3}}},
    }
)


def _scanner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, exit_code: int, stdout: str = "") -> Path:
    """Install a stand-in trufflehog and return an empty git repo to scan."""
    repo = tmp_path / "repo with space"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    tool = tmp_path / "trufflehog"
    tool.write_text(
        f"#!{sys.executable}\nimport sys\nprint({stdout!r})\nsys.exit({exit_code})\n",
        encoding="utf-8",
    )
    tool.chmod(0o755)
    monkeypatch.setattr(publish.shutil, "which", lambda _name: str(tool))
    return repo


def test_secret_scan_passes_on_exit_zero(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Exit 0 lets the publish continue."""
    publish.secret_scan_step(_scanner(tmp_path, monkeypatch, 0))


@pytest.mark.parametrize("exit_code", [1, 2])
def test_secret_scan_blocks_when_the_scan_did_not_complete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, exit_code: int
) -> None:
    """A scanner error means the tree was not scanned, so it must block."""
    with pytest.raises(SystemExit) as stop:
        publish.secret_scan_step(_scanner(tmp_path, monkeypatch, exit_code))
    assert stop.value.code == 1


def test_secret_scan_blocks_on_a_finding_without_printing_the_value(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The log names the detector and the file, never the value."""
    with pytest.raises(SystemExit) as stop:
        publish.secret_scan_step(_scanner(tmp_path, monkeypatch, 183, FINDING))
    assert stop.value.code == 1
    printed = capsys.readouterr()
    assert "AWS credential in a.txt:3" in printed.err
    assert RAW_VALUE not in printed.out + printed.err


def test_secret_scan_blocks_when_trufflehog_is_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A missing scanner stops the publish instead of passing unscanned."""
    monkeypatch.setattr(publish.shutil, "which", lambda _name: None)
    with pytest.raises(SystemExit) as stop:
        publish.secret_scan_step(tmp_path)
    assert stop.value.code == 1


def test_local_gate_and_ci_pin_the_same_cpv_release() -> None:
    """publish.py, ci.yml and release.yml must run the same validator release."""
    pins: list[str] = []
    for rel in ("scripts/publish.py", ".github/workflows/ci.yml", ".github/workflows/release.yml"):
        found = re.findall(r"claude-plugins-validation@(v[\d.]+)", (PLUGIN_ROOT / rel).read_text(encoding="utf-8"))
        assert found, f"no CPV pin in {rel}"
        pins += found
    assert len(set(pins)) == 1, pins
