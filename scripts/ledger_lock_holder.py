#!/usr/bin/env python3
"""Hold the ledger lock for the script that started this helper.

Started by scripts/ledger_lock.sh. Arguments: <lock path> <timeout seconds> <parent pid>.
Prints one line on stdout: "locked" once the exclusive flock is held, or "timeout" if the
wait ran out (exit 4). Then it waits until it is killed.

The lock file is opened close-on-exec, and the helper asks the kernel to send it SIGTERM
when its parent (the script) exits (PR_SET_PDEATHSIG). Background jobs started by the
script therefore never inherit the lock, and the lock is released when the script ends.
"""
from __future__ import annotations

import ctypes
import fcntl
import os
import signal
import sys
import time

PR_SET_PDEATHSIG = 1


def say(word: str) -> None:
    sys.stdout.write(word + "\n")
    sys.stdout.flush()


def main() -> int:
    path, timeout, parent = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    libc = ctypes.CDLL(None, use_errno=True)
    libc.prctl(PR_SET_PDEATHSIG, signal.SIGTERM)
    if os.getppid() != parent:  # the script already exited
        return 3
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o644)
    deadline = time.monotonic() + timeout
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            if time.monotonic() >= deadline:
                say("timeout")
                return 4
            time.sleep(0.2)
    say("locked")
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    signal.signal(signal.SIGINT, lambda *_: sys.exit(0))
    while True:
        signal.pause()


if __name__ == "__main__":
    sys.exit(main())
