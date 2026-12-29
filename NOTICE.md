# What is in this package

- **kt-tinyasr**, all that is not named below: by the authors of kt-tinyasr, GPL-3.0-or-later.
  As an additional permission under section 7 of the GNU GPL, version 3, the files outside `helper/`
  may be combined with [KohakuTerrarium](https://github.com/Kohaku-Lab/KohakuTerrarium) and conveyed
  together with it, whatever its licence.

- **tinyasr**, the recognizer, `helper/vendor/tinyasr` and in the built programs: by Dmytro Karaush and contributors,
  <https://github.com/dkaraush/tinyasr>, GPL-3.0-or-later.
- **The Rust standard library**, in the built programs of `helper/bin`: by the Rust project,
  <https://github.com/rust-lang/rust>, MIT or Apache-2.0.
- **musl**, the C library in the built programs for Linux: by Rich Felker and contributors,
  <https://musl.libc.org>, MIT.

# What it reads and does not contain

- **The models of TinyASR** (`*.tzf`, `tinylid.bin`):
  <https://huggingface.co/TelegramMessenger/TinyASR>, GPL-3.0-or-later. They were trained mainly on
  [YODAS v3](https://huggingface.co/datasets/espnet/yodas3) (CC BY 3.0).
- **Silero VAD** (`silero_vad.onnx`), which tells speech from silence:
  <https://github.com/snakers4/silero-vad>, under this licence:

  > MIT License
  >
  > Copyright (c) 2020-present Silero Team
  >
  > Permission is hereby granted, free of charge, to any person obtaining a copy of this software
  > and associated documentation files (the "Software"), to deal in the Software without
  > restriction, including without limitation the rights to use, copy, modify, merge, publish,
  > distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
  > Software is furnished to do so, subject to the following conditions:
  >
  > The above copyright notice and this permission notice shall be included in all copies or
  > substantial portions of the Software.
  >
  > THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING
  > BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
  > NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
  > DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
  > OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
