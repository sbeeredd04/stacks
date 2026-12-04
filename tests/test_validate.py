from __future__ import annotations

import shutil

import yaml

from conftest import FIXTURES, ROOT


def test_locked_fixtures_validate(run):
    for path in sorted(FIXTURES.glob("placeholder-*.yaml")):
        result = run("validate.py", "--as-of", "2026-12-03", str(path))
        assert result.returncode == 0, path.name + "\n" + result.stdout


def test_repo_entries_validate(run):
    result = run("validate.py", "--as-of", "2026-12-03", str(ROOT / "entries"))
    assert result.returncode == 0, result.stdout


def test_duplicate_repo_is_refused(run, tmp_path):
    src = yaml.safe_load((FIXTURES / "placeholder-stack-e2.yaml").read_text())
    for slug in ("one", "two"):
        d = dict(src, slug=slug, name=f"Name {slug}", repo="https://github.com/Org/Thing" + ("/" if slug == "two" else ""))
        d["url"] = f"https://example.com/{slug}"
        d["sources"] = [d["url"]]
        (tmp_path / f"{slug}.yaml").write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False))
    result = run("validate.py", "--as-of", "2026-12-03", str(tmp_path))
    assert result.returncode == 1 and "duplicate repo" in result.stdout


def test_duplicate_url_is_refused(run, tmp_path):
    """A leftover second copy of a seed (same name/repo/url, different slug) is refused."""
    src = yaml.safe_load((FIXTURES / "placeholder-stack-e2.yaml").read_text())
    for slug in ("one", "two"):
        d = dict(src, slug=slug)
        (tmp_path / f"{slug}.yaml").write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False))
    result = run("validate.py", "--as-of", "2026-12-03", str(tmp_path))
    assert result.returncode == 1
    text = result.stdout.lower()
    assert "duplicate" in text


def test_selftest_passes(run):
    result = run("selftest.py")
    assert result.returncode == 0, result.stdout + result.stderr


def test_seeds_have_no_entry_review():
    for path in sorted((ROOT / "entries").glob("*.yaml")):
        d = yaml.safe_load(path.read_text())
        assert not [r for r in d["reviewed_by"] if r["scope"] == "entry"], path.name


def test_fixture_copy_is_untouched(tmp_path):
    shutil.copy(FIXTURES / "placeholder-stack-e2.yaml", tmp_path)  # fixtures stay readable
