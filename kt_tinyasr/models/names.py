"""Names in what was heard, written as the user writes them.

TinyASR takes the names, but puts capitals where a sentence of its training had them and a
space where it hears two words: ``Kohaku terrarium``, ``先不要 Rebase``.
"""

import re
from collections.abc import Iterable

# The words a name is spoken in: Kohaku|Terrarium, sub|agent, Git|Hub, API.
_SPOKEN = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")
_LETTER = "A-Za-z0-9"


def as_given(text: str, names: Iterable[str], language: str) -> str:
    """``text`` with each of ``names`` in its own spelling.

    A name without capitals is left alone but in Chinese: elsewhere it may stand at the
    beginning of a sentence, or be a German noun.
    """
    for name in names:
        pieces = _SPOKEN.findall(name)
        if not name.isascii() or not pieces or "".join(pieces) != re.sub(r"[-_ ]", "", name):
            continue
        if name.islower() and len(pieces) == 1 and not language.startswith("zh"):
            continue
        spoken = "[-_ ]?".join(map(re.escape, pieces))
        whole = rf"(?<![{_LETTER}]){spoken}(?![{_LETTER}])"
        text = re.sub(whole, lambda _, name=name: name, text, flags=re.IGNORECASE)
    return text


__all__ = ["as_given"]
