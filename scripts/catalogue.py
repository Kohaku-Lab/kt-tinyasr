"""Write ``kt_tinyasr/models/catalogue.json`` from the model repository at Hugging Face.

    python scripts/catalogue.py HELPER FOLDER

HELPER is the built ``tinyasr-pipe``; the models are fetched into FOLDER, about 1.3 GB, and
each is asked for its languages. Run it when TinyASR has new models.
"""

import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO = "TelegramMessenger/TinyASR"
HOST = "https://huggingface.co"
TARGET = Path(__file__).parents[1] / "kt_tinyasr/models/catalogue.json"
PARTS = {"vad": "silero_vad.onnx", "lid": "tinylid.bin"}
# Several files hold English: the first one here is taken.
FIRST = ("en-ru-uk", "en-es-it-pt")
LAST = ("en-fa", "en-km", "uz", "gu-bn-pa-si-or-as")


def main(helper: Path, folder: Path) -> None:
    with urllib.request.urlopen(f"{HOST}/api/models/{REPO}?blobs=true") as answer:
        about = json.load(answer)
    revision = about["sha"]
    listed = {one["rfilename"]: one for one in about["siblings"]}
    folder.mkdir(parents=True, exist_ok=True)

    def entry(name: str) -> dict:
        one = listed[f"models/{name}.gz"]
        digest = one["lfs"]["sha256"]
        packed = folder / f"{digest[:8]}-{name}.gz"
        if not packed.exists():
            urllib.request.urlretrieve(f"{HOST}/{REPO}/resolve/{revision}/models/{name}.gz", packed)
        if hashlib.sha256(packed.read_bytes()).hexdigest() != digest:
            sys.exit(f"{packed} is damaged; delete it and try again")
        with gzip.open(packed) as source, (folder / name).open("wb") as target:
            shutil.copyfileobj(source, target)
        return {"file": name, "size": one["size"], "sha256": digest}

    parts = {key: entry(name) for key, name in PARTS.items()}
    models = []
    for path in listed:
        if not path.endswith(".tzf.gz"):
            continue
        name = Path(path).name.removesuffix(".gz")
        found = entry(name)
        said = subprocess.run(
            [helper, "--languages", folder / name, "--vad", folder / PARTS["vad"]],
            capture_output=True,
            check=True,
        ).stdout.decode("utf-8")
        languages = said.strip().split("\t")
        models.append({"id": name.removesuffix(".tzf"), "languages": languages, **found})
        print(models[-1]["id"], *languages)
    models.sort(key=lambda one: (_rank(one["id"]), one["id"]))
    kept = {"repo": REPO, "revision": revision, "parts": parts, "models": models}
    text = json.dumps(kept, ensure_ascii=False, indent=1)
    TARGET.write_text(text + "\n", "utf-8", newline="\n")


def _rank(name: str) -> int:
    if name in FIRST:
        return FIRST.index(name)
    return len(FIRST) + (name in LAST)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
