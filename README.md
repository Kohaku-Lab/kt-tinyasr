# kt-tinyasr

Speak into the message box of [KohakuTerrarium](https://github.com/Kohaku-Lab/KohakuTerrarium) with
[TinyASR](https://github.com/dkaraush/tinyasr): 75 languages, a download of about 35 MB for one to
seven of them, no graphics card. What you say stays on the computer that runs KohakuTerrarium.

## From installing to speaking

1. Install the package: `kt install <address or folder>`, or **Library → Install from source**.
2. **Settings → TinyASR**: press **Download** at your language. The first download brings 6 MB more,
   which all languages share.
3. Press the microphone in the message box and speak.

Without another choice TinyASR hears from then on, unless a model from KohakuTerrarium's own list is
on the computer. **Use TinyASR** in the same place, or **Settings → Models → Model for voice
input**, chooses it.

- **The language** is the one under **Settings → Voice → You speak**. With **Find it out each time**,
  TinyASR finds out which of your downloaded languages it is.
- **Names** that KohakuTerrarium knows (your own words, creatures, the branch) are given to TinyASR,
  and written the way you write them. Nothing leaves the computer with them.
- **Chinese** with English words in between is one language here. It is written in the characters of
  your page.
- The program that hears starts when you speak and ends five minutes after the last recording, and
  always with KohakuTerrarium.
- The files lie in `voice/tinyasr` in KohakuTerrarium's folder. **Delete** removes a language, and
  with the last one everything. Delete them before you uninstall the package.
- `HF_ENDPOINT` names a mirror of Hugging Face. Each file is compared with its SHA-256.

It runs on Windows (x64). For Linux and macOS the program is built by
`.github/workflows/helper.yml`, or by yourself: `cargo build --release` in `helper/`; the package
finds the result there.

## How good it is

Thirty sentences about programming, ten each in Chinese as spoken in Taiwan with English words in
between, in English and in German, read by computer voices without noise; and ten short pieces of a
real lecture in Chinese with English terms. All on the same computer (Windows), on its processor
alone, and each model was told KohakuTerrarium's names (28 December 2026). This is a small set, and
computer voices are easier than yours in a room with noise: take it as an order of size.

| | TinyASR | Qwen3-ASR 0.6B Taiwan | Whisper large v3 turbo |
|---|---|---|---|
| Right words, all thirty | 92 % | 94 % | 95 % |
| Chinese with English words | 93 % | 97 % | 97 % |
| English | 96 % | 96 % | 95 % |
| German | 87 % | 89 % | 93 % |
| The lecture | 89 % | 94 % | 89 % |
| Right names and terms | 59 of 76 | 66 of 76 | 64 of 76 |
| … in the Chinese sentences | 22 of 28 | 26 of 28 | 27 of 28 |
| Time for a sentence of 5 s | 0.1 s | 0.8 s | 5.3 s |
| … of 6 s, on two processors | 0.25 s | 2.4 s | 22 s |
| Five minutes in one recording | 12 s | 29 s | 74 s |
| Memory while it hears | 0.1 to 0.2 GB | 1.4 GB | 1.1 GB |
| Download | 43 MB, 32 to 39 MB for each further one | 829 MB | 565 MB |

It is much the smallest and the fastest, and makes about half as many mistakes again as the large
ones. In Chinese the sentences around the English words come out well; the English words themselves are where
it fails: "Docker" became "扎克爾", "diff" became "Different". Without a language given it found the
right one in all forty recordings, among Chinese, English, Russian, Ukrainian, French and German.

## Two parts, two licences

| Part | What it is | Licence |
|---|---|---|
| `helper/` | `tinyasr-pipe`, a program that runs on its own and contains TinyASR; its source, the source of TinyASR, and the built programs in `helper/bin/` | [GPL-3.0-or-later](helper/LICENSE) |
| everything else | the part that KohakuTerrarium loads: starts that program, fetches the models, shows the settings | [Apache-2.0](LICENSE) |
| the models, not contained | fetched from [Hugging Face](https://huggingface.co/TelegramMessenger/TinyASR) when you press **Download** | GPL-3.0-or-later |

The two parts share no code and no memory. They talk through pipes in the way
[helper/README.md](helper/README.md) describes, and `tinyasr-pipe` serves any other program as well.
Whoever passes `helper/` on, passes on its source with it: it is all in that folder.

TinyASR is by Dmytro Karaush. It uses Silero VAD (MIT) to tell speech from silence. Who made what,
with the licence texts: [helper/NOTICE.md](helper/NOTICE.md).

## For those who change it

```
python -m pytest                                          # needs kohakuterrarium, pytest, pytest-asyncio
python scripts/catalogue.py <tinyasr-pipe> <folder>       # when TinyASR has new models
```
