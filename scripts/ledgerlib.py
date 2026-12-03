"""Shared helpers for the Stacks Ledger scripts.

Python 3.11+, standard library plus PyYAML. Two things live here:

* load_yaml: a safe YAML loader that keeps dates as text (so 2026-12-03 stays a string).
* check_schema: a small JSON Schema checker. It supports only the keywords the entry schema
  uses and raises on any other keyword, so a schema change can never be silently ignored.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
ENTRIES_DIR = ROOT / "entries"
DATA_DIR = ROOT / "data"
SCHEMA_PATH = ROOT / "schema" / "entry.schema.json"

CELL_KEYS = [f"L{i}" for i in range(1, 9)]
TIER_ORDER = {"E3": 3, "E2": 2, "E1": 1, "E0": 0}


class _TextDateLoader(yaml.SafeLoader):
    """SafeLoader that does not turn ISO dates into datetime objects."""


_TextDateLoader.yaml_implicit_resolvers = {
    key: [(tag, regexp) for tag, regexp in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_yaml(path: Path) -> Any:
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.load(handle, Loader=_TextDateLoader)  # noqa: S506 (safe subclass)


def load_json(path: Path) -> Any:
    with Path(path).open(encoding="utf-8") as handle:
        return json.load(handle)


def entry_files(entries_dir: Path = ENTRIES_DIR) -> list[Path]:
    return sorted(Path(entries_dir).glob("*.yaml"))


def load_entries(entries_dir: Path = ENTRIES_DIR) -> list[tuple[Path, Any]]:
    return [(path, load_yaml(path)) for path in entry_files(entries_dir)]


def normalize_url(url: str) -> str:
    """Lower-case, no trailing slash, no .git suffix: two spellings of one repo compare equal."""
    text = url.strip().lower().rstrip("/")
    if text.endswith(".git"):
        text = text[:-4]
    return text


def github_slug(url: str | None) -> str | None:
    """owner/name for a github.com repo URL, else None."""
    if not url:
        return None
    match = re.match(r"^https://github\.com/([^/\s]+)/([^/\s#?]+)", url.strip(), re.IGNORECASE)
    if not match:
        return None
    name = match.group(2)
    if name.lower().endswith(".git"):
        name = name[:-4]
    return f"{match.group(1)}/{name}"


# --- JSON Schema subset -------------------------------------------------------------------

_ANNOTATIONS = {"$schema", "$id", "title", "description", "$defs", "default", "examples"}
_SUPPORTED = _ANNOTATIONS | {
    "type", "enum", "pattern", "minLength", "maxLength", "minItems", "uniqueItems",
    "items", "properties", "required", "additionalProperties", "$ref",
}
_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "null": type(None),
}


class SchemaError(Exception):
    """The schema itself uses something this checker does not support."""


def _type_ok(value: Any, name: str) -> bool:
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if name == "boolean":
        return isinstance(value, bool)
    return isinstance(value, _TYPES[name])


def _resolve(ref: str, root: dict) -> dict:
    if not ref.startswith("#/"):
        raise SchemaError(f"unsupported $ref {ref!r}")
    node: Any = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def check_schema(value: Any, schema: dict, root: dict | None = None, path: str = "$") -> list[str]:
    """Return a list of 'path: message' strings; empty means valid."""
    root = root if root is not None else schema
    unknown = set(schema) - _SUPPORTED
    if unknown:
        raise SchemaError(f"unsupported schema keyword(s) at {path}: {sorted(unknown)}")
    if "$ref" in schema:
        return check_schema(value, _resolve(schema["$ref"], root), root, path)

    errors: list[str] = []
    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(value, name) for name in names):
            return [f"{path}: expected {' or '.join(names)}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} is not one of {schema['enum']}")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: shorter than {schema['minLength']} characters")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: longer than {schema['maxLength']} characters ({len(value)})")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: needs at least {schema['minItems']} item(s)")
        if schema.get("uniqueItems"):
            seen: list[Any] = []
            for item in value:
                if item in seen:
                    errors.append(f"{path}: duplicate item {item!r}")
                seen.append(item)
        if "items" in schema:
            for index, item in enumerate(value):
                errors.extend(check_schema(item, schema["items"], root, f"{path}[{index}]"))

    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required field '{key}'")
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for key, item in value.items():
            if key in props:
                errors.extend(check_schema(item, props[key], root, f"{path}.{key}"))
            elif extra is False:
                errors.append(f"{path}: unknown field '{key}'")
            elif isinstance(extra, dict):
                errors.extend(check_schema(item, extra, root, f"{path}.{key}"))
    return errors
