"""Tests for the stacks skill: the generated index, the SKILL.md size cap, and the installer."""
import os
import shutil
import subprocess

import pytest

import build_skill_index as bsi
import ledgerlib as lib

SKILL_DIR = lib.ROOT / "skills" / "stacks"
SKILL_MD = SKILL_DIR / "SKILL.md"
MAX_SKILL_BYTES, MAX_SKILL_LINES = 4096, 60


@pytest.fixture(scope="module")
def entries():
    return [e for _, e in lib.load_entries(lib.ENTRIES_DIR)]


def test_index_matches_entries(entries):
    assert bsi.INDEX.read_text(encoding="utf-8") == bsi.render(entries)


def test_index_has_every_entry_once_sorted(entries):
    lines = bsi.INDEX.read_text(encoding="utf-8").splitlines()
    assert lines[0] == bsi.HEADER
    rows = [line.split("\t") for line in lines[1:]]
    assert all(len(r) == 4 and all(r) for r in rows)
    slugs = [r[0] for r in rows]
    assert slugs == sorted(slugs)
    assert sorted(slugs) == sorted(e["slug"] for e in entries)
    by_slug = {e["slug"]: e for e in entries}
    for slug, name, line, tag_col in rows:
        assert name == " ".join(by_slug[slug]["name"].split())
        assert line == bsi.one_line(by_slug[slug])
        assert tag_col == ",".join(bsi.tags(by_slug[slug]))


def test_one_line_falls_back_to_summary():
    long = "word " * 60
    assert bsi.one_line({"one_line": " Short\n  text "}) == "Short text"
    assert bsi.one_line({"summary": "First sentence. Second one."}) == "First sentence."
    cut = bsi.one_line({"summary": long})
    assert cut.endswith("...") and len(cut) <= bsi.MAX_FALLBACK


def test_check_flags_a_stale_index(run, tmp_path):
    stale = tmp_path / "index.tsv"
    stale.write_text(bsi.HEADER + "\n", encoding="utf-8")
    assert run("build_skill_index.py", "--check", "--out", str(stale)).returncode == 1
    assert run("build_skill_index.py", "--check").returncode == 0


def test_skill_md_stays_small_and_scoped():
    text = SKILL_MD.read_text(encoding="utf-8")
    assert len(text.encode("utf-8")) <= MAX_SKILL_BYTES
    assert len(text.splitlines()) <= MAX_SKILL_LINES
    front = text.split("---")[1]
    assert "name: stacks" in front.splitlines()
    assert "description:" in front and "stacks" in front.split("description:", 1)[1]
    assert "index.tsv" in text
    assert (SKILL_DIR / "LICENSE").read_text(encoding="utf-8").startswith("MIT License")


@pytest.mark.skipif(shutil.which("sh") is None, reason="needs sh")
def test_installer_copies_into_claude_and_codex(tmp_path):
    env = {**os.environ, "HOME": str(tmp_path)}
    env.pop("CLAUDE_SKILLS_DIR", None)
    env.pop("CODEX_SKILLS_DIR", None)
    script = str(lib.ROOT / "scripts" / "install-skill.sh")
    for _ in range(2):  # a second run replaces the earlier install
        out = subprocess.run(["sh", script, "--claude", "--codex"], env=env, capture_output=True, text=True)
        assert out.returncode == 0, out.stderr
    for base in (".claude/skills", ".agents/skills"):
        dest = tmp_path / base / "stacks"
        assert (dest / "SKILL.md").read_bytes() == SKILL_MD.read_bytes()
        assert (dest / "index.tsv").read_bytes() == bsi.INDEX.read_bytes()


def test_installer_leaves_a_foreign_folder_alone(tmp_path):
    other = tmp_path / ".claude" / "skills" / "stacks"
    other.mkdir(parents=True)
    (other / "SKILL.md").write_text("---\nname: something-else\n---\n", encoding="utf-8")
    env = {**os.environ, "HOME": str(tmp_path)}
    env.pop("CLAUDE_SKILLS_DIR", None)
    out = subprocess.run(["sh", str(lib.ROOT / "scripts" / "install-skill.sh"), "--claude"], env=env, capture_output=True, text=True)
    assert out.returncode == 1 and "refusing" in out.stderr
    assert "something-else" in (other / "SKILL.md").read_text(encoding="utf-8")


def test_readme_install_section_names_the_script():
    readme = (lib.ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Install the stacks skill", 1)[1].split("\n## ", 1)[0]
    assert "sh stacks/scripts/install-skill.sh --claude" in section
    assert "sh stacks/scripts/install-skill.sh --codex" in section


def test_tags_are_derived_in_order_and_deduplicated():
    e = {"category": "skill", "topics": ["testing", "skill"], "shapes": ["skills-pack", "plugin"],
         "hosts": ["claude-code", "codex"], "primary_use_case": "testing"}
    assert bsi.tags(e) == ["skill", "testing", "skills-pack", "plugin", "claude-code", "codex"]
    assert bsi.tags({"category": "stack", "shapes": ["cli"], "hosts": ["cursor"], "primary_use_case": "build-feature"}) == \
        ["stack", "cli", "cursor", "build-feature"]


def test_skill_md_explains_tag_matching():
    text = SKILL_MD.read_text(encoding="utf-8")
    assert "tags" in text and "vague" in text
