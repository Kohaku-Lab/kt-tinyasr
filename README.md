# kt-tinyasr

Speak into the message box of [KohakuTerrarium](https://github.com/Kohaku-Lab/KohakuTerrarium) with
[TinyASR](https://github.com/dkaraush/tinyasr): 75 languages, a download of about 35 MB for one to
seven of them, no graphics card. What you say stays on the computer that runs KohakuTerrarium.

## From installing to speaking

1. Install the package: `kt install @kt-tinyasr`, or **Library** in the page. It needs
   KohakuTerrarium 3.0.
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

It runs on Windows (x64), Linux and macOS (Intel and ARM). The programs in `helper/bin` are built by
`.github/workflows/helper.yml`; one you build yourself with `cargo build --release` in `helper/` is used
where none of them fits.

## How good it is

Thirty sentences about programming, ten each in Chinese as spoken in Taiwan with English words in
between, in English and in German, read by computer voices without noise; and ten short pieces of a
real lecture in Chinese with English terms. All on the same computer (Windows), on its processor
alone, and each model was told KohakuTerrarium's names (29 December 2026). This is a small set, and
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
| Time for a sentence of 5 s | 0.1 s | 0.7 s | 5.3 s |
| … of 6 s, on two processors | 0.2 s | 1.9 s | 21 s |
| Five minutes in one recording | 13 s | 28 s | 74 s |
| Memory while it hears | 0.1 to 0.2 GB | 1.4 GB | 1.1 GB |
| Download | 43 MB, 32 to 39 MB for each further one | 829 MB | 565 MB |

It is much the smallest and the fastest, and makes about half as many mistakes again as the large
ones. In Chinese the sentences around the English words come out well; the English words themselves are where
it fails: "Docker" became "扎克爾", "diff" became "Different". Without a language given it found the
right one in all forty recordings, among Chinese, English, Russian, Ukrainian, French and German.

## Licence

The whole package is free software under the [GNU General Public License, version 3 or later](LICENSE),
as TinyASR is. Whoever passes it on, passes on its source with it: it is all here, that of TinyASR
and of the built programs in `helper/`.

As an additional permission under section 7 of the GNU GPL, version 3, the files outside `helper/`
may be combined with [KohakuTerrarium](https://github.com/Kohaku-Lab/KohakuTerrarium) and conveyed
together with it, whatever its licence.

TinyASR is by Dmytro Karaush. Its models are not in the package: they come from
[Hugging Face](https://huggingface.co/TelegramMessenger/TinyASR) when you press **Download**, under
the same licence. TinyASR uses Silero VAD (MIT) to tell speech from silence. Who made what, with the
licence texts: [NOTICE.md](NOTICE.md).

TinyASR runs in a program of its own, `tinyasr-pipe`. KohakuTerrarium starts it and talks to it
through pipes, as [helper/README.md](helper/README.md) describes; any other program can do the same.

## For those who change it

```
python -m pytest                                          # needs kohakuterrarium, pytest, pytest-asyncio
python scripts/catalogue.py <tinyasr-pipe> <folder>       # when TinyASR has new models
```
