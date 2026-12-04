"""Sync scripts must not drop Sri's takes, data/picks.yaml, or skills/."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def _run(args, cwd=None, env=None, check=True):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    merged.setdefault("PATH", os.environ.get("PATH", ""))
    result = subprocess.run(args, cwd=cwd or ROOT, capture_output=True, text=True, env=merged)
    if check and result.returncode != 0:
        raise AssertionError(result.stdout + result.stderr)
    return result


def test_sync_entries_preserves_sri_take_and_does_not_touch_picks_or_skills(tmp_path):
    src = tmp_path / "src"
    dest = tmp_path / "dest"
    src.mkdir(); dest.mkdir()
    sample = next((ROOT / "entries").glob("superpowers.yaml"))
    shutil.copy(sample, src / "superpowers.yaml")
    shutil.copy(sample, dest / "superpowers.yaml")
    # Dest has Sri's take; source has it stripped.
    dest_text = (dest / "superpowers.yaml").read_text(encoding="utf-8")
    assert "take:" in dest_text and "by: sri" in dest_text
    src_entry = yaml.safe_load((src / "superpowers.yaml").read_text(encoding="utf-8"))
    src_entry.pop("take", None)
    (src / "superpowers.yaml").write_text(yaml.safe_dump(src_entry, sort_keys=False), encoding="utf-8")
    picks_before = (ROOT / "data" / "picks.yaml").read_bytes()
    skill_before = {p: p.read_bytes() for p in (ROOT / "skills").rglob("*") if p.is_file()}
    result = _run(
        ["bash", str(SCRIPTS / "sync_entries.sh"),
         "--source", str(src), "--dest", str(dest),
         "--no-commit", "--no-refresh", "--skip-gate"],
        env={"AS_OF": "2026-12-03", "LEDGER_TODAY": "2026-12-03"},
    )
    assert "preserved take.by=sri on superpowers" in result.stdout
    dest_after = yaml.safe_load((dest / "superpowers.yaml").read_text(encoding="utf-8"))
    assert dest_after.get("take", {}).get("by") == "sri"
    assert dest_after["take"].get("verdict") == "skip"
    assert (ROOT / "data" / "picks.yaml").read_bytes() == picks_before
    for path, body in skill_before.items():
        assert path.read_bytes() == body


def test_sync_from_spec_keeps_launch_policy_and_does_not_touch_takes_or_skills(tmp_path):
    spec = ROOT.parent / "spec"
    if not spec.is_dir():
        return  # only meaningful in the Stacks Ledger working folder
    # Copy current taxonomy, strip the launch_policy block, then port it back.
    tax = tmp_path / "taxonomy.yaml"
    text = (ROOT / "data" / "taxonomy.yaml").read_text(encoding="utf-8")
    text = text.split("# --- launch_policy")[0]
    tax.write_text(text, encoding="utf-8")
    _run(["python3", str(SCRIPTS / "port_launch_policy.py"), "--spec", str(spec), "--taxonomy", str(tax)])
    data = yaml.safe_load(tax.read_text(encoding="utf-8"))
    policy = data["launch_policy"]
    assert policy["max_tier"] == "E1"
    assert policy["outside_reviewer"] is False
    assert any("E1" in b and "E2" in b for b in policy["bullets"])
    assert any("NR" in b and "Software Factory" in b for b in policy["bullets"])


def test_sync_from_spec_script_protects_takes_and_skills():
    script = (SCRIPTS / "sync_from_spec.sh").read_text(encoding="utf-8")
    assert "port_launch_policy.py" in script
    assert "data/picks.yaml" in script and "skills" in script
    assert "entries" in script
    # It may copy taxonomy/schema/tools, but must not copy into entries/, picks, or skills/.
    for line in script.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") or "port_launch_policy" in stripped:
            continue
        if stripped.startswith("cp ") and any(dest in stripped for dest in ("entries/", "data/picks.yaml", "skills/")):
            raise AssertionError(f"sync_from_spec.sh would write a protected path: {stripped}")
