"""Shared fixtures. Tests use tmp_path only and never touch the network."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


@pytest.fixture
def root() -> Path:
    return ROOT


def entry_text(slug: str = "demo", repo: str | None = None, tier: str = "E0", extra: str = "") -> str:
    """A minimal valid entry; `extra` lines are appended (later keys override nothing, so only add new keys)."""
    repo = repo or f"https://github.com/example-org/{slug}"
    cells = "\n".join(f'  L{i}: {{cell: "?", link: null}}' for i in range(1, 9))
    return (
        f"slug: {slug}\nname: Demo {slug}\nrepo: {repo}\n"
        "one_line: A neutral one-line description of the demo stack.\n"
        "author: Demo Author\nlicense: MIT\ntags: [planning, skills-pack]\nhosts: [claude-code]\n"
        f"evidence_tier: {tier}\nledger:\n{cells}\n"
        "notable_feature: Demo feature.\nknown_limits: Demo limits.\nclaims_checked: []\n"
        f"disclosure: none\nreviewed_by: []\n{extra}"
    )


@pytest.fixture
def write_entry(tmp_path):
    def _write(slug="demo", **kwargs) -> Path:
        directory = tmp_path / "entries"
        directory.mkdir(exist_ok=True)
        path = directory / f"{slug}.yaml"
        path.write_text(entry_text(slug=slug, **kwargs), encoding="utf-8")
        return path

    return _write
