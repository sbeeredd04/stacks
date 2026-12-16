"""Run every frozen ticket example of a finished ticket (.factory/tickets/<id>/examples/*.sh).

The examples are the acceptance checks written before the code (factory SPINE AD-7). Tickets
whose run record is `closed`, or that tests/superseded_tickets.txt lists, were superseded and are skipped; their examples stay as history.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TICKETS = ROOT / ".factory" / "tickets"

# Product files that a badly isolated example might write. Snapshot and restore
# around each example so a leftover like entries/gstack-copy.yaml, or a live
# README/METHODOLOGY.md write, cannot leak into later tests or the worktree.
_WATCH_FILES = ("README.md", "METHODOLOGY.md")
_WATCH_TREES = ("entries", "data", "schema", "skills", "scripts", "tests/fixtures")
_SKIP_PARTS = {".git", "__pycache__", ".pytest_cache"}


def _watched_files() -> list[Path]:
    out = [ROOT / rel for rel in _WATCH_FILES]
    for tree in _WATCH_TREES:
        base = ROOT / tree
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if any(part in _SKIP_PARTS or part.endswith(".pyc") for part in path.parts):
                continue
            out.append(path)
    return out


def _snapshot() -> dict[str, bytes | None]:
    return {str(path.relative_to(ROOT)): path.read_bytes() if path.exists() else None
            for path in _watched_files()}


def _restore(snap: dict[str, bytes | None]) -> None:
    current = {str(path.relative_to(ROOT)) for path in _watched_files()}
    for rel in current - set(snap):
        path = ROOT / rel
        if path.is_file():
            path.unlink()
    for rel, body in snap.items():
        path = ROOT / rel
        if body is None:
            if path.exists():
                path.unlink()
            continue
        if not path.exists() or path.read_bytes() != body:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)


SUPERSEDED = {
    line.strip() for line in (ROOT / "tests" / "superseded_tickets.txt").read_text().splitlines()
    if line.strip() and not line.startswith("#")
}


def _skip_example(script: Path) -> bool:
    """Skip a closed ticket, a superseded ticket, or a single superseded example (`ticket/stem`)."""
    ticket = script.parts[-3]
    if ticket in SUPERSEDED or f"{ticket}/{script.stem}" in SUPERSEDED:
        return True
    record = ROOT / ".factory" / "runs" / f"{ticket}.json"
    return record.is_file() and json.loads(record.read_text()).get("phase") == "closed"


# These examples compare against ../spec, which exists only in the Stacks Ledger working folder.
NEEDS_SPEC_FOLDER = {"accept-resync-is-idempotent"}
HAS_SPEC_FOLDER = (ROOT.parent / "spec").is_dir()

EXAMPLES = sorted(
    p for p in TICKETS.glob("*/examples/*.sh")
    if p.name.startswith(("accept-", "reject-")) and not _skip_example(p)
)


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda p: f"{p.parts[-3]}/{p.stem}")
def test_example(script: Path):
    if script.stem in NEEDS_SPEC_FOLDER and not HAS_SPEC_FOLDER:
        pytest.skip("needs the ../spec folder")
    snap = _snapshot()
    env = os.environ.copy()
    # Frozen examples that call check.sh must not recurse into this suite.
    env["LEDGER_CHECK_SKIP_PYTEST"] = "1"
    # Sync examples test what a sync does, not the calendar. Pin the day before the 2026-12-15
    # sync cutoff; tests/test_sync_guards.py covers the cutoff itself.
    env.setdefault("LEDGER_TODAY", "2026-12-14")
    proc = subprocess.Popen(
        ["bash", str(script)],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
        env=env,
    )
    try:
        stdout, stderr = proc.communicate(timeout=180)
        result = subprocess.CompletedProcess(proc.args, proc.returncode, stdout, stderr)
        assert result.returncode == 0, (result.stdout or "") + (result.stderr or "")
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait(timeout=5)
        raise
    finally:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait(timeout=5)
        _restore(snap)


def test_examples_exist():
    assert EXAMPLES, "no frozen examples found"
