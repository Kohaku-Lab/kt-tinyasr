"""Which model is asked, and with which code."""

import pytest

from kt_tinyasr.models.catalog import BY_ID, MODELS
from kt_tinyasr.models.languages import bases, code_for, holding, own_names, to_tell_apart
from kt_tinyasr.models.names import as_given


@pytest.mark.parametrize(
    ("said", "code", "model"),
    [
        ("zh-TW", "zh-Hant", "zh"),
        ("zh-CN", "zh-Hans", "zh"),
        ("zh", "zh-Hant", "zh"),
        ("en", "en", "en-ru-uk"),
        ("pt-BR", "pt", "en-es-it-pt"),
        ("de", "de", "fr-de"),
        ("nb", "no", "nl-sv-no-da-is-af"),
        ("sr-Latn", "sr", "bg-sr-hr-bs-sl-mk"),
        ("tlh", "tlh", None),
        ("", "", None),
    ],
)
def test_a_language_of_kt_finds_its_model(said, code, model):
    """Fault: Chinese in the wrong characters, or a language that is there and not found."""
    assert code_for(said) == code
    found = holding(code, MODELS)
    assert (found and found.id) == model


def test_a_recording_is_only_looked_for_among_what_is_there():
    """Fault: a language is found that no downloaded model writes, or one is named twice."""
    there = [BY_ID["en-ru-uk"], BY_ID["en-es-it-pt"], BY_ID["zh"]]
    codes = to_tell_apart(there)
    assert codes == ["en", "ru", "uk", "es", "it", "pt", "zh-Hant"]
    assert all(holding(code, there) for code in codes)


def test_every_language_has_a_name_to_show():
    """Fault: a new model shows its bare code beside the names of the others."""
    for model in MODELS:
        assert not set(own_names([model])) & set(bases(model)), model.id


@pytest.mark.parametrize(
    ("heard", "language", "written"),
    [
        ("Pull Kohaku terrarium now.", "en", "Pull KohakuTerrarium now."),
        ("先不要 Rebase，看 Diff", "zh-Hant", "先不要 rebase，看 diff"),
        ("Merge it. Der Merge.", "de", "Merge it. Der Merge."),
        ("Ein Sub Agent", "de", "Ein sub-agent"),
        ("a prologue, Gemstones", "en", "a prologue, Gemstones"),
        ("the api key", "en", "the API key"),
    ],
)
def test_a_name_is_written_as_it_was_given(heard, language, written):
    """Fault: a name in two words or other capitals, or a piece of another word replaced."""
    names = (
        "KohakuTerrarium",
        "Gems",
        "rebase",
        "diff",
        "merge",
        "log",
        "sub-agent",
        "API",
        "琥珀",
    )
    assert as_given(heard, names, language) == written
