# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `local-models`, a command with three verbs: `doctor` compares the catalog with this host, `verify` recomputes a weights package's sizes and hashes, and `eval` lists every evaluation or runs one in its runtime's interpreter, refusing heavy ones outside a host ticket.
- `catalog/`, the one declaration of capabilities, models, runtimes, consumers and weight records.
- One reference page per capability under `docs/reference/capabilities/`, and the evidence rules in `docs/governance/evidence.md`.
- The proof's two code gates, `static` (Ruff) and `behavior` (the suite with coverage), declared in `.ethos/profile.toml`.
- `.ethos/release.toml`, which declares the private GitHub repository as the one publication peer.
- The dated pilots and candidate shortlist of `~/projects/local-ai-evals`, as research pages under `docs/research/<capability>/` with their evidence under `build/evidence/local-ai-evals/`, and the shared fixtures `fixtures/asr/{jfk.wav,reference.json,LICENSE}` and `fixtures/tts/reference.json`.
- `catalog/models.toml` declares `qwen3-asr-1-7b-original` and `qwen3-tts-1-7b-customvoice`, and completes the revision and licence of `nemotron-asr-streaming-0-6b`, `fara-1-5-4b`, `laya-typed-decisions` and `laya-multilingual`.
- Three evidence rules in `docs/governance/evidence.md`: a fixture pass is not a qualification, the parent recomputes the score from raw output, and every run binds the inputs it rests on.
- `local_models.core.paths.models()` gives the directory of a downloaded weights package.

### Changed

- The repository is organised by model capability: measurement scripts moved from `bench/<modality>/` to `src/local_models/capabilities/<capability>/scripts/`, and the shared corpora to `fixtures/`.
- The documents are in English, in ETHOS's role homes; dated records are split by capability under `docs/research/`, and the Chinese originals remain in Git history.
- The OCR pipeline's shell runner is replaced by `local-models eval document-ocr pipeline`.
- The video and music weights moved from `build/evidence/{video,music}/weights/` to `build/runtime/models/{video,music}/`; their records, the two measurement scripts and the weights guide follow.
- The ACE-Step and ltx-2-mlx environments were rebuilt at their current paths from their locks.

### Removed

- `bench/`, its path and fixture modules, and the Markdown weights record with its shell check; `catalog/weights/` and `local-models verify` replace them.
