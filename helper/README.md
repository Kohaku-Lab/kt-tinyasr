# tinyasr-pipe

Speech recognition with [tinyasr](https://github.com/dkaraush/tinyasr) for other programs: requests
come in on stdin, answers go out on stdout. It is a program of its own and knows nothing of who
asks; any program that can start another one can use it.

```
tinyasr-pipe --vad silero_vad.onnx --lid tinylid.bin [--threads 4]
tinyasr-pipe --languages MODEL.tzf --vad silero_vad.onnx
tinyasr-pipe --version
```

The models are those of [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR),
unpacked (`gzip -d`).

## Requests

A request is one line of UTF-8 with tabs between its fields, and right behind it the sound: 16 kHz,
one channel, each sample a little-endian 32 bit float from -1 to 1. The second field is the number
of samples.

| Request | Answer |
|---|---|
| `hear` `samples` `path of the model` `language` `name` `name` … | `text` `what is said` |
| `detect` `samples` `language` `language` … | `language` `code` `how sure, 0 to 1`; the code is empty when nobody speaks |
| | `error` `what is wrong`, in place of either |

- An answer is one line. Requests are answered in their order.
- `language` is one code of the model (`--languages` lists them).
- The names are words that may be said; the first 64 count.
- One model stays loaded until another one is asked for.
- The program ends when its input ends, also in the middle of a recording.

## Build it

With a current [Rust](https://rustup.rs) (tried with 1.97), nothing else and no network:

```
cargo build --release --locked
```

The result is `target/release/tinyasr-pipe`. `vendor/tinyasr` is the source of tinyasr at commit
`39021c5372df3d311c9968583c60331e03ab097b` (2026-12-23), unchanged: `src`, `include`, `Cargo.toml`,
`README.md` and `LICENSE`. The version 0.1.0 at crates.io is older and takes no names.

## Licence

GNU General Public License, version 3 or later: [LICENSE](../LICENSE). Who made what: [NOTICE.md](../NOTICE.md).
This folder is the complete source of the programs in `bin/`.
