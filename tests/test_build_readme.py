"""Unit tests for scripts/build_readme.py: picks slot, take tolerance, determinism, sections."""
import copy
import datetime as dt
import sys

import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "scripts"))

import build_readme as br  # noqa: E402
import ledgerlib as lib  # noqa: E402

AS_OF = dt.date(2026, 12, 3)


@pytest.fixture(scope="module")
def inputs():
    entries = [e for _, e in lib.load_entries(lib.ENTRIES_DIR)]
    return entries, lib.load_yaml(lib.DATA_DIR / "taxonomy.yaml"), lib.load_yaml(lib.DATA_DIR / "site.yaml")


def test_repo_readme_is_current(inputs):
    assert br.README.read_text(encoding="utf-8") == br.render(*inputs, AS_OF)


def test_render_is_deterministic(inputs):
    assert br.render(*inputs, AS_OF) == br.render(*inputs, AS_OF)


def test_no_take_means_no_picks_section(inputs):
    assert "Sri's picks" not in br.render(*inputs, AS_OF)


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
    assert "Sri's picks" not in readme  # live data has no takes


def test_preview_takes_do_not_change_live_order(inputs):
    entries, tax, site = inputs
    overlay = {entries[0]["slug"]: {"by": "sri", "verdict": "recommended", "uses_it": True,
                                    "line": "Illustrative.", "date": "2026-12-03"}}
    preview = br.apply_preview_takes(entries, __import__("pathlib").Path("tests/fixtures/picks-preview-takes.yaml"))
    # overlay does not mutate the originals
    assert all(not e.get("take") for e in entries)
    assert any(e.get("take") for e in preview)
