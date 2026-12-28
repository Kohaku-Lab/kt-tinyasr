"""The models as files of a fixed version, listed by ``scripts/catalogue.py``."""

import json
import os
from dataclasses import dataclass
from pathlib import Path

_KEPT = json.loads(Path(__file__).with_name("catalogue.json").read_text("utf-8"))
_HOST = "https://huggingface.co"
LICENCE = "GPL-3.0-or-later"
PAGE = f"{_HOST}/{_KEPT['repo']}"


@dataclass(frozen=True)
class File:
    """One file, packed with gzip at Hugging Face; ``size`` and ``sha256`` are of the packed one."""

    file: str
    size: int
    sha256: str

    @property
    def url(self) -> str:
        # The variable by which every program of Hugging Face takes a mirror.
        host = (os.environ.get("HF_ENDPOINT") or _HOST).rstrip("/")
        where = f"{_KEPT['repo']}/resolve/{_KEPT['revision']}/models"
        return f"{host}/{where}/{self.file}.gz"


@dataclass(frozen=True)
class Model(File):
    """A recognizer; ``languages`` are the codes it is asked with."""

    id: str = ""
    languages: tuple[str, ...] = ()


MODELS = tuple(Model(**{**one, "languages": tuple(one["languages"])}) for one in _KEPT["models"])
BY_ID = {model.id: model for model in MODELS}
# What every recognizer needs: which part is speech, and in which language it is.
VAD, LID = (File(**_KEPT["parts"][name]) for name in ("vad", "lid"))
PARTS = (VAD, LID)

__all__ = ["BY_ID", "LICENCE", "LID", "MODELS", "PAGE", "PARTS", "VAD", "File", "Model"]
