"""The program that hears, in a process of its own, started when it is needed.

What goes through its pipes is described in ``helper/README.md``.
"""

import asyncio
import os
import subprocess
import sys
import threading
from collections.abc import Iterable
from pathlib import Path

from kohakuterrarium.utils.logging import get_logger

from kt_tinyasr.program import program

logger = get_logger(__name__)

# Its memory is given back when nobody spoke for so long.
IDLE_S = 300.0
# Ten minutes of sound take a slow processor far less.
_LIMIT_S = 600.0
# More threads than cores wait for each other, and more than four gain little.
_THREADS = min(4, max(1, (os.cpu_count() or 2) // 2))


class PipeError(Exception):
    """The program did not start, ended by itself, or told what went wrong."""


class Pipe:
    """One process for this KT. It ends with KT, also when that is killed: its input ends then."""

    def __init__(self, idle_s: float = IDLE_S, limit_s: float = _LIMIT_S) -> None:
        self._process: subprocess.Popen | None = None
        self._given: tuple[Path, ...] = ()
        self._idle_s, self._limit_s = idle_s, limit_s
        self._ending: threading.Timer | None = None
        # One recording at a time; asked from threads.
        self._turn = threading.Lock()

    @property
    def pid(self) -> int | None:
        """The id of the process, None while there is none."""
        return self._process.pid if self._process else None

    async def hear(
        self,
        sound: bytes,
        model: Path,
        language: str,
        words: Iterable[str],
        *,
        vad: Path,
        lid: Path,
    ) -> str:
        """What is said in ``sound``: 16 kHz, one channel, 32 bit, -1 to 1."""
        fields = [str(model), language, *words]
        said = await asyncio.to_thread(self._ask, "hear", fields, sound, vad, lid)
        return said[0]

    async def detect(self, sound: bytes, candidates: Iterable[str], *, vad: Path, lid: Path) -> str:
        """Which of ``candidates`` is spoken, empty when nobody speaks."""
        fields = list(candidates)
        said = await asyncio.to_thread(self._ask, "detect", fields, sound, vad, lid)
        return said[0]

    def _ask(self, what: str, fields: list[str], sound: bytes, vad: Path, lid: Path) -> list[str]:
        head = "\t".join([what, str(len(sound) // 4), *map(_flat, fields)]) + "\n"
        with self._turn:
            self._stay()
            try:
                process = self._running(vad, lid)
                hangs = threading.Timer(self._limit_s, process.kill)
                hangs.daemon = True
                hangs.start()
                try:
                    process.stdin.write(head.encode("utf-8") + sound)
                    process.stdin.flush()
                    line = process.stdout.readline()
                finally:
                    hangs.cancel()
            except OSError as exc:
                self._end()
                raise PipeError(f"the program did not start: {exc}") from exc
            if not line.endswith(b"\n"):
                raise PipeError(f"the program ended by itself (code {self._end()})")
            self._leave_later()
        kind, *said = line.decode("utf-8", "replace").rstrip("\r\n").split("\t")
        if kind == "error" or not said:
            raise PipeError(said[0][:300] if said else "the program said nothing")
        return said

    def _running(self, *files: Path) -> subprocess.Popen:
        there = self._process
        if there is not None and there.poll() is None and self._given == files:
            return there
        self._end()
        file = program()
        if file is None:
            raise FileNotFoundError("there is none for this kind of computer")
        logger.info("TinyASR starts")
        vad, lid = files
        self._process = subprocess.Popen(
            [str(file), "--vad", str(vad), "--lid", str(lid), "--threads", str(_THREADS)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        self._given = files
        return self._process

    def _stay(self) -> None:
        if self._ending is not None:
            self._ending.cancel()
            self._ending = None

    def _leave_later(self) -> None:
        self._ending = threading.Timer(self._idle_s, self.end)
        self._ending.daemon = True
        self._ending.start()

    def end(self) -> None:
        """Give the memory back, unless somebody speaks right now."""
        if self._turn.acquire(blocking=False):
            try:
                self._stay()
                self._end()
            finally:
                self._turn.release()

    def _end(self) -> int | None:
        process, self._process = self._process, None
        if process is None:
            return None
        for pipe in (process.stdin, process.stdout):
            try:
                pipe.close()
            except OSError:
                # What was not written yet has no reader any more.
                pass
        try:
            return process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            return process.wait()


def _flat(field: str) -> str:
    """A field without what would end it."""
    return field.replace("\t", " ").replace("\n", " ").replace("\r", " ")


PIPE = Pipe()

__all__ = ["PIPE", "Pipe", "PipeError"]
