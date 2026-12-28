"""Where the program that hears is for this system."""

import os
from functools import lru_cache
from pathlib import Path

from kohakuterrarium.utils.fetching.wheels import system

_FOLDER = Path(__file__).parents[1] / "helper"
_NAME = "tinyasr-pipe.exe" if os.name == "nt" else "tinyasr-pipe"


@lru_cache(maxsize=1)
def program() -> Path | None:
    """The one this package brings, else the one its user built; None without either."""
    kind = system()
    places = [_FOLDER / "bin" / kind] if kind else []
    for place in (*places, _FOLDER / "target" / "release"):
        file = place / _NAME
        if not file.is_file():
            continue
        if not os.access(file, os.X_OK):
            # A zip file keeps no such mark.
            file.chmod(0o755)
        return file
    return None


__all__ = ["program"]
