#!/usr/bin/env python3
"""Validate entries/*.yaml: JSON Schema, closed tags, duplicates and the ledger rules.

    python3 scripts/validate.py                    # validate the repo's entries
    python3 scripts/validate.py --entries DIR      # validate another directory (tests, CI)

Exit 0 when every entry passes, 1 when any error is found. Warnings never change the exit code.
Nothing here touches the network.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import yaml  # noqa: E402

import ledgerlib as lib  # noqa: E402

TAG_GROUPS = ("layers", "shapes", "hosts", "postures", "statuses", "disclosures")


def closed_tags(data_dir: Path) -> set[str]:
    tags = lib.load_yaml(data_dir / "tags.yaml")
    out: set[str] = set()
    for group in TAG_GROUPS:
        out.update((tags.get(group) or {}).keys())
    return out


def host_names(data_dir: Path) -> set[str]:
    return set((lib.load_yaml(data_dir / "tags.yaml").get("hosts") or {}).keys())


def validate(entries_dir: Path, data_dir: Path, schema_path: Path):
    """Return (errors, warnings, count). Each message starts with the file name."""
    schema = lib.load_json(schema_path)
    tags_ok = closed_tags(data_dir)
    hosts_ok = host_names(data_dir)
    errors: list[str] = []
    warnings: list[str] = []
    files = lib.entry_files(entries_dir)
    seen_slug: dict[str, str] = {}
    seen_name: dict[str, str] = {}
    seen_repo: dict[str, str] = {}

    for path in files:
        fname = path.name
        try:
            entry = lib.load_yaml(path)
        except yaml.YAMLError as exc:
            mark = getattr(exc, "problem_mark", None)
            where = f" (line {mark.line + 1})" if mark else ""
            problem = getattr(exc, "problem", None) or "invalid YAML"
            errors.append(f"{fname}: cannot parse YAML{where}: {problem}")
            continue
        if not isinstance(entry, dict):
            errors.append(f"{fname}: top level must be a mapping")
            continue

        for message in lib.check_schema(entry, schema):
            errors.append(f"{fname}: {message}")
        if not isinstance(entry.get("slug"), str):
            continue  # the rest keys off the slug; the schema error above already says why

        slug = entry["slug"]
        if slug != path.stem:
            errors.append(f"{fname}: slug '{slug}' must equal the file name '{path.stem}'")
        if not entry.get("repo") and not entry.get("product_url"):
            errors.append(f"{fname}: needs repo (public repository) or product_url (closed source)")

        if slug in seen_slug:
            errors.append(f"{fname}: duplicate slug '{slug}' (also in {seen_slug[slug]})")
        seen_slug.setdefault(slug, fname)
        name_key = str(entry.get("name", "")).strip().lower()
        if name_key in seen_name:
            errors.append(f"{fname}: duplicate name '{entry.get('name')}' (also in {seen_name[name_key]})")
        seen_name.setdefault(name_key, fname)
        for url_field in ("repo", "product_url"):
            url = entry.get(url_field)
            if isinstance(url, str):
                key = lib.normalize_url(url) + (f"#{entry['path']}" if entry.get("path") else "")
                if key in seen_repo:
                    errors.append(f"{fname}: duplicate repo {url} (also in {seen_repo[key]})")
                seen_repo.setdefault(key, fname)

        for tag in entry.get("tags") or []:
            if isinstance(tag, str) and tag not in tags_ok:
                errors.append(f"{fname}: unknown tag '{tag}' (closed set in data/tags.yaml)")
        for host in entry.get("hosts") or []:
            if isinstance(host, str) and host not in hosts_ok:
                errors.append(f"{fname}: unknown host '{host}' (closed set in data/tags.yaml)")

        ledger = entry.get("ledger") if isinstance(entry.get("ledger"), dict) else {}
        for key in lib.CELL_KEYS:
            cell = ledger.get(key)
            if isinstance(cell, dict) and cell.get("cell") == "●" and not cell.get("link"):
                errors.append(f"{fname}: ledger {key} is ● but has no link (no link means ○ or ?)")

        tier = entry.get("evidence_tier")
        disclosure = entry.get("disclosure")
        if disclosure == "author-entry" and tier != "NR" and not entry.get("reviewed_by"):
            errors.append(
                f"{fname}: author-entry needs tier NR or a non-author reviewer in reviewed_by"
            )
        if tier == "NR" and disclosure != "author-entry":
            errors.append(f"{fname}: tier NR is reserved for author-entry entries")
        if tier in ("E2", "E3") and not any(
            isinstance(c, dict) and c.get("cell") == "●" for c in ledger.values()
        ):
            errors.append(f"{fname}: tier {tier} needs at least one ● ledger cell with a link")

    return errors, warnings, len(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--entries", type=Path, default=lib.ENTRIES_DIR)
    parser.add_argument("--data", type=Path, default=lib.DATA_DIR)
    parser.add_argument("--schema", type=Path, default=lib.SCHEMA_PATH)
    args = parser.parse_args(argv)

    errors, warnings, count = validate(args.entries, args.data, args.schema)
    for message in warnings:
        print(f"warn: {message}")
    for message in errors:
        print(f"ERROR {message}")
    if errors:
        print(f"{len(errors)} error(s) in {count} entries")
        return 1
    print(f"ok: {count} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
