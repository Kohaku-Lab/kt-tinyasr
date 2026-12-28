"""Fetching a model from a server on this computer."""

import gzip
import hashlib
import http.server
import threading
from pathlib import Path

import pytest
from kohakuterrarium.utils.fetching.errors import FetchError

from kt_tinyasr.models import place
from kt_tinyasr.models.catalog import File, Model


@pytest.fixture
def served(tmp_path, monkeypatch):
    """A server that gives files by their name; ``wrong`` are given damaged."""
    files, wrong, asked = {}, set(), []

    class Answers(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            name = self.path.rpartition("/")[2]
            asked.append(name)
            data = b"x" * len(files[name]) if name in wrong else files[name]
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *_):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Answers)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("HF_ENDPOINT", f"http://127.0.0.1:{server.server_port}/")

    def made(kind, name, **more):
        data = gzip.compress(name.encode() * 100)
        files[f"{name}.gz"] = data
        return kind(name, len(data), hashlib.sha256(data).hexdigest(), **more)

    parts = (made(File, "vad.onnx"), made(File, "lid.bin"))
    models = tuple(made(Model, f"{one}.tzf", id=one, languages=(one,)) for one in ("aa", "bb"))
    monkeypatch.setattr(place, "PARTS", parts)
    monkeypatch.setattr(place, "MODELS", models)
    monkeypatch.setattr(place, "BY_ID", {one.id: one for one in models})
    yield models, wrong, asked
    server.shutdown()
    server.server_close()


async def test_a_model_is_there_when_it_is_whole(served):
    """Faults: a damaged model is used; the parts stay when the last model goes, or go before."""
    (first, second), wrong, asked = served
    here = place.ModelPlace()
    wrong.add("aa.tzf.gz")
    with pytest.raises(FetchError):
        await here.fetch("aa")
    assert here.there() == []
    assert "damaged" in here.state(first).fault
    assert here.state(first).status == place.ABSENT

    wrong.clear()
    await here.fetch("aa")
    await here.fetch("bb")
    assert here.there() == [first, second]
    assert here.file(first).read_bytes() == b"aa.tzf" * 100
    assert asked.count("vad.onnx.gz") == 1
    left = [Path(one).suffix for one in here.folder.iterdir()]
    assert ".gz" not in left and ".part" not in left

    here.remove("aa")
    assert here.there() == [second]
    here.remove("bb")
    assert list(here.folder.iterdir()) == []


async def test_a_new_version_takes_the_place_of_the_old_one(served, monkeypatch):
    """Fault: every update of the models leaves 40 MB behind, or the old one counts as new."""
    (first, _), _, _ = served
    here = place.ModelPlace()
    await here.fetch("aa")
    old = here.file(first)
    renamed = old.with_name("aa-00000000.tzf")
    old.rename(renamed)
    assert here.there() == []
    await here.fetch("aa")
    assert here.there() == [first]
    assert not renamed.exists()
