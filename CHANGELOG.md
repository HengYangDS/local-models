# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `local-models`, a command with three verbs: `doctor` compares the catalog with this host, `verify` recomputes a weights package's sizes and hashes, and `eval` lists every evaluation or runs one in its runtime's interpreter, refusing heavy ones outside a host ticket.
- `catalog/`, the one declaration of capabilities, models, runtimes, consumers and weight records.
- One reference page per capability under `docs/reference/capabilities/`, and the evidence rules in `docs/governance/evidence.md`.
- The proof's two code gates, `static` (Ruff) and `behavior` (the suite with coverage), declared in `.ethos/profile.toml`.
- `.ethos/release.toml`, which declares the private GitHub repository as the one publication peer.

### Changed

- The repository is organised by model capability: measurement scripts moved from `bench/<modality>/` to `src/local_models/capabilities/<capability>/scripts/`, and the shared corpora to `fixtures/`.
- The documents are in English, in ETHOS's role homes; dated records are split by capability under `docs/research/`, and the Chinese originals remain in Git history.
- The OCR pipeline's shell runner is replaced by `local-models eval document-ocr pipeline`.

### Removed

- `bench/`, its path and fixture modules, and the Markdown weights record with its shell check; `catalog/weights/` and `local-models verify` replace them.
