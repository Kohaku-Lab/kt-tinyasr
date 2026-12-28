// SPDX-License-Identifier: GPL-3.0-or-later
//! Speech recognition for other programs: requests on stdin, answers on stdout.
//!
//! The protocol is described in `README.md` beside this folder. The program ends when its
//! input ends, also in the middle of a recording.

mod ears;
mod requests;

use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::mpsc;

use ears::Ears;
use requests::{Asked, Request};

const ABOUT: &str = concat!(
    "tinyasr-pipe ",
    env!("CARGO_PKG_VERSION"),
    "\nRecognizes speech with tinyasr by Dmytro Karaush (https://github.com/dkaraush/tinyasr).
Free software under the GNU GPL, version 3 or later, without any warranty.

  tinyasr-pipe --vad silero_vad.onnx --lid tinylid.bin [--threads N]
  tinyasr-pipe --languages MODEL.tzf --vad silero_vad.onnx"
);

fn main() -> ExitCode {
    let given: Vec<String> = std::env::args().skip(1).collect();
    let value = |name: &str| given.iter().position(|one| one == name).and_then(|at| given.get(at + 1));
    let Some(vad) = value("--vad") else {
        println!("{ABOUT}");
        return ExitCode::from(if given.iter().any(|one| one == "--version") { 0 } else { 2 });
    };
    let mut ears = Ears::new(
        PathBuf::from(vad),
        value("--lid").map(PathBuf::from),
        value("--threads").and_then(|one| one.parse().ok()).unwrap_or(4),
    );
    if let Some(model) = value("--languages") {
        return match ears.languages(Path::new(model)) {
            Ok(codes) => {
                println!("{}", codes.join("\t"));
                ExitCode::SUCCESS
            }
            Err(why) => {
                eprintln!("{why}");
                ExitCode::FAILURE
            }
        };
    }
    answer_all(&mut ears);
    ExitCode::SUCCESS
}

/// Answer one request after the other until there is nobody to ask.
fn answer_all(ears: &mut Ears) {
    let (put, waiting) = mpsc::channel();
    std::thread::spawn(move || {
        requests::read_all(std::io::stdin().lock(), |one| put.send(one).is_ok());
        // Whoever asked is gone, and with it the reader of an answer that is not ready yet.
        std::process::exit(0);
    });
    for Request { asked, samples } in waiting {
        let answer = match asked {
            Asked::Hear { model, language, words } => {
                ears.hear(&model, &language, &words, &samples).map(|text| format!("text\t{}", one_line(&text)))
            }
            Asked::Detect { candidates } => ears.detect(&candidates, &samples).map(|found| match found {
                Some((code, sure)) => format!("language\t{code}\t{sure:.3}"),
                None => "language\t\t0".to_string(),
            }),
            Asked::Unknown(what) => Err(format!("unknown request: {what}")),
        };
        let line = answer.unwrap_or_else(|why| format!("error\t{}", one_line(&why)));
        let mut out = std::io::stdout().lock();
        if writeln!(out, "{line}").and_then(|()| out.flush()).is_err() {
            return;
        }
    }
}

fn one_line(text: &str) -> String {
    text.split(['\t', '\n', '\r']).filter(|part| !part.is_empty()).collect::<Vec<_>>().join(" ")
}
