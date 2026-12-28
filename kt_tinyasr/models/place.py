"""The models of this computer: which are there, fetching and deleting them."""

import asyncio
import gzip
import shutil
import threading
from dataclasses import dataclass
from pathlib import Path

from kohakuterrarium.utils.config_dir import config_path
from kohakuterrarium.utils.fetching.files import continue_file
from kohakuterrarium.utils.fetching.once import Report, SetUp
from kohakuterrarium.utils.file.atomic import replace_file

from kt_tinyasr.models.catalog import BY_ID, MODELS, PARTS, File, Model

READY, FETCHING, ABSENT = "ready", "fetching", "absent"


@dataclass(frozen=True)
class State:
    """What the page shows of one model; ``done`` of ``size`` bytes are there."""

    model: Model
    status: str
    size: int
    done: int = 0
    fault: str = ""


class ModelPlace:
    """What was fetched; one for the process. Its methods read the disk and may block."""

    def __init__(self) -> None:
        self._works: dict[str, SetUp] = {}
        # Two models that are fetched at once need the same parts.
        self._parts = SetUp()

    @property
    def folder(self) -> Path:
        return config_path() / "voice" / "tinyasr"

    def file(self, one: File) -> Path:
        """Where ``one`` lies unpacked; its name changes with its content."""
        name = Path(one.file)
        return self.folder / f"{name.stem}-{one.sha256[:8]}{name.suffix}"

    def has(self, model: Model) -> bool:
        return all(self.file(one).is_file() for one in (model, *PARTS))

    def there(self) -> list[Model]:
        """The models that can hear now, in the order of the catalogue."""
        return [model for model in MODELS if self.has(model)]

    def state(self, model: Model) -> State:
        work = self._works.get(model.id)
        if self.has(model):
            return State(model, READY, model.size, model.size)
        wanted = [one for one in (model, *PARTS) if not self.file(one).is_file()]
        size = sum(one.size for one in wanted)
        done = sum(self._arrived(one) for one in wanted)
        if work is not None and work.running:
            return State(model, FETCHING, size, done)
        return State(model, ABSENT, size, done, work.fault if work else "")

    async def fetch(self, name: str) -> None:
        """Fetch a model and what it needs; one that broke off goes on."""
        model = BY_ID[name]

        async def parts(_note: Report) -> None:
            for one in PARTS:
                await self._fetch(one)

        async def work(note: Report) -> None:
            await self._parts.run(parts, note)
            await self._fetch(model)

        await self._works.setdefault(name, SetUp()).run(work, lambda stage: None)

    def stop(self, name: str) -> None:
        """Break off a download; what is there stays for the next time."""
        if work := self._works.get(name):
            work.stop()
        if not any(one.running for id_, one in self._works.items() if id_ != name):
            self._parts.stop()

    def remove(self, name: str) -> None:
        """Delete a model, and with the last one what all of them need."""
        self.stop(name)
        self._works.pop(name, None)
        self._delete(BY_ID[name])
        if not self.there():
            for one in PARTS:
                self._delete(one)

    async def _fetch(self, one: File) -> None:
        if self.file(one).is_file():
            return
        packed = self._packed(one)
        await asyncio.to_thread(packed.parent.mkdir, parents=True, exist_ok=True)
        if not packed.is_file():
            await continue_file(one.url, packed, one.sha256)
        await asyncio.to_thread(self._unpack, one, packed)

    def _unpack(self, one: File, packed: Path) -> None:
        target = self.file(one)
        half = target.with_name(f"{target.name}.{threading.get_ident()}.new")
        with gzip.open(packed) as source, half.open("wb") as made:
            shutil.copyfileobj(source, made, 1 << 20)
        replace_file(half, target)
        packed.unlink(missing_ok=True)
        for old in self.folder.glob(f"{Path(one.file).stem}-????????{target.suffix}"):
            if old != target:
                old.unlink(missing_ok=True)

    def _packed(self, one: File) -> Path:
        return self.folder / f"{self.file(one).name}.gz"

    def _arrived(self, one: File) -> int:
        packed = self._packed(one)
        for file in (packed, packed.with_name(f"{packed.name}.part")):
            try:
                return file.stat().st_size
            except FileNotFoundError:
                continue
        return 0

    def _delete(self, one: File) -> None:
        for file in self.folder.glob(f"{self.file(one).name}*"):
            file.unlink(missing_ok=True)


PLACE = ModelPlace()

__all__ = ["ABSENT", "FETCHING", "PLACE", "READY", "ModelPlace", "State"]
