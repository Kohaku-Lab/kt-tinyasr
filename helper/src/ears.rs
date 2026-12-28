// SPDX-License-Identifier: GPL-3.0-or-later
//! The models that are loaded: one that writes, one that tells the language.

use std::path::{Path, PathBuf};

use tinyasr::{DEFAULT_BEAM, Models, Transcription, lid};

pub struct Ears {
    vad: PathBuf,
    lid: Option<PathBuf>,
    threads: usize,
    writes: Option<(PathBuf, Models)>,
    tells: Option<lid::Model>,
}

impl Ears {
    pub fn new(vad: PathBuf, lid: Option<PathBuf>, threads: usize) -> Ears {
        Ears { vad, lid, threads, writes: None, tells: None }
    }

    /// What is said in `samples` (16 kHz, -1 to 1), by the recognizer at `model`.
    pub fn hear(&mut self, model: &Path, language: &str, words: &[String], samples: &[f32]) -> Result<String, String> {
        let models = self.load(model)?;
        let mut piece = Transcription::new(models, language, DEFAULT_BEAM)?;
        let words: Vec<&str> = words.iter().map(String::as_str).collect();
        // 0: how much the names count is left to tinyasr.
        piece.set_context_phrases(&words, 0.0);
        piece.push(samples);
        piece.finish();
        let mut text = String::new();
        for word in piece.flatten() {
            if !word.join && !text.is_empty() {
                text.push(' ');
            }
            text.push_str(&word.text);
        }
        Ok(text)
    }

    /// Which of `candidates` is spoken and how sure that is; None when nobody speaks.
    pub fn detect(&mut self, candidates: &[String], samples: &[f32]) -> Result<Option<(String, f32)>, String> {
        if self.tells.is_none() {
            let path = self.lid.as_deref().ok_or("no --lid was given")?;
            let mut model = lid::Model::from_file(path).map_err(|why| format!("{}: {why}", path.display()))?;
            let vad = std::fs::read(&self.vad).map_err(|why| format!("{}: {why}", self.vad.display()))?;
            model.set_vad(&vad)?;
            model.set_threads(self.threads);
            self.tells = Some(model);
        }
        let candidates: Vec<&str> = candidates.iter().map(String::as_str).collect();
        Ok(self.tells.as_ref().and_then(|model| model.detect(samples, &candidates)))
    }

    /// The languages of the recognizer at `model`.
    pub fn languages(&mut self, model: &Path) -> Result<Vec<String>, String> {
        Ok(self.load(model)?.langs().into_iter().map(str::to_string).collect())
    }

    fn load(&mut self, path: &Path) -> Result<&Models, String> {
        if self.writes.as_ref().is_none_or(|(loaded, _)| loaded != path) {
            // Never two of them in the memory.
            self.writes = None;
            let mut models = Models::load_file(path, &self.vad).map_err(|why| format!("{}: {why}", path.display()))?;
            models.set_threads(self.threads);
            self.writes = Some((path.to_path_buf(), models));
        }
        Ok(&self.writes.as_ref().expect("just loaded").1)
    }
}
