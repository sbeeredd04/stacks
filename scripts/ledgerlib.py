"""Shared helpers for the Stacks Ledger scripts. Python 3.11+, PyYAML.

load_yaml keeps ISO dates as text (so `2026-12-03` stays a string and sorts and prints as written).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
ENTRIES_DIR = ROOT / "entries"
DATA_DIR = ROOT / "data"

CELL_KEYS = [f"L{i}" for i in range(1, 9)]
TIER_ORDER = {"E3": 3, "E2": 2, "E1": 1, "E0": 0}


class _TextDateLoader(yaml.SafeLoader):
    """SafeLoader that does not turn ISO dates into date objects."""


_TextDateLoader.yaml_implicit_resolvers = {
    key: [(tag, regexp) for tag, regexp in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_yaml(path: Path) -> Any:
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.load(handle, Loader=_TextDateLoader)  # noqa: S506 (safe subclass)


def entry_files(entries_dir: Path = ENTRIES_DIR) -> list[Path]:
    return sorted(Path(entries_dir).glob("*.yaml"))


def load_entries(entries_dir: Path = ENTRIES_DIR) -> list[tuple[Path, dict]]:
    return [(path, load_yaml(path)) for path in entry_files(entries_dir)]


def github_slug(url: str | None) -> str | None:
    """owner/name for a github.com repo URL, else None."""
    if not url:
        return None
    match = re.match(r"^https?://github\.com/([^/\s]+)/([^/\s#?]+)", url.strip(), re.IGNORECASE)
    if not match:
        return None
    name = match.group(2)
    if name.endswith(".git"):
        name = name[:-4]
    return f"{match.group(1)}/{name}"
