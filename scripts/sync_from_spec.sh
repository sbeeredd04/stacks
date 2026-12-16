#!/usr/bin/env bash
# Copy Product's locked spec into this repo and re-apply the three LOCAL edits to the vendored
# validator and self-test. Only meaningful inside the Stacks Ledger working folder, where ../spec
# exists. CI does not use it. Run from anywhere: bash scripts/sync_from_spec.sh
set -euo pipefail
cd "$(dirname "$0")/.."
SPEC="${SPEC:-../spec}"
cp "$SPEC/entry.schema.json" schema/entry.schema.json
cp "$SPEC/taxonomy.yaml" data/taxonomy.yaml
mkdir -p tests/fixtures
cp "$SPEC/tools/fixtures/"*.yaml tests/fixtures/
cp "$SPEC/tools/validate_entries.py" scripts/validate.py
cp "$SPEC/tools/selftest.py" scripts/selftest.py
python3 - <<'PY'
import re
from pathlib import Path

p = Path("scripts/validate.py"); s = p.read_text()
head = ('"""VENDORED from the Stacks Ledger spec (Product, locked): spec/tools/validate_entries.py.\n'
        "Local edits, marked LOCAL: schema path, a duplicate repo/url check, a main() guard.\n"
        'Re-sync with scripts/sync_from_spec.sh; do not edit the locked rules here.\n\n')
i = s.find('"""Validate')
assert i >= 0, "validator header changed upstream; update the sync script"
s = s[:i] + head + s[i + 3:]
s = s.replace("python3 tools/validate_entries.py", "python3 scripts/validate.py", 1)
a = 'SPEC = pathlib.Path(__file__).resolve().parent.parent\nSCHEMA = json.loads((SPEC / "entry.schema.json").read_text())'
assert a in s, "schema path line changed upstream"
s = s.replace(a, 'ROOT = pathlib.Path(__file__).resolve().parent.parent\nSCHEMA = json.loads((ROOT / "schema" / "entry.schema.json").read_text())  # LOCAL: synced copy')
b = "    E = W = 0; slugs = {}; names = {}"
assert b in s, "main loop changed upstream"
s = s.replace(b, b + "; repos = {}  # LOCAL: repos", 1)
c = "    for s, fs in slugs.items():"
assert c in s, "duplicate slug loop changed upstream"
local = '''    # LOCAL: two entries for the same repo (or the same url when there is no repo) are one stack listed twice.
    for f in files:
        try:
            d = yaml.safe_load(f.read_text())
            link = d.get("repo") or d.get("url")
            if not link: continue
            key = link.strip().lower().rstrip("/")
            key = key[:-4] if key.endswith(".git") else key
            key = key.rstrip("/") + (f"#{d['path']}" if d.get("path") else "")
            if key in repos:
                print("ERROR duplicate repo", link, f.name, repos[key]); E += 1
            repos.setdefault(key, f.name)
        except Exception: pass
'''
s = s.replace(c, local + c, 1)
s = re.sub(r"\nmain\(\)\s*$", '\nif __name__ == "__main__":\n    main()\n', s)
p.write_text(s)

p = Path("scripts/selftest.py"); s = p.read_text()
assert 'FIX = HERE / "fixtures"' in s, "selftest fixture path changed upstream"
s = s.replace('FIX = HERE / "fixtures"', 'FIX = HERE.parent / "tests" / "fixtures"  # LOCAL: fixtures live under tests/')
s = s.replace("validate_entries.py", "validate.py")
s = '# VENDORED from the Stacks Ledger spec (Product, locked): spec/tools/selftest.py. LOCAL: paths only.\n' + s
p.write_text(s)
PY
echo "synced from $SPEC and re-applied local edits"

# LOCAL: selftest may only validate placeholder-*.yaml (other fixtures in that folder are not entries).
python3 - <<'PY'
from pathlib import Path
p = Path("scripts/selftest.py")
s = p.read_text()
old = "rc, out = run(FIX); assert rc == 0, out"
new = """# LOCAL: only placeholder-*.yaml are entry fixtures; other YAML in this folder is not.
import tempfile as _tmp
with _tmp.TemporaryDirectory() as _t:
    _td = pathlib.Path(_t)
    for _f in sorted(FIX.glob("placeholder-*.yaml")):
        (_td / _f.name).write_bytes(_f.read_bytes())
    rc, out = run(_td); assert rc == 0, out"""
if old in s:
    p.write_text(s.replace(old, new, 1))
PY

# Re-apply launch_policy from rubric.md § 6 so the taxonomy copy cannot drop it.
python3 scripts/port_launch_policy.py --spec "$SPEC" --taxonomy data/taxonomy.yaml

# LOCAL: re-apply taxonomy v2 (topics) after the locked spec files are copied.
python3 scripts/port_taxonomy_v2.py

# This script must never modify entries/, data/picks.yaml, or skills/.
python3 - <<'GUARD'
import subprocess, sys
protected = ["entries", "data/picks.yaml", "skills"]
diff = subprocess.run(["git", "diff", "--name-only", "--"] + protected, capture_output=True, text=True)
changed = [line for line in diff.stdout.splitlines() if line]
if changed:
    print("sync_from_spec: refused to leave changes in protected paths: " + ", ".join(changed), file=sys.stderr)
    sys.exit(1)
print("ok: sync_from_spec did not touch entries/, data/picks.yaml, or skills/")
GUARD
