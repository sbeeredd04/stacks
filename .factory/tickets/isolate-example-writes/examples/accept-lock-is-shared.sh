#!/usr/bin/env bash
# check.sh and sync_entries.sh share a flock, nest without deadlock, and refuse a held lock.
. "$(dirname "$0")/lib.sh"
need scripts/check.sh
need scripts/sync_entries.sh
for script in scripts/check.sh scripts/sync_entries.sh; do
  grep -q 'LEDGER_LOCK' "$script" || { echo "$script does not mention LEDGER_LOCK"; exit 1; }
  grep -q 'flock' "$script" || { echo "$script does not call flock"; exit 1; }
done
LOCK="$TMP/ledger.lock"
: > "$LOCK"
exec 200>"$LOCK"
flock 200 || { echo "could not hold the test lock"; exit 1; }
# Drop an inherited LEDGER_LOCK_HELD (set when this runs under check.sh) so the
# child actually tries this lock. pytest is already skipped via lib.sh.
out="$(env -u LEDGER_LOCK_HELD LEDGER_LOCK="$LOCK" LEDGER_LOCK_TIMEOUT=1 bash scripts/check.sh --offline 2>&1)" && {
  echo "check.sh ran while the lock was held: $out"
  exit 1
}
echo "$out" | grep -qi 'lock' || { echo "check.sh failed but did not mention the lock: $out"; exit 1; }
helper=""
for p in scripts/ledger_lock.sh scripts/lib_lock.sh; do
  [ -f "$p" ] && helper="$p" && break
done
[ -n "$helper" ] || { echo "no lock helper script"; exit 1; }
LEDGER_LOCK="$LOCK" LEDGER_LOCK_HELD=1 LEDGER_LOCK_TIMEOUT=1 bash -c "
  set -euo pipefail
  ROOT=\"$ROOT\"
  . \"\$ROOT/$helper\"
  echo nested-ok
" || { echo "nested lock acquire failed"; exit 1; }
exit 0
