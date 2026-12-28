// SPDX-License-Identifier: GPL-3.0-or-later
//! What is asked: a line of fields with tabs between them, and behind it the samples.

use std::io::{BufRead, BufReader, Read};
use std::path::PathBuf;

pub enum Asked {
    Hear { model: PathBuf, language: String, words: Vec<String> },
    Detect { candidates: Vec<String> },
    Unknown(String),
}

pub struct Request {
    pub asked: Asked,
    pub samples: Vec<f32>,
}

/// Give every whole request to `put` until the input ends or `put` takes no more.
pub fn read_all(input: impl Read, mut put: impl FnMut(Request) -> bool) {
    let mut input = BufReader::new(input);
    while let Some(request) = read(&mut input) {
        if !put(request) {
            return;
        }
    }
}

fn read(input: &mut impl BufRead) -> Option<Request> {
    let mut line = Vec::new();
    if input.read_until(b'\n', &mut line).ok()? == 0 {
        return None;
    }
    let line = String::from_utf8(line).ok()?;
    let mut fields = line.trim_end_matches(['\r', '\n']).split('\t').map(str::to_string);
    let what = fields.next()?;
    let count: u64 = fields.next()?.parse().ok()?;
    let bytes = count.checked_mul(4)?;
    let mut sound = Vec::new();
    if input.take(bytes).read_to_end(&mut sound).ok()? as u64 != bytes {
        return None;
    }
    let samples = sound.chunks_exact(4).map(|one| f32::from_le_bytes([one[0], one[1], one[2], one[3]])).collect();
    let asked = match what.as_str() {
        "hear" => Asked::Hear { model: fields.next()?.into(), language: fields.next()?, words: fields.collect() },
        "detect" => Asked::Detect { candidates: fields.collect() },
        _ => Asked::Unknown(what),
    };
    Some(Request { asked, samples })
}
