## 1. Toolchain and paradigm files

- [x] 1.1 Add `pyproject.toml` (`requires-python = ">=3.14,<3.15"`, no runtime dependencies, dev group
      pytest, pytest-cov, pytest-reportlog, script `local-models`), `uv.lock`, `VERSION` `0.1.0`, and
      the carriers `.config/checks/{ruff,pytest,coverage}/`; done when `uv lock --check` passes.
- [x] 1.2 Pin Python 3.14.11, uv 0.13.15, Node 26.15.0 and Prettier 3.10.3 in mise with `locked = true`
      and the verbs `bootstrap`, `check` and `fix`; done when `mise run check` runs to its first real
      finding and `ethos status` reports no `toolchain_*` gap.
- [x] 1.3 Add `CONTRIBUTING.md`, `CHANGELOG.md`, `.editorconfig`, `.gitattributes` and the OpenSpec
      rules through `ethos lane repair-paradigm --apply`; done when `ethos status` reports none of
      those five gaps.

## 2. Core

- [x] 2.1 Build `core.paths`, `core.fixtures`, `core.catalog`, `core.pins`, `core.weights` and
      `core.doctor` from `bench/paths.py`, `bench/fixtures.py` and the tables in `docs/`; done when
      each has a test module and the suite passes.
- [x] 2.2 Build `core.evaluations` (`Module`, `Script`, the ticket check and a script's command
      line); done when the suite covers it and every declared script's file and runtime resolve.
- [x] 2.3 Build `cli.py` with `doctor`, `verify` and `eval`; done when `local-models --help` lists the
      three verbs and the suite covers each.

## 3. Capabilities

- [x] 3.1 Move `instruction-extraction` (the judge sidecar and its eight evaluation modules); done when
      the suite covers the package and a request piped by file path with
      `/opt/homebrew/opt/python@3.14/bin/python3.14` returns an answer.
- [x] 3.2 Move the measurement scripts of the other fourteen capabilities into
      `capabilities/<capability>/scripts/`, with fixtures read from `fixtures/` and paths from
      `core.paths`, each declared in its capability's `EVALUATIONS`; done when the suite's
      declaration check passes, Ruff passes, and each script compiles under its runtime's
      interpreter.
- [x] 3.3 Rewrite `bench/ocr/run_glm.sh` as `document-ocr`'s `pipeline` module, reading both
      interpreters from the catalog; done when no tracked shell script remains and the suite covers
      the module.
- [x] 3.4 Remove `bench/`; done when `git ls-files bench` is empty and no code names a `bench/` path.

## 4. Catalog

- [x] 4.1 Write `catalog/` from `docs/coverage.md`, `docs/consumers.md` and `docs/models.md`, with the
      weight records as `catalog/weights/<package>.tsv`; done when `local-models doctor` runs on this
      host and every difference it reports is explained in the capability's reference page.
- [x] 4.2 Run `local-models verify` on the six recorded packages; done when all six pass.

## 5. Documentation

- [x] 5.1 Write `docs/reference/capabilities/<capability>.md` for each capability, in English, from
      the current conclusion pages; done when each cites catalog keys and evidence paths only.
- [x] 5.2 Move the dated records, initiatives, plans and retrospectives to `research/`, `plans/`,
      `decisions/` and `governance/`, translated, with ASCII names and front matter; done when
      `ethos status` reports no `authored_name` or `front_matter` gap.
- [x] 5.3 Rewrite `README.md`, `AGENTS.md`, `docs/README.md` and the guides in English for the new
      layout; done when `prettier --check --prose-wrap preserve` passes and no link is broken.

## 6. Verification

- [x] 6.1 Run `mise run check` and `ethos prove --readiness --execute`; done when both pass.
- [x] 6.2 Have a reviewer who has not seen the change review the whole diff, comparing each
      translated page with its source; done when each finding is answered in code or in this design.

## Workflow follow-up

- Full proof under a host ticket, archive, land.
- Send the symphron session the new sidecar path for `~/.config/symphron/config.toml` `[judge].args`.
- First real run of each capability, recorded in its research page.
- Rebuild the ACE-Step and ltx-2-mlx venvs where they now live (absorption Change).
