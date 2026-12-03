from __future__ import annotations

import json
from pathlib import Path

import pytest

import ledgerlib as lib
import validate as v


def run(entries: Path):
    return v.validate(entries, lib.DATA_DIR, lib.SCHEMA_PATH)


def test_valid_entry_passes(write_entry):
    path = write_entry("demo")
    errors, _, count = run(path.parent)
    assert errors == [] and count == 1


def test_dates_stay_text(tmp_path):
    f = tmp_path / "x.yaml"
    f.write_text("d: 2026-12-03\n", encoding="utf-8")
    assert lib.load_yaml(f) == {"d": "2026-12-03"}


def test_duplicate_repo_ignores_case_slash_and_git_suffix(write_entry):
    write_entry("one", repo="https://github.com/Org/Thing")
    path = write_entry("two", repo="https://github.com/org/thing.git/")
    errors, _, _ = run(path.parent)
    assert any("duplicate repo" in e for e in errors)


def test_monorepo_paths_are_not_duplicates(write_entry):
    write_entry("one", repo="https://github.com/org/mono", extra="path: one\n")
    path = write_entry("two", repo="https://github.com/org/mono", extra="path: two\n")
    errors, _, _ = run(path.parent)
    assert errors == []


def test_unknown_tag_and_host(write_entry):
    path = write_entry("demo")
    text = path.read_text().replace("tags: [planning, skills-pack]", "tags: [vibes]").replace("hosts: [claude-code]", "hosts: [emacs]")
    path.write_text(text)
    errors, _, _ = run(path.parent)
    assert any("unknown tag 'vibes'" in e for e in errors)
    assert any("unknown host 'emacs'" in e for e in errors)


def test_filled_cell_needs_link(write_entry):
    path = write_entry("demo")
    path.write_text(path.read_text().replace('L2: {cell: "?", link: null}', 'L2: {cell: "●", link: null}'))
    errors, _, _ = run(path.parent)
    assert any("L2" in e and "no link" in e for e in errors)


def test_e2_needs_a_filled_cell(write_entry):
    path = write_entry("demo", tier="E2")
    errors, _, _ = run(path.parent)
    assert any("tier E2 needs" in e for e in errors)


def test_nr_is_reserved_for_author_entries(write_entry):
    path = write_entry("demo", tier="NR")
    errors, _, _ = run(path.parent)
    assert any("reserved for author-entry" in e for e in errors)


def test_author_entry_nr_is_fine(write_entry):
    path = write_entry("demo", tier="NR")
    path.write_text(path.read_text().replace("disclosure: none", "disclosure: author-entry"))
    errors, _, _ = run(path.parent)
    assert errors == []


def test_repo_or_product_url_required(write_entry):
    path = write_entry("demo")
    path.write_text("".join(l for l in path.read_text().splitlines(True) if not l.startswith("repo:")))
    errors, _, _ = run(path.parent)
    assert any("needs repo" in e for e in errors)


def test_unknown_field_and_http_link_rejected(write_entry):
    path = write_entry("demo", extra="stars: 5\n")
    path.write_text(path.read_text().replace("repo: https://", "repo: http://"))
    errors, _, _ = run(path.parent)
    assert any("unknown field 'stars'" in e for e in errors)
    assert any("$.repo" in e for e in errors)


def test_broken_yaml_is_reported_not_raised(tmp_path):
    (tmp_path / "bad.yaml").write_text("a: [unclosed\n")
    errors, _, _ = run(tmp_path)
    assert errors and "cannot parse YAML" in errors[0]


def test_one_line_max_length(write_entry):
    path = write_entry("demo")
    path.write_text(path.read_text().replace("A neutral one-line description of the demo stack.", "x" * 141))
    errors, _, _ = run(path.parent)
    assert any("longer than 140" in e for e in errors)


def test_repo_entries_are_valid_and_seeds_are_labelled():
    errors, _, count = run(lib.ENTRIES_DIR)
    assert errors == [] and count >= 1
    for path, entry in lib.load_entries():
        if entry.get("seed") is not True:
            continue
        assert entry.get("seed_note"), f"{path.name}: seed entries carry a seed_note"


# --- the small JSON Schema checker -----------------------------------------------------

def test_schema_file_uses_only_supported_keywords():
    schema = json.loads(lib.SCHEMA_PATH.read_text())
    # Raises SchemaError on any keyword the checker does not implement.
    lib.check_schema({}, schema)


def test_unsupported_keyword_raises():
    with pytest.raises(lib.SchemaError):
        lib.check_schema(1, {"type": "integer", "multipleOf": 2})


def test_checker_basics():
    schema = {"type": "object", "required": ["a"], "additionalProperties": False,
              "properties": {"a": {"type": "string", "enum": ["x"]}, "b": {"type": "array", "uniqueItems": True, "items": {"type": "integer"}}}}
    assert lib.check_schema({"a": "x", "b": [1, 2]}, schema) == []
    assert lib.check_schema({"b": [1, 1]}, schema) != []
    assert any("not one of" in e for e in lib.check_schema({"a": "y"}, schema))
    assert any("unknown field" in e for e in lib.check_schema({"a": "x", "z": 1}, schema))
    assert lib.check_schema({"a": "x", "b": [True]}, schema) != []  # bool is not an integer
