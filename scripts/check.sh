#!/usr/bin/env bash
# The one gate: self-test, tests, validator, README and skill index freshness, link syntax. Exit 1 on the first failure.
#   bash scripts/check.sh            # also checks live links (network)
#   bash scripts/check.sh --offline  # no network
# LEDGER_CHECK_SKIP_PYTEST=1 skips pytest (used by the frozen examples, which pytest itself runs).
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
# Serialize with sync_entries.sh via flock in scripts/ledger_lock.sh.
# Nested check.sh (LEDGER_LOCK_HELD) is a no-op.
. "$ROOT/scripts/ledger_lock.sh"
PY="${PYTHON:-python3}"
AS_OF="${AS_OF:-$($PY - <<'PYEOF'
import sys; sys.path.insert(0, "scripts")
import build_readme as b, ledgerlib as l
print(b.default_as_of([e for _, e in l.load_entries()]))
PYEOF
)}"
step() { echo "== $*"; }
step "selftest";  $PY scripts/selftest.py
if [ "${LEDGER_CHECK_SKIP_PYTEST:-0}" != 1 ]; then step "pytest"; $PY -m pytest -q; fi
step "validate entries (as of $AS_OF)"; $PY scripts/validate.py --as-of "$AS_OF" entries
step "README is current"; $PY scripts/build_readme.py --check
step "skill index is current"; $PY scripts/build_skill_index.py --check
step "picks leak guard"; $PY scripts/check_picks_leak.py
if [ "${1:-}" = "--offline" ]; then step "link syntax"; $PY scripts/check_links.py --offline
else step "links (online)"; $PY scripts/check_links.py; fi
echo "check.sh: all green"
