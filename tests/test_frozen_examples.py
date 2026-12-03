"""Run every frozen ticket example (.factory/tickets/*/examples/{accept,reject}-*.sh).

The examples are the acceptance checks written before the code (factory SPINE AD-7).
Running them here keeps them honest after the ticket is done.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = sorted(
    p for p in (ROOT / ".factory" / "tickets").glob("*/examples/*.sh")
    if p.name.startswith(("accept-", "reject-"))
)


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda p: f"{p.parts[-3]}/{p.stem}")
def test_example(script: Path):
    result = subprocess.run(["bash", str(script)], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stdout + result.stderr


def test_examples_exist():
    assert EXAMPLES, "no frozen examples found"
