"""The program that hears and its process. No model is needed: what is asked for is not there."""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from kt_tinyasr.pipe import Pipe, PipeError
from kt_tinyasr.program import program

pytestmark = pytest.mark.skipif(program() is None, reason="no program for this system")
SOUND = bytes(4 * 16_000)
# Starts the program, tells its id, and is in the middle of a recording when it is killed.
_ASKS = """
import subprocess, sys, time
child = subprocess.Popen([sys.argv[1], "--vad", "none", "--lid", "none"], stdin=subprocess.PIPE)
child.stdin.write(b"hear\\t16000\\tnone.tzf\\ten\\n" + bytes(100)); child.stdin.flush()
print(child.pid, flush=True); time.sleep(60)
"""


def _runs(pid: int) -> bool:
    if os.name != "nt":
        # One that ended stays listed, as "Z", until who started it asks for its end.
        said = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True)
        return bool(said.stdout.strip()) and not said.stdout.strip().startswith("Z")
    said = subprocess.run(
        ["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True
    ).stdout
    return str(pid) in said


def _gone(pid: int) -> None:
    until = time.monotonic() + 10
    while _runs(pid) and time.monotonic() < until:
        time.sleep(0.05)
    assert not _runs(pid)


async def test_a_failure_is_told_and_the_next_recording_is_heard(tmp_path):
    """Faults: a recording whose model is missing leaves its samples in the pipe, so that every
    later answer is wrong; a name with a tab becomes two; a program that crashed is not replaced."""
    pipe, files = Pipe(), {"vad": tmp_path / "vad", "lid": tmp_path / "lid"}
    try:
        for name in ("one.tzf", "zwei-ü.tzf"):
            with pytest.raises(PipeError, match=name):
                await pipe.hear(SOUND, tmp_path / name, "en", ["a\tb", "c\nd"], **files)
        with pytest.raises(PipeError, match="lid"):
            await pipe.detect(SOUND, ["en", "de"], **files)
        first = pipe.pid
        os.kill(first, signal.SIGTERM)
        _gone(first)
        with pytest.raises(PipeError, match="one.tzf"):
            await pipe.hear(SOUND, tmp_path / "one.tzf", "en", [], **files)
        assert pipe.pid != first
    finally:
        pipe.end()


async def test_nobody_speaks_for_long_and_the_program_ends(tmp_path):
    """Fault: the memory is never given back."""
    pipe = Pipe(idle_s=0.05)
    with pytest.raises(PipeError):
        await pipe.hear(SOUND, tmp_path / "x", "en", [], vad=tmp_path, lid=tmp_path)
    until = time.monotonic() + 10
    while pipe.pid and time.monotonic() < until:
        time.sleep(0.02)
    assert pipe.pid is None


def test_the_program_ends_with_who_started_it(tmp_path):
    """Fault: a KT that was killed leaves the program running."""
    script = tmp_path / "asks.py"
    script.write_text(_ASKS, "utf-8")
    asks = subprocess.Popen(
        [sys.executable, str(script), str(Path(program()))], stdout=subprocess.PIPE, text=True
    )
    pid = int(asks.stdout.readline())
    assert _runs(pid)
    asks.kill()
    asks.wait()
    _gone(pid)
