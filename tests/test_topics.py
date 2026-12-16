"""Tests for taxonomy v2: the topics field, taxonomy_version 1 and 2, and the stored-tags refusal."""
import json

import pytest
import yaml

from conftest import FIXTURES, ROOT

BASE = FIXTURES / "placeholder-stack-e2.yaml"


def _write(tmp_path, **changes):
    d = yaml.safe_load(BASE.read_text())
    for k, v in changes.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    path = tmp_path / f"{d['slug']}.yaml"
    path.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False))
    return path


def _run(run, path):
    return run("validate.py", "--as-of", "2026-12-03", str(path))


def test_taxonomy_topics_list_matches_schema():
    topics = list(yaml.safe_load((ROOT / "data" / "taxonomy.yaml").read_text())["topics"])
    schema = json.loads((ROOT / "schema" / "entry.schema.json").read_text())
    assert len(topics) == 30 and len(set(topics)) == 30
    assert topics[-2:] == ["catalog", "observability"]
    assert schema["properties"]["topics"]["items"]["enum"] == topics
    assert schema["properties"]["taxonomy_version"] == {"enum": [1, 2]}


def test_v1_without_topics_is_valid(run, tmp_path):
    assert _run(run, _write(tmp_path, taxonomy_version=1)).returncode == 0


@pytest.mark.parametrize("topics", [["testing"], ["testing", "ci-cd", "devops", "security", "docs"]])
def test_v2_with_one_to_five_topics_is_valid(run, tmp_path, topics):
    assert _run(run, _write(tmp_path, taxonomy_version=2, topics=topics)).returncode == 0


def test_v1_with_valid_topics_is_valid(run, tmp_path):
    assert _run(run, _write(tmp_path, taxonomy_version=1, topics=["web-dev", "frontend"])).returncode == 0


def test_v2_without_topics_is_rejected(run, tmp_path):
    assert _run(run, _write(tmp_path, taxonomy_version=2)).returncode == 1


@pytest.mark.parametrize("version", [1, 2])
@pytest.mark.parametrize("topics", [
    [],
    ["testing", "ci-cd", "devops", "security", "docs", "data"],
    ["not-a-topic"],
    ["testing", "testing"],
    "testing",
])
def test_bad_topics_are_rejected(run, tmp_path, version, topics):
    assert _run(run, _write(tmp_path, taxonomy_version=version, topics=topics)).returncode == 1


def test_taxonomy_version_3_is_rejected(run, tmp_path):
    assert _run(run, _write(tmp_path, taxonomy_version=3, topics=["testing"])).returncode == 1


def test_stored_tags_are_rejected(run, tmp_path):
    result = _run(run, _write(tmp_path, taxonomy_version=2, topics=["testing"], tags=["skill", "testing"]))
    assert result.returncode == 1 and "tags is derived" in result.stdout
