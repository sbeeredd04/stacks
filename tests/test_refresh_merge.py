"""refresh.py merges into repo_facts (keeps notes), writes Los Angeles dates, and never touches a take.

No network: api_get is replaced by a fake that returns canned GitHub payloads.
"""
from __future__ import annotations

import re

import pytest

import ledgerlib as lib
import refresh as rf

ENTRY = """\
# comment kept as is
schema_version: 1
slug: demo
name: Demo
repo: https://github.com/o/demo
path: {path}
repo_facts:
  stars: {{value: 10, checked: 2026-12-03, scope: {stars_scope}}}
  last_commit:
    date: '2026-11-30'
    branch: main
    checked: '2026-12-03'
    scope: {commit_scope}
    note: {note}
  archived: false
  latest_release:
    tag: v1
    date: 2026-01-01
evidence_tier: E1
{take}other: after the block
"""

SRI_TAKE = """take:
  by: sri
  verdict: daily-driver
  uses_it: true
  line: Daily driver.
"""


def make_entry(tmp_path, *, path="null", note="'Unmerged branch: feat/x.'", take=SRI_TAKE,
               stars_scope="repo", commit_scope="default-branch"):
    f = tmp_path / "demo.yaml"
    f.write_text(ENTRY.format(path=path, note=note, take=take, stars_scope=stars_scope,
                              commit_scope=commit_scope), encoding="utf-8")
    return f


def fake_api(monkeypatch, *, stars=42, committed="2026-12-05T20:00:00Z", archived=False, branch="main"):
    def api_get(base, route, token):
        if "/commits" in route:
            return [{"commit": {"committer": {"date": committed}}}]
        return {"default_branch": branch, "stargazers_count": stars, "archived": archived}
    monkeypatch.setattr(rf, "api_get", api_get)


def refresh(path, today="2026-12-08"):
    return rf.refresh_file(path, "https://api.example", None, today, False)


# (a) merge, do not replace --------------------------------------------------------------

def test_refresh_merges_and_keeps_last_commit_note_and_release(tmp_path, monkeypatch):
    f = make_entry(tmp_path)
    fake_api(monkeypatch, stars=42, committed="2026-12-05T20:00:00Z")
    assert refresh(f).startswith("updated")
    text = f.read_text(encoding="utf-8")
    facts = lib.load_yaml(f)["repo_facts"]
    assert facts["stars"] == {"value": 42, "checked": "2026-12-08", "scope": "repo"}
    assert facts["last_commit"]["date"] == "2026-12-05"
    assert facts["last_commit"]["checked"] == "2026-12-08"
    assert facts["last_commit"]["note"] == "Unmerged branch: feat/x."
    assert facts["latest_release"] == {"tag": "v1", "date": "2026-01-01"}
    assert text.startswith("# comment kept as is\n") and text.endswith("other: after the block\n")


def test_refresh_keeps_a_path_note_on_a_path_scoped_entry(tmp_path, monkeypatch):
    note = "'Latest commit of the Atom feed for path pstack, converted to America/Los_Angeles.'"
    f = make_entry(tmp_path, path="pstack", note=note, stars_scope="parent-repo", commit_scope="path")
    fake_api(monkeypatch)
    refresh(f)
    commit = lib.load_yaml(f)["repo_facts"]["last_commit"]
    assert commit["scope"] == "path" and commit["note"].startswith("Latest commit of the Atom feed for path pstack")


def test_refresh_without_a_note_keeps_the_compact_format(tmp_path, monkeypatch):
    f = make_entry(tmp_path)
    text = f.read_text(encoding="utf-8").replace("    note: 'Unmerged branch: feat/x.'\n", "")
    f.write_text(text, encoding="utf-8")
    fake_api(monkeypatch)
    refresh(f)
    out = f.read_text(encoding="utf-8")
    assert "  stars: {value: 42, checked: 2026-12-08, scope: repo}\n" in out
    assert "  last_commit: {date: 2026-12-05, branch: main, checked: 2026-12-08, scope: default-branch}\n" in out


def test_refresh_second_run_is_a_no_op(tmp_path, monkeypatch):
    f = make_entry(tmp_path)
    fake_api(monkeypatch)
    refresh(f)
    first = f.read_bytes()
    assert refresh(f).startswith("unchanged")
    assert f.read_bytes() == first


def test_render_block_keeps_odd_note_text_valid_yaml():
    old = "repo_facts:\n  stars: {value: 1, checked: 2026-12-03, scope: repo}\n" \
          "  last_commit:\n    date: '2026-11-30'\n    branch: main\n    checked: '2026-12-03'\n" \
          "    scope: default-branch\n    note: 'colon: here, and a # hash and ''quotes'''\n  archived: false\n"
    facts = {"stars": 2, "archived": False, "branch": "main", "date": "2026-12-01", "checked": "2026-12-08",
             "stars_scope": "repo", "commit_scope": "default-branch"}
    import yaml
    data = yaml.safe_load(rf.render_block(facts, old))
    assert data["repo_facts"]["last_commit"]["note"] == "colon: here, and a # hash and 'quotes'"


# (b) Los Angeles dates -------------------------------------------------------------------

def test_commit_date_is_converted_from_utc_to_los_angeles():
    assert rf.pt_date("2026-12-05T03:30:00Z") == "2026-12-04"   # 7:30 PM PST the day before
    assert rf.pt_date("2026-12-05T08:00:00Z") == "2026-12-05"   # midnight PST: same day
    assert rf.pt_date("2026-12-05T07:59:59Z") == "2026-12-04"
    assert rf.pt_date("2026-07-01T06:59:00Z") == "2026-06-30"   # PDT is UTC-7
    assert rf.pt_date("2026-12-05T10:00:00+02:00") == "2026-12-05"


def test_fetch_facts_writes_the_los_angeles_date(monkeypatch):
    fake_api(monkeypatch, committed="2026-12-05T03:30:00Z")
    facts = rf.fetch_facts("o/demo", None, "https://api.example", None, "2026-12-08")
    assert facts["date"] == "2026-12-04"


def test_default_as_of_is_today_in_los_angeles(monkeypatch):
    import datetime as dt
    real = dt.datetime

    class Late(real):
        @classmethod
        def now(cls, tz=None):
            # 2026-12-09 03:00 UTC is still Dec 8 in Los Angeles.
            return real(2026, 12, 9, 3, 0, tzinfo=dt.timezone.utc).astimezone(tz)

    monkeypatch.setattr(rf.dt, "datetime", Late)
    assert rf.today_pt() == "2026-12-08"


# (c) take guard --------------------------------------------------------------------------

def test_refresh_leaves_a_sri_take_byte_identical(tmp_path, monkeypatch):
    f = make_entry(tmp_path)
    fake_api(monkeypatch)
    refresh(f)
    assert SRI_TAKE in f.read_text(encoding="utf-8")
    take = lib.load_yaml(f)["take"]
    assert take["by"] == "sri" and take["verdict"] == "daily-driver"


def test_refresh_refuses_when_a_take_would_change(tmp_path, monkeypatch):
    f = make_entry(tmp_path)
    before = f.read_bytes()
    fake_api(monkeypatch)
    # Simulate a buggy, over-wide rewrite: the matched span runs on through the take block.
    wide = re.compile(r"^repo_facts:.*?^other: after the block\n", re.MULTILINE | re.DOTALL)
    monkeypatch.setattr(rf, "BLOCK", wide)
    monkeypatch.setattr(rf, "render_block", lambda facts, old: "repo_facts:\n  archived: false\nevidence_tier: E1\nother: after the block\n")
    with pytest.raises(rf.GuardError, match="take"):
        refresh(f)
    assert f.read_bytes() == before


def test_refresh_refuses_when_a_take_would_be_dropped_or_added(tmp_path):
    old = make_entry(tmp_path).read_text(encoding="utf-8")
    with pytest.raises(rf.GuardError, match="by: sri"):
        rf.guard_untouched(old, old.replace(SRI_TAKE, ""))
    no_take = old.replace(SRI_TAKE, "")
    with pytest.raises(rf.GuardError, match="take"):
        rf.guard_untouched(no_take, no_take + SRI_TAKE)


def test_guard_refuses_other_keys_and_a_dropped_note_but_allows_fact_changes(tmp_path):
    old = make_entry(tmp_path).read_text(encoding="utf-8")
    with pytest.raises(rf.GuardError, match="evidence_tier"):
        rf.guard_untouched(old, old.replace("evidence_tier: E1", "evidence_tier: E2"))
    with pytest.raises(rf.GuardError, match="note"):
        rf.guard_untouched(old, old.replace("    note: 'Unmerged branch: feat/x.'\n", ""))
    rf.guard_untouched(old, old.replace("value: 10", "value: 11"))


def test_cli_exits_1_and_leaves_the_file_when_the_guard_trips(tmp_path, monkeypatch, capsys):
    f = make_entry(tmp_path)
    before = f.read_bytes()
    fake_api(monkeypatch)
    monkeypatch.setattr(rf, "guard_untouched",
                        lambda old, new: (_ for _ in ()).throw(rf.GuardError("refusing to change the take (by: sri)")))
    assert rf.main([str(f), "--as-of", "2026-12-08"]) == 1
    assert "refusing to change the take" in capsys.readouterr().err
    assert f.read_bytes() == before
