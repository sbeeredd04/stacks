"""Unit tests for scripts/refresh.py and scripts/check_links.py helpers (no network)."""
import check_links as cl
import refresh as rf


def test_extract_strips_markdown_and_fragments():
    text = "see [a](https://x.org/a#top), <https://x.org/b>. and https://x.org/c)."
    assert cl.extract(text) == ["https://x.org/a", "https://x.org/b", "https://x.org/c"]


def test_extract_yaml_value():
    assert cl.extract("url: https://github.com/o/n\n") == ["https://github.com/o/n"]


def test_syntax_error_flags_placeholders():
    assert cl.syntax_error("https://example.org/ok") is None
    assert cl.syntax_error("https://example.org/<repo>")
    assert cl.syntax_error("https://TODO")
    assert cl.syntax_error("ftp://example.org/x")


def test_scalar_quotes_odd_branch_names():
    assert rf.scalar("main") == "main"
    assert rf.scalar("feat: x") == '"feat: x"'


def test_block_replacement_keeps_latest_release():
    old = ("repo_facts:\n  stars: {value: null, checked: null, scope: none}\n"
           "  archived: null\n  latest_release:\n    tag: v1\n    date: 2026-01-01\n")
    facts = {"stars": 5, "archived": False, "branch": "main", "date": "2026-11-30", "checked": "2026-12-03",
             "stars_scope": "repo", "commit_scope": "default-branch"}
    out = rf.render_block(facts, old)
    assert "value: 5" in out and "latest_release:" in out and "tag: v1" in out
    assert rf.BLOCK.search(old + "next: 1\n").group(0) == old


def test_extract_relative_skips_urls_and_fragments():
    text = "see [docs](DISCLOSURES.md), [skill](skills/retro/), [web](https://x.org/a), [top](#top)."
    assert cl.extract_relative(text) == ["DISCLOSURES.md", "skills/retro/"]


def test_missing_relative_detects_absent_and_ok_paths():
    readme = cl.lib.ROOT / "README.md"
    assert cl.missing_relative(readme, "LICENSE") is None
    assert cl.missing_relative(readme, "LICENSE-DATA") is None
    assert cl.missing_relative(readme, "skills/retro/") is None
    assert cl.missing_relative(readme, "skills/retro/LICENSE") is None
    assert cl.missing_relative(readme, "no-such-file.md")
