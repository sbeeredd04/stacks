# Shared exclusive lock for check.sh and sync_entries.sh. Source after ROOT is set.
# Override the path with LEDGER_LOCK, the wait in seconds with LEDGER_LOCK_TIMEOUT
# (default 120). When the wait runs out the script stops with exit code 75 and a
# message that names the lock and, when it can tell, the processes that have it open.
# Nested callers that inherit LEDGER_LOCK_HELD skip the acquire so
# a check.sh started from sync_entries.sh, or from a frozen example under pytest
# under check.sh, does not deadlock.
#
# Who holds the lock: a small helper process (scripts/ledger_lock_holder.py), not the
# script's shell. The helper opens the lock file close-on-exec and asks the kernel to
# send it SIGTERM when its parent (the script) exits (PR_SET_PDEATHSIG). A background
# job started by the script, such as a watcher loop, never inherits the lock and cannot
# keep it after the script is gone.
if [ -z "${LEDGER_LOCK_HELD:-}" ]; then
  : "${ROOT:?ledger_lock.sh requires ROOT}"
  LEDGER_LOCK="${LEDGER_LOCK:-$ROOT/.factory/ledger.lock}"
  LEDGER_LOCK_TIMEOUT="${LEDGER_LOCK_TIMEOUT:-120}"
  mkdir -p "$(dirname "$LEDGER_LOCK")"
  _ledger_py="${PYTHON:-python3}"
  command -v "$_ledger_py" >/dev/null 2>&1 || _ledger_py=python3

  _ledger_fifo="$(mktemp -u "${TMPDIR:-/tmp}/ledger-lock-ready.XXXXXX")"
  mkfifo "$_ledger_fifo"
  "$_ledger_py" "$ROOT/scripts/ledger_lock_holder.py" "$LEDGER_LOCK" "$LEDGER_LOCK_TIMEOUT" "$$" \
    > "$_ledger_fifo" 2>/dev/null &
  _ledger_helper=$!
  exec {_ledger_ready_fd}< "$_ledger_fifo"
  rm -f "$_ledger_fifo"

  _ledger_status=""
  _ledger_read_wait="$(awk -v t="$LEDGER_LOCK_TIMEOUT" 'BEGIN { printf "%d", t + 10 }')"
  if ! IFS= read -r -t "$_ledger_read_wait" _ledger_status <&"$_ledger_ready_fd"; then
    _ledger_status="no-answer"
  fi
  exec {_ledger_ready_fd}<&-

  if [ "$_ledger_status" != "locked" ]; then
    kill "$_ledger_helper" 2>/dev/null || true
    _ledger_holders=""
    if command -v fuser >/dev/null 2>&1; then
      _ledger_holders="$(fuser "$LEDGER_LOCK" 2>/dev/null | tr -s ' ' | sed 's/^ //')"
    fi
    echo "ledger lock: could not acquire $LEDGER_LOCK within ${LEDGER_LOCK_TIMEOUT}s (status: ${_ledger_status})." >&2
    if [ -n "$_ledger_holders" ]; then
      echo "ledger lock: process(es) with the file open: ${_ledger_holders}. Check with: ps -o pid,etime,cmd -p ${_ledger_holders// /,}" >&2
    fi
    echo "ledger lock: wait longer with LEDGER_LOCK_TIMEOUT=<seconds>, or use another lock file with LEDGER_LOCK=<path>." >&2
    exit 75
  fi
  export LEDGER_LOCK_HELD=1
  export LEDGER_LOCK
  unset _ledger_status _ledger_holders _ledger_py _ledger_fifo _ledger_read_wait _ledger_helper
fi
