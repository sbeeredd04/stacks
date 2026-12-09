"""scripts/ledger_lock.sh: bounded wait with a clear error, and no lock inherited by background jobs."""
from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCK_SH = ROOT / "scripts" / "ledger_lock.sh"


def env_for(lock: Path, **extra: str) -> dict[str, str]:
    env = os.environ.copy()
    env.pop("LEDGER_LOCK_HELD", None)
    env["LEDGER_LOCK"] = str(lock)
    env.update(extra)
    return env


def source_lock(lock: Path, body: str = "echo acquired", **extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", "-c", f'ROOT="{ROOT}"; . "{LOCK_SH}"; {body}'],
        capture_output=True, text=True, env=env_for(lock, **extra), timeout=60,
    )


def lock_is_free(lock: Path) -> bool:
    return subprocess.run(["flock", "-n", str(lock), "-c", "true"]).returncode == 0


def helpers() -> list[str]:
    out = subprocess.run(["ps", "-eo", "pid,cmd"], capture_output=True, text=True).stdout
    return [line for line in out.splitlines() if "ledger_lock_holder.py" in line and "ps -eo" not in line]


def test_acquires_and_releases_when_the_script_exits(tmp_path):
    lock = tmp_path / "ledger.lock"
    result = source_lock(lock)
    assert result.returncode == 0, result.stderr
    assert "acquired" in result.stdout
    time.sleep(0.3)
    assert lock_is_free(lock)


def test_default_timeout_is_120_seconds():
    text = LOCK_SH.read_text(encoding="utf-8")
    assert 'LEDGER_LOCK_TIMEOUT:-120' in text
    assert "600" not in text


def test_times_out_with_a_clear_error_and_exit_75(tmp_path):
    lock = tmp_path / "ledger.lock"
    holder = subprocess.Popen(["flock", str(lock), "-c", "sleep 20"])
    try:
        time.sleep(0.5)
        start = time.monotonic()
        result = source_lock(lock, LEDGER_LOCK_TIMEOUT="2")
        elapsed = time.monotonic() - start
        assert result.returncode == 75
        assert "could not acquire" in result.stderr and "within 2s" in result.stderr
        assert "LEDGER_LOCK_TIMEOUT" in result.stderr
        assert "acquired" not in result.stdout
        assert elapsed < 15, elapsed
    finally:
        holder.kill()
        holder.wait()


def test_nested_caller_does_not_wait_on_itself(tmp_path):
    lock = tmp_path / "ledger.lock"
    body = f'bash -c \'ROOT="{ROOT}"; . "{LOCK_SH}"; echo nested-ok\''
    result = source_lock(lock, body)
    assert result.returncode == 0, result.stderr
    assert "nested-ok" in result.stdout


def test_background_job_does_not_inherit_the_lock(tmp_path):
    lock = tmp_path / "ledger.lock"
    pidfile = tmp_path / "bg.pid"
    # Start a watcher-style loop in the background, then let the script exit.
    body = f'( while true; do sleep 1; done ) >/dev/null 2>&1 & echo $! > "{pidfile}"'
    result = source_lock(lock, body)
    assert result.returncode == 0, result.stderr
    bg = int(pidfile.read_text().strip())
    try:
        time.sleep(0.5)
        fds = list(Path(f"/proc/{bg}/fd").iterdir())
        targets = []
        for fd in fds:
            try:
                targets.append(os.readlink(fd))
            except OSError:
                pass
        assert str(lock) not in targets
        assert lock_is_free(lock), "background job kept the lock after the script exited"
    finally:
        os.kill(bg, 9)


def test_lock_is_released_when_the_script_is_killed(tmp_path):
    lock = tmp_path / "ledger.lock"
    proc = subprocess.Popen(
        ["bash", "-c", f'ROOT="{ROOT}"; . "{LOCK_SH}"; echo acquired; sleep 30'],
        stdout=subprocess.PIPE, text=True, env=env_for(lock),
    )
    try:
        assert proc.stdout.readline().strip() == "acquired"
        assert not lock_is_free(lock)
        proc.kill()
        proc.wait()
        for _ in range(30):
            if lock_is_free(lock):
                break
            time.sleep(0.1)
        assert lock_is_free(lock)
    finally:
        if proc.poll() is None:
            proc.kill()


def test_no_helper_is_left_behind(tmp_path):
    lock = tmp_path / "ledger.lock"
    before = set(helpers())
    assert source_lock(lock).returncode == 0
    time.sleep(0.5)
    assert set(helpers()) <= before
