#!/usr/bin/env python3
"""Port rubric.md § 6 Launch policy into data/taxonomy.yaml.

Used by scripts/sync_from_spec.sh after it copies the locked taxonomy, so the
section is not dropped. taxonomy_version stays 1; this is not an enum.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

START = "# --- launch_policy (ported from rubric.md § 6; re-applied by scripts/sync_from_spec.sh) ---"
END = "# --- end launch_policy ---"


def policy_from_rubric(path: Path) -> dict | None:
    if not path.is_file():
        return None
    raw = path.read_text(encoding="utf-8")
    match = re.search(r"^## 6\. Launch policy[^\n]*\n+(.*?)(?=^## |\Z)", raw, re.S | re.M)
    if not match:
        return None
    prose, bullets = [], []
    for line in match.group(1).splitlines():
        if line.startswith("- "):
            bullets.append(line[2:].strip())
        elif line.strip():
            prose.append(line.strip())
    if not bullets:
        return None
    return {
        "heading": "Launch policy",
        "source": "rubric.md § 6 (LOCKED v1.2)",
        "max_tier": "E1",
        "outside_reviewer": False,
        "prose": " ".join(prose),
        "bullets": bullets,
    }


def strip_block(text: str) -> str:
    return re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S)


def render_block(policy: dict) -> str:
    bullets = "\n".join(f'    - "{b}"' for b in policy["bullets"])
    prose = policy["prose"].strip()
    return (
        f"{START}\n"
        "# Not an enum. taxonomy_version stays 1. Source: rubric.md section 6.\n"
        "launch_policy:\n"
        f"  heading: {policy['heading']}\n"
        f"  source: \"{policy['source']}\"\n"
        f"  max_tier: {policy['max_tier']}\n"
        "  outside_reviewer: false\n"
        "  prose: >\n"
        f"    {prose}\n"
        "  bullets:\n"
        f"{bullets}\n"
        f"{END}\n"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--spec", type=Path, default=Path(__file__).resolve().parent.parent.parent / "spec")
    ap.add_argument("--taxonomy", type=Path, default=Path("data/taxonomy.yaml"))
    args = ap.parse_args(argv)
    if not args.taxonomy.is_file():
        print(f"port_launch_policy: no taxonomy at {args.taxonomy}", file=sys.stderr)
        return 1
    policy = policy_from_rubric(args.spec / "rubric.md")
    text = strip_block(args.taxonomy.read_text(encoding="utf-8"))
    if policy is None:
        args.taxonomy.write_text(text.rstrip() + "\n", encoding="utf-8")
        print("port_launch_policy: rubric.md § 6 not found; no launch_policy block written", file=sys.stderr)
        return 1
    args.taxonomy.write_text(text.rstrip() + "\n\n" + render_block(policy), encoding="utf-8")
    data = yaml.safe_load(args.taxonomy.read_text(encoding="utf-8"))
    if data.get("launch_policy", {}).get("max_tier") != "E1":
        print("port_launch_policy: taxonomy failed to load launch_policy.max_tier=E1", file=sys.stderr)
        return 1
    print("re-applied launch_policy from rubric.md § 6")
    return 0


if __name__ == "__main__":
    sys.exit(main())
