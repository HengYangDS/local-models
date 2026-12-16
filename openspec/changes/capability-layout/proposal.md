## Why

The repository answers one question for this workstation: for each thing a local model is asked to do,
which model does it, how good the evidence is, who depends on it, and how to run it here. Its layout
does not follow that question. Evaluation code is grouped by three different axes at once (by consumer,
by modality and by task), the current state is spread across four documents that restate one
another, and the repository is not yet in ETHOS's paradigm: 40 paradigm gaps remain after adoption.

The owner chose on 2026-12-16 to organize everything by capability, to let the repository be English
throughout, and to hold its own Python to `>=3.14,<3.15`. Doing the layout, the language and the
paradigm repair in one Change moves each file once.

## What Changes

- **BREAKING** One organizing axis: the capability, named for its effect (`speech-recognition`,
  `text-embedding`, `instruction-extraction`, ...). Runtime, consumer, modality and model are fields
  of the catalog, never directories.
- A root `catalog/` holds the declared facts: capabilities, models, runtimes, consumers and the
  per-file identity of the weights this repository downloads. It replaces the current-state tables of
  `docs/coverage.md`, `docs/consumers.md` and `docs/models.md`.
- A package `src/local_models/` replaces `bench/`: a small core (paths, fixtures, catalog, pins,
  host checks, evaluations), one directory per capability holding its declared evaluations and its
  measurement scripts as they ran, and one command, `local-models`, with three verbs: `doctor`,
  `verify` and `eval`.
- **BREAKING** The judge sidecar moves from `bench/symphron/symphron_judge.py` to its capability,
  `src/local_models/capabilities/instruction_extraction/judge.py`. symphron's configuration names the
  new path when this Change lands.
- The shared evaluation corpora in `bench/fixtures.py` move out of code into `fixtures/`.
- Documentation moves to ETHOS's seven role homes, with research grouped by capability, and is
  written in English. Dated records keep their dates and facts.
- Paradigm repair: `CONTRIBUTING.md`, `VERSION`, `CHANGELOG.md`, `.editorconfig`, `.gitattributes`,
  front matter, ASCII names, the OpenSpec rules, `pyproject.toml` with `uv.lock`, a locked mise
  toolchain with `bootstrap`, `check` and `fix`, and the checks' carriers under `.config/checks/`.
  The one tracked shell script, `bench/ocr/run_glm.sh`, becomes Python.

## Capabilities

### New Capabilities

- `catalog`: the declared facts and the rules every entry satisfies.
- `host-check`: the read-only `doctor` and `verify` verbs that compare this host with the catalog.
- `evaluations`: how a capability declares its evaluations, where each runs, and the host-admission
  guard.
- `judge-sidecar`: the command contract symphron calls for one judgement.

### Modified Capabilities

None; the repository has no specifications yet.

## Impact

- Every tracked file moves or changes. Weights and evidence under `build/` are not moved by this
  Change.
- symphron: `~/.config/symphron/config.toml` `[judge].args` must name the new sidecar path. The
  symphron session owns that file; between this Change landing and that edit, symphron's judge
  returns its own abstention, which is its designed failure.
- `agentic-workstation-notes`: its `local-models.md` and `models.md` will link here after the
  absorption Change; this Change does not touch them.
- Python: the package and its suite run on 3.14. Measurement scripts that import a model runtime's
  own library run in that runtime's interpreter, which may be older; see the design.
