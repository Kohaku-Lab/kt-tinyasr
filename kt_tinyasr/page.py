"""The section TinyASR in Settings: the languages with their downloads, and the choice."""

import asyncio
from typing import Any

from kohakuterrarium.llm.voice.choice import (
    choice_for,
    get_voice_model,
    set_voice_model,
)
from kohakuterrarium.llm.voice.service import VoiceError
from kohakuterrarium.modules.ui_owner import (
    OwnerArgumentError,
    OwnerForbiddenError,
    UICallContext,
    UIOwnerMixin,
)
from kohakuterrarium.utils.logging import get_logger

from kt_tinyasr.models.catalog import BY_ID, LICENCE, MODELS, PAGE
from kt_tinyasr.models.languages import bases
from kt_tinyasr.models.place import FETCHING, PLACE, State
from kt_tinyasr.pipe import PIPE
from kt_tinyasr.program import program
from kt_tinyasr.service import MODEL

logger = get_logger(__name__)
_NAME = "tinyasr"
_SELECTOR = f"{_NAME}/{MODEL}"


class ModelsPage(UIOwnerMixin):
    """Answers the section of the page; whoever runs the server may change something."""

    def __init__(self) -> None:
        self._fetches: set[asyncio.Task] = set()

    async def ui_state(self, context: UICallContext) -> dict[str, Any]:
        return await asyncio.to_thread(_state, context.is_admin)

    async def ui_call(
        self, action: str, args: dict[str, Any], context: UICallContext
    ) -> dict[str, Any]:
        """Do ``fetch``, ``stop`` or ``remove`` with the model ``id``, or ``use`` TinyASR."""
        if not context.is_admin:
            raise OwnerForbiddenError("Only an administrator may change this.")
        if action == "use":
            try:
                await asyncio.to_thread(set_voice_model, _SELECTOR)
            except ValueError as exc:
                raise OwnerArgumentError("No language is downloaded yet") from exc
            return await self.ui_state(context)
        name = str(args.get("id") or "")
        if name not in BY_ID:
            raise OwnerArgumentError(f"There is no model {name!r}")
        match action:
            case "fetch":
                self._fetch(name)
            case "stop":
                PLACE.stop(name)
            case "remove":
                await asyncio.to_thread(_remove, name)
            case _:
                raise OwnerArgumentError(f"unknown action {action!r}")
        # Its first or last step comes before the answer.
        await asyncio.sleep(0)
        return await self.ui_state(context)

    def _fetch(self, name: str) -> None:
        if PLACE.state(BY_ID[name]).status == FETCHING:
            return
        task = asyncio.create_task(PLACE.fetch(name))
        self._fetches.add(task)
        task.add_done_callback(self._fetched)

    def _fetched(self, task: asyncio.Task) -> None:
        self._fetches.discard(task)
        if not task.cancelled() and (fault := task.exception()) is not None:
            logger.warning("a model of TinyASR was not fetched", error=str(fault))


def _remove(name: str) -> None:
    PIPE.end()
    PLACE.remove(name)
    if not PLACE.there() and get_voice_model() == _SELECTOR:
        set_voice_model("")


def _chosen() -> bool:
    """Whether TinyASR hears what is said now, by choice or because nothing else can."""
    try:
        return choice_for().provider == _NAME
    except VoiceError:
        return False


def _state(may_change: bool) -> dict[str, Any]:
    return {
        "runs_here": program() is not None,
        "may_change": may_change,
        "in_use": _chosen(),
        "licence": LICENCE,
        "page": PAGE,
        "models": [_row(PLACE.state(model)) for model in MODELS],
    }


def _row(state: State) -> dict[str, Any]:
    return {
        "id": state.model.id,
        "languages": bases(state.model),
        "status": state.status,
        "size": state.size,
        "done": state.done,
        "fault": state.fault,
    }


__all__ = ["ModelsPage"]
