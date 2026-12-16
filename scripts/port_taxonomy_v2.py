#!/usr/bin/env python3
"""Re-apply the LOCAL taxonomy v2 edits (topics, taxonomy_version 1|2, stored-tags refusal).

    python3 scripts/port_taxonomy_v2.py

Used by scripts/sync_from_spec.sh after it copies the locked spec files, so a spec sync
does not drop them. Idempotent. The controlled topics list and its comment block live in
data/topics_v2.yaml; edit that file, not this script, to change topics.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TOPICS_FILE = ROOT / "data" / "topics_v2.yaml"
TAXONOMY = ROOT / "data" / "taxonomy.yaml"
SCHEMA = ROOT / "schema" / "entry.schema.json"
VALIDATOR = ROOT / "scripts" / "validate.py"
START = "# --- topics ("
END = "# --- end topics ---\n"
LAUNCH = "# --- launch_policy"


def port_taxonomy(block: str) -> None:
    text = TAXONOMY.read_text(encoding="utf-8")
    if START in text:
        a = text.index(START)
        a = text.rfind("\n", 0, a) + 1
        b = text.index(END) + len(END)
        while text[b:b + 1] == "\n":
            b += 1
        text = text[:a] + text[b:]
    i = text.index(LAUNCH)
    sep = "" if text[:i].endswith("\n\n") else "\n"
    text = text[:i] + sep + block.rstrip("\n") + "\n\n" + text[i:]
    TAXONOMY.write_text(text, encoding="utf-8")


def port_schema(topics: list[str]) -> None:
    s = json.loads(SCHEMA.read_text(encoding="utf-8"))
    props = s["properties"]
    props["taxonomy_version"] = {"enum": [1, 2]}
    new = {}
    for k, v in props.items():
        if k == "topics":
            continue
        new[k] = v
        if k == "taxonomy_version":
            new["topics"] = {"type": "array", "items": {"enum": topics}, "minItems": 1, "maxItems": 5, "uniqueItems": True}
    props.clear()
    props.update(new)
    rule = {"if": {"properties": {"taxonomy_version": {"const": 2}}, "required": ["taxonomy_version"]},
            "then": {"required": ["topics"]}}
    allof = s.setdefault("allOf", [])
    if rule not in allof:
        allof.append(rule)
    SCHEMA.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


V_NOTE = "LOCAL (taxonomy v2): rejects a stored `tags` field. topics and taxonomy_version 1|2 are checked by schema/entry.schema.json.\n"
V_HEAD = "Re-sync with scripts/sync_from_spec.sh; do not edit the locked rules here.\n"
V_ANCHOR = '    if not isinstance(d, dict):\n        return [f"{path}: not a mapping"], []\n'
V_CHECK = '''    # LOCAL (taxonomy v2, 2026-12-16): tags is derived from category, topics, shapes, hosts and
    # primary_use_case (see scripts/build_skill_index.py) and is never stored in an entry.
    if "tags" in d:
        return [f"{path.name}: tags is derived and must not be stored; use topics instead"], []
'''


def port_validator() -> None:
    s = VALIDATOR.read_text(encoding="utf-8")
    if V_NOTE not in s:
        assert V_HEAD in s, "validator header changed; update port_taxonomy_v2.py"
        s = s.replace(V_HEAD, V_HEAD + V_NOTE, 1)
    if "tags is derived and must not be stored" not in s:
        assert s.count(V_ANCHOR) == 1, "validator check() changed; update port_taxonomy_v2.py"
        s = s.replace(V_ANCHOR, V_ANCHOR + V_CHECK, 1)
    VALIDATOR.write_text(s, encoding="utf-8")


def main() -> int:
    data = yaml.safe_load(TOPICS_FILE.read_text(encoding="utf-8"))
    topics = list(data["topics"])
    block = data["taxonomy_block"]
    assert list(yaml.safe_load(block)["topics"]) == topics, "topics_v2.yaml block and list disagree"
    port_taxonomy(block)
    port_schema(topics)
    port_validator()
    print(f"ok: taxonomy v2 re-applied ({len(topics)} topics)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
