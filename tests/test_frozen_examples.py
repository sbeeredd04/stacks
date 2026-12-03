"""Run every frozen ticket example of a finished ticket (.factory/tickets/<id>/examples/*.sh).

The examples are the acceptance checks written before the code (factory SPINE AD-7). Tickets
whose run record is `closed`, or that tests/superseded_tickets.txt lists, were superseded and are skipped; their examples stay as history.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TICKETS = ROOT / ".factory" / "tickets"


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
    result = subprocess.run(["bash", str(script)], cwd=ROOT, capture_output=True, text=True, timeout=180)
    assert result.returncode == 0, result.stdout + result.stderr


def test_examples_exist():
    assert EXAMPLES, "no frozen examples found"
