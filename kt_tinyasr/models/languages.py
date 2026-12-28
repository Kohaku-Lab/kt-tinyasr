"""Languages as KT names them, as TinyASR does, and as those who speak them do."""

from collections.abc import Iterable, Sequence

from kt_tinyasr.models.catalog import Model

_SIMPLIFIED, _TRADITIONAL = "zh-Hans", "zh-Hant"
_IN_SIMPLIFIED = {"cn", "sg", "hans"}
_SAME = {"nb": "no", "nn": "no-Nynorsk", "iw": "he", "in": "id", "fil": ""}
_OWN = dict(
    af="Afrikaans", am="አማርኛ", ar="العربية", az="Azərbaycanca", ba="Башҡортса",
    be="Беларуская", bg="Български", bn="বাংলা", bs="Bosanski", cs="Čeština",
    da="Dansk", de="Deutsch", el="Ελληνικά", en="English", es="Español", et="Eesti",
    fa="فارسی", fi="Suomi", fr="Français", gu="ગુજરાતી", he="עברית", hi="हिन्दी",
    hr="Hrvatski", hu="Magyar", hy="Հայերեն", id="Indonesia", it="Italiano",
    ja="日本語", ka="ქართული", kk="Қазақша", km="ខ្មែរ", kn="ಕನ್ನಡ", ko="한국어",
    ku="Kurdî", ky="Кыргызча", lo="ລາວ", lt="Lietuvių", lv="Latviešu",
    mk="Македонски", ml="മലയാളം", mn="Монгол", mr="मराठी", ms="Melayu", my="မြန်မာ",
    nl="Nederlands", no="Norsk", pa="ਪੰਜਾਬੀ", pl="Polski", pt="Português",
    ro="Română", ru="Русский", si="සිංහල", sk="Slovenčina", sl="Slovenščina",
    sq="Shqip", sr="Српски", sv="Svenska", ta="தமிழ்", te="తెలుగు", tg="Тоҷикӣ",
    th="ไทย", tk="Türkmençe", tr="Türkçe", tt="Татарча", uk="Українська", ur="اردو",
    uz="Oʻzbekcha", vi="Tiếng Việt", yue="粵語", zh="中文",
)  # fmt: skip
_OWN |= {"as": "অসমীয়া", "is": "Íslenska", "or": "ଓଡ଼ିଆ"}


def base(code: str) -> str:
    """The language alone: ``zh`` of ``zh-Hant``."""
    return code.replace("_", "-").partition("-")[0].lower()


def bases(model: Model) -> list[str]:
    """The languages of a model, once each."""
    return list(dict.fromkeys(base(code) for code in model.languages))


def code_for(language: str) -> str:
    """How TinyASR calls the language that KT names, such as ``zh-TW``; empty for none."""
    first = base(language)
    if first != "zh":
        return _SAME.get(first, first)
    rest = set(language.lower().replace("_", "-").split("-")[1:])
    return _SIMPLIFIED if rest & _IN_SIMPLIFIED else _TRADITIONAL


def holding(code: str, models: Iterable[Model]) -> Model | None:
    """The first of ``models`` that writes ``code``."""
    return next((one for one in models if base(code) in bases(one)), None)


def to_tell_apart(models: Iterable[Model]) -> list[str]:
    """The codes among which the language of a recording is looked for.

    Of the ways to write one language only one is named, as they sound the same;
    Chinese comes in traditional characters, which KT turns into simplified ones
    without having to guess.
    """
    found = dict.fromkeys(name for one in models for name in bases(one))
    return [code_for(name) for name in found]


def own_names(models: Sequence[Model]) -> list[str]:
    """What the languages of ``models`` are called by those who speak them."""
    found = dict.fromkeys(name for one in models for name in bases(one))
    return [_OWN.get(name, name) for name in found]


__all__ = [
    "base",
    "bases",
    "code_for",
    "holding",
    "own_names",
    "to_tell_apart",
]
