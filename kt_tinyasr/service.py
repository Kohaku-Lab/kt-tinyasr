"""TinyASR as KT asks for it: one model that writes every language that was downloaded."""

from collections.abc import Sequence

from kohakuterrarium.llm.voice.service import (
    Caller,
    Heard,
    VoiceError,
    VoiceModel,
    VoiceService,
)

from kt_tinyasr.models.catalog import LID, VAD
from kt_tinyasr.models.languages import code_for, holding, own_names, to_tell_apart
from kt_tinyasr.models.names import as_given
from kt_tinyasr.models.place import PLACE
from kt_tinyasr.pipe import PIPE, PipeError
from kt_tinyasr.program import program

MODEL = "tinyasr"
_UNFINISHED = "..."


class TinyVoice(VoiceService):
    """Hears on the computer that runs KT; nothing that is said leaves it."""

    def models(self, caller: Caller) -> Sequence[VoiceModel]:
        there = PLACE.there()
        if program() is None or not there:
            return ()
        return [VoiceModel(MODEL, "TinyASR", note=", ".join(own_names(there)))]

    async def hear(self, heard: Heard) -> str:
        there = PLACE.there()
        if program() is None or not there:
            raise VoiceError(
                "TinyASR has no language yet; download one in Settings > TinyASR",
                "no_model",
            )
        samples = heard.sound.samples.astype("<f4") / 32768.0
        sound = samples.tobytes()
        parts = {"vad": PLACE.file(VAD), "lid": PLACE.file(LID)}
        try:
            code = code_for(heard.language)
            if not code:
                code = await PIPE.detect(sound, to_tell_apart(there), **parts)
            if not code:
                return ""
            model = holding(code, there)
            if model is None:
                raise VoiceError(
                    f"TinyASR has not downloaded the language {heard.language!r}; "
                    "do it in Settings > TinyASR",
                    "no_model",
                )
            text = await PIPE.hear(sound, PLACE.file(model), code, heard.words, **parts)
        except PipeError as exc:
            raise VoiceError(f"TinyASR: {exc}") from exc
        # What it writes behind a recording that ends right after the last word.
        return as_given(text.removesuffix(_UNFINISHED), heard.words, code)


__all__ = ["MODEL", "TinyVoice"]
