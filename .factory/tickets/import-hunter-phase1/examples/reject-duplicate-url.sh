#!/usr/bin/env bash
# A leftover second copy of a seed (same url, different slug) must fail the validator.
. "$(dirname "$0")/lib.sh"
python3 - <<'PY'
import shutil, subprocess, sys
from pathlib import Path
src, dst = Path("entries/gstack.yaml"), Path("entries/gstack-copy.yaml")
if not src.exists():
    print("gstack missing; cannot construct the reject fixture"); sys.exit(1)
text = src.read_text(encoding="utf-8").replace("slug: gstack", "slug: gstack-copy", 1)
# keep url/repo the same so the duplicate-url check fires
dst.write_text(text, encoding="utf-8")
try:
    r = subprocess.run([sys.executable, "scripts/validate.py", "--as-of", "2026-12-03", "entries"],
                       capture_output=True, text=True)
    print(r.stdout + r.stderr)
    if r.returncode == 0:
        print("validator accepted a duplicate url"); sys.exit(1)
finally:
    dst.unlink(missing_ok=True)
PY
