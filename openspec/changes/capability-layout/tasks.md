## 1. Toolchain and paradigm files

- [ ] 1.1 Add `pyproject.toml` (`requires-python = ">=3.14,<3.15"`, no runtime dependencies, dev group
      pytest, pytest-cov, pytest-reportlog, script `local-models`), `uv.lock`, `VERSION` `0.1.0`, and
      the carriers `.config/checks/{ruff,pytest,coverage}/`; done when `uv lock --check` passes.
- [ ] 1.2 Pin Python 3.14.11, uv 0.13.15, Node 26.15.0 and Prettier 3.10.3 in mise with `locked = true`
      and the verbs `bootstrap`, `check` and `fix`; done when `mise run check` runs to its first real
      finding and `ethos status` reports no `toolchain_*` gap.
- [ ] 1.3 Add `CONTRIBUTING.md`, `CHANGELOG.md`, `.editorconfig`, `.gitattributes` and the OpenSpec
      rules through `ethos lane repair-paradigm --apply`; done when `ethos status` reports none of
      those five gaps.

## 2. Core

- [ ] 2.1 Build `core.paths`, `core.catalog`, `core.evidence`, `core.host` and `core.metrics` from
      `bench/paths.py` and the helpers now copied across scripts; done when each has a test module and
      the suite passes.
- [ ] 2.2 Build `core.clients` (Ollama chat and embed, OpenAI-compatible chat, adapter process, CLI
      process) with fake servers in the tests; done when the suite passes without a model server.
- [ ] 2.3 Build `cli.py` with `doctor`, `verify` and `eval`; done when `local-models --help` lists the
      three verbs and the suite covers each.

## 3. Capabilities

- [ ] 3.1 Move `instruction-extraction` (the judge sidecar and its eight evaluation scripts); done when
      `judge.py --selftest` prints `selftest ok`, the suite covers the package, and a request piped by
      file path with `/opt/homebrew/opt/python@3.14/bin/python3.14` returns an answer.
- [ ] 3.2 Move `text-generation` and `text-classification`, with the intent and urgency items moved to
      `fixtures/`; done when the suite covers both and `local-models eval <capability> --help` works.
- [ ] 3.3 Move `speech-recognition`, `speech-alignment`, `speech-synthesis` and `audio-understanding`
      behind one `mlx_audio` adapter; done when the suite covers the four packages and the adapter.
- [ ] 3.4 Move `text-embedding`, `multimodal-embedding`, `reranking` and `code-retrieval`, with the
      retrieval corpora moved to `fixtures/`; done when the suite covers the four packages and their
      adapters.
- [ ] 3.5 Move `document-ocr`, rewriting `bench/ocr/run_glm.sh` in Python; done when no tracked shell
      script remains and the suite covers the package.
- [ ] 3.6 Move `image-generation`, `music-generation` and `video-generation`; done when the suite
      covers the three packages and their adapters.
- [ ] 3.7 Remove `bench/`; done when `git ls-files bench` is empty and no document or code names a
      `bench/` path.

## 4. Catalog

- [ ] 4.1 Write `catalog/` from `docs/coverage.md`, `docs/consumers.md` and `docs/models.md`, with the
      weight records as `catalog/weights/<package>.tsv`; done when `local-models doctor` runs on this
      host and every difference it reports is explained in the capability's reference page.
- [ ] 4.2 Run `local-models verify` on the six recorded packages; done when all six pass.

## 5. Documentation

- [ ] 5.1 Write `docs/reference/capabilities/<capability>.md` for each capability, in English, from
      the current conclusion pages; done when each cites catalog keys and evidence paths only.
- [ ] 5.2 Move the dated records, initiatives, plans and retrospectives to `research/`, `plans/`,
      `decisions/` and `governance/`, translated, with ASCII names and front matter; done when
      `ethos status` reports no `authored_name` or `front_matter` gap.
- [ ] 5.3 Rewrite `README.md`, `AGENTS.md`, `docs/README.md` and the guides in English for the new
      layout; done when `prettier --check --prose-wrap preserve` passes and no link is broken.

## 6. Verification

- [ ] 6.1 Run `mise run check` and `ethos prove --readiness --execute`; done when both pass.
- [ ] 6.2 Have a reviewer who has not seen the change review the whole diff, comparing each
      translated page with its source; done when each finding is answered in code or in this design.

## Workflow follow-up

- Full proof under a host ticket, archive, land.
- Send the symphron session the new sidecar path for `~/.config/symphron/config.toml` `[judge].args`.
- First real run of each capability, recorded in its research page.
