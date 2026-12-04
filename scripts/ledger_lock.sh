# Shared exclusive lock for check.sh and sync_entries.sh. Source after ROOT is set.
# Override the path with LEDGER_LOCK, the wait in seconds with LEDGER_LOCK_TIMEOUT
# (default 600). Nested callers that inherit LEDGER_LOCK_HELD skip the acquire so
# a check.sh started from sync_entries.sh, or from a frozen example under pytest
# under check.sh, does not deadlock.
if [ -z "${LEDGER_LOCK_HELD:-}" ]; then
  : "${ROOT:?ledger_lock.sh requires ROOT}"
  LEDGER_LOCK="${LEDGER_LOCK:-$ROOT/.factory/ledger.lock}"
  mkdir -p "$(dirname "$LEDGER_LOCK")"
  exec 200>"$LEDGER_LOCK"
  if ! flock -w "${LEDGER_LOCK_TIMEOUT:-600}" 200; then
    echo "ledger lock: could not acquire $LEDGER_LOCK within ${LEDGER_LOCK_TIMEOUT:-600}s" >&2
    exit 1
  fi
  export LEDGER_LOCK_HELD=1
  export LEDGER_LOCK
fi
