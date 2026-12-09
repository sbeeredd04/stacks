"""Unit tests for scripts/build_readme.py: picks slot, take tolerance, determinism, sections."""
import copy
import datetime as dt
import sys

import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "scripts"))

import build_readme as br  # noqa: E402
import ledgerlib as lib  # noqa: E402

def _as_of() -> dt.date:
    """The stamp the README gets when no --as-of is given: newest checked date in the entries."""
    return br.default_as_of([e for _, e in lib.load_entries(lib.ENTRIES_DIR)])


AS_OF = _as_of()


@pytest.fixture(scope="module")
def inputs():
    entries = [e for _, e in lib.load_entries(lib.ENTRIES_DIR)]
    return entries, lib.load_yaml(lib.DATA_DIR / "taxonomy.yaml"), lib.load_yaml(lib.DATA_DIR / "site.yaml")


def test_repo_readme_is_current(inputs):
    assert br.README.read_text(encoding="utf-8") == br.render(*inputs, AS_OF)


def test_render_is_deterministic(inputs):
    assert br.render(*inputs, AS_OF) == br.render(*inputs, AS_OF)


def test_no_take_means_no_verdict_groups(inputs):
    entries, tax, site = inputs
    stripped = copy.deepcopy(entries)
    for e in stripped:
        e.pop("take", None)
    out = br.render(stripped, tax, site, AS_OF, picks={})
    assert "### " not in (out.split("## Stacks")[0] if "## Stacks" in out else out)
    assert "### Daily driver" not in out and "### Recommended" not in out


def test_take_adds_picks_without_changing_order(inputs):
    entries, tax, site = inputs
    plain = br.render(entries, tax, site, AS_OF)
    taken = copy.deepcopy(entries)
    taken[0]["take"] = {"by": "sri", "verdict": "recommended", "uses_it": True,
                        "line": "Worth a look.", "date": "2026-12-03", "why": ["reason one"]}
    out = br.render(taken, tax, site, AS_OF)
    assert "## Sri's picks" in out and "### Recommended" in out
    assert "Worth a look." in out and "reason one" not in out.split("## Stacks")[0]
    assert out.index("## Sri's picks") < out.index("## Stacks")
    # first heading after the title is picks
    first = next(line[3:] for line in out.splitlines() if line.startswith("## "))
    assert first == "Sri's picks"
    table = lambda text: [l.split(" | ")[0] for l in text.splitlines() if l.startswith("| [")]
    assert table(plain) == table(out)


@pytest.mark.parametrize("bad", [None, "just a string", {}, {"verdict": "unheard-of"}])
def test_odd_take_values_do_not_crash(inputs, bad):
    entries, tax, site = inputs
    odd = copy.deepcopy(entries)
    odd[0]["take"] = bad
    assert "## Stacks" in br.render(odd, tax, site, AS_OF)


def test_sections_are_a_plain_list_with_picks_slot():
    names = [n for n, _ in br.SECTIONS]
    assert names.index("intro") < names.index("picks") < names.index("ledger")


def test_extra_section_can_be_added(inputs, monkeypatch):
    monkeypatch.setattr(br, "SECTIONS", [*br.SECTIONS, ("extra", lambda ctx: "## Extra\n\nhello")])
    assert "## Extra" in br.render(*inputs, AS_OF)


def test_methodology_is_separate_doc(inputs):
    readme, meth = br.render_docs(*inputs, AS_OF)
    assert "## How to read this ledger" not in readme
    assert "| Cell | What it records |" not in readme
    assert "| Cell | What it records |" in meth and "| Tier | Meaning |" in meth
    assert "| Cell | What it records |" not in readme


def test_preview_takes_do_not_mutate_source_entries(inputs):
    entries, tax, site = inputs
    before = [e.get("take") for e in entries]
    preview = br.apply_preview_takes(entries, __import__("pathlib").Path("tests/fixtures/picks-preview-takes.yaml"))
    assert [e.get("take") for e in entries] == before
    assert any(
        isinstance(e.get("take"), dict) and str(e["take"].get("line") or "").startswith("Illustrative")
        for e in preview
    )


def test_live_takes_do_not_change_table_order(inputs):
    entries, tax, site = inputs
    stripped = copy.deepcopy(entries)
    for e in stripped:
        e.pop("take", None)
    def rows(text):
        return [line for line in text.splitlines() if line.startswith("| [")]
    assert rows(br.render(entries, tax, site, AS_OF)) == rows(br.render(stripped, tax, site, AS_OF))


def test_from_sri_line_is_data_driven(inputs):
    entries, tax, site = inputs
    picks = {
        "schema_version": 1,
        "own_skills": [{"name": "retro", "path": "skills/retro/",
                        "line": "Sri's own skill. No take, no tier, and not in the ledger tables."}],
    }
    out = br.render(entries, tax, site, AS_OF, picks=picks)
    front = out.split("## Stacks")[0]
    assert "**From Sri:** [retro](skills/retro/) — Sri's own skill. No take, no tier, and not in the ledger tables." in front
    rest = out.split("## Stacks", 1)[1]
    assert "| [retro]" not in rest and "| [Retro]" not in rest


def test_license_note_lists_three_scopes(inputs):
    entries, tax, site = inputs
    picks = {
        "schema_version": 1,
        "own_skills": [{"name": "retro", "path": "skills/retro/", "line": "own skill"}],
    }
    out = br.render(entries, tax, site, AS_OF, picks=picks)
    intro = out.split("## ")[0]
    assert "[CC0 1.0](LICENSE-DATA)" in intro
    assert "[MIT](LICENSE)" in intro
    assert "[MIT](skills/retro/LICENSE)" in intro
    assert "Data and text" in intro and "Scripts" in intro and "Skills" in intro


def test_launch_wording_from_site(inputs):
    entries, tax, site = inputs
    site = dict(site)
    site["launch_max_tier"] = "E1"
    site["outside_reviewer"] = False
    site["author_check_line"] = "Entries are seeded and checked by the author. There is no outside reviewer yet."
    readme, meth = br.render_docs(entries, tax, site, AS_OF)
    assert "Entries are seeded and checked by the author. There is no outside reviewer yet." in readme
    assert "until a reviewer signs an entry" not in readme
    assert "## Launch policy" in meth
    assert "maximum published tier is **E1**" in meth
    assert "No entry is promoted to E2" in meth
    assert "Software Factory entry stays **NR**" in meth
    assert "until published numbers exist and a non-author reviewer signs off" not in meth


def test_methodology_follows_out(tmp_path):
    """An explicit --out without --methodology must not write the live METHODOLOGY.md."""
    import shutil
    entries = tmp_path / "entries"
    entries.mkdir()
    shutil.copy(lib.ENTRIES_DIR / "gstack.yaml", entries / "gstack.yaml")
    live = br.METHODOLOGY.read_bytes()
    out = tmp_path / "README.md"
    rc = br.main(["--entries", str(entries), "--out", str(out), "--as-of", "2026-12-03", "--skip-validate"])
    assert rc == 0
    assert out.is_file() and (tmp_path / "METHODOLOGY.md").is_file()
    assert br.METHODOLOGY.read_bytes() == live
    rc = br.main(["--entries", str(entries), "--out", str(out), "--as-of", "2026-12-03", "--skip-validate", "--check"])
    assert rc == 0


def test_check_without_out_uses_live_paths():
    rc = br.main(["--check", "--as-of", AS_OF.isoformat()])
    assert rc == 0
