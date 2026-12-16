## Context

See `proposal.md` for why. This design fixes the layout, the module boundaries and the migration. The
facts it rests on were read on 2026-12-16 and 2026-12-17:

- 47 tracked Python scripts under `bench/` in seven groups, 7,760 lines in all, and one shell script.
  21 of them import a model runtime's own library (`mlx_audio`, `mlx_vlm`, `mflux`, `laya_apple`,
  `acestep`, `semble`, `torch`). Those libraries live in interpreters this repository does not own:
  the `mlx-audio` and `mlx-vlm` uv tools (Python 3.14.11), `glmocr` (3.12.16), `laya-apple` (3.13.18),
  `hindsight-embed` (3.13.18), and three venvs under `build/evidence/` (ACE-Step 3.12.16, ltx-2-mlx
  3.11.18, mmembed 3.14.11). The ACE-Step and ltx-2-mlx venvs still carry entry points whose shebang
  names `~/qwen4-bench`, the path they were built at, so their console scripts do not start.
- ETHOS's behavior gate measures coverage on every authored Python file that is not a test, and
  refuses a file that no test exercises (`source_unexercised`). Its static gate runs Ruff with
  `E,F,B,I,UP` at line length 100 over every Python file. Today that reports 453 findings in `bench/`.
- `~/.config/symphron/config.toml` `[judge]` runs `/opt/homebrew/opt/python@3.14/bin/python3.14` on
  `bench/symphron/symphron_judge.py`. symphron treats any failure of that command as an abstention.
- 570 lines of the code hold Chinese text. 308 are the evaluation corpora in `bench/fixtures.py`. Most
  of the rest are prompts, labels and test inputs whose language is the thing being measured.

## Goals / Non-Goals

**Goals:**

- One axis. A reader who knows the capability finds its conclusion, its research, its code and its
  catalog entry by that one name.
- Deep modules. The core offers a few functions with simple signatures. Evaluation code asks for "an
  embedding from model X" or "a chat answer" and does not know whether the model is served by Ollama,
  by an MLX server or by a child process.
- Every authored Python file in the package is exercised by the suite, without loading a model.
- English throughout, for docs, code, comments and output. Chinese stays only where it is data: corpora,
  prompts and labels whose language is under test, and the owner's verbatim words quoted in dated
  research.

**Non-Goals:**

- No re-run of any evaluation and no new numbers. Moved scripts are proved by their tests and their
  `--help`, not by a model run. Re-running a number is the next Change that needs it.
- No move of weights or evidence under `build/`. The absorption Change renames
  `build/evidence/*/weights` to `build/runtime/models/` with its own checks.
- No absorption of `local-ai-evals` and no change to `agentic-workstation-notes`.
- No new runtime dependency in the package. It stays standard library only, like symphron.

## Decisions

### D1. The capability is the only directory axis

The capability names its effect for the caller, with Hugging Face task names where one fits:

| Capability               | Hugging Face task            | Today                                                                                       |
| ------------------------ | ---------------------------- | ------------------------------------------------------------------------------------------- |
| `text-generation`        | text-generation              | `text/longctx_probe.py`, `smoke.py`                                                         |
| `text-classification`    | text-classification          | `text/qwen4_*`, `vision/laya_zh_*` (intent and urgency)                                     |
| `instruction-extraction` | none                         | `symphron/*`                                                                                |
| `visual-understanding`   | image-text-to-text           | none (one probe, recorded)                                                                  |
| `speech-recognition`     | automatic-speech-recognition | `audio/asr_*`                                                                               |
| `speech-alignment`       | none                         | `audio/align_*`                                                                             |
| `speech-synthesis`       | text-to-speech               | `audio/audio_eval.py`                                                                       |
| `audio-understanding`    | audio-text-to-text           | `audio/audio_understanding.py`, `audio_emotion_*`, `audio_zh_sound.py`, `audio_analysis.py` |
| `music-generation`       | none                         | `music/music_eval.py`                                                                       |
| `text-embedding`         | feature-extraction           | `text/embed_hard.py`                                                                        |
| `multimodal-embedding`   | none                         | `text/mmembed_eval.py`                                                                      |
| `reranking`              | text-ranking                 | `text/rerank_eval.py`                                                                       |
| `code-retrieval`         | none                         | `vision/blink_eval.py`                                                                      |
| `document-ocr`           | image-to-text                | `ocr/*`                                                                                     |
| `image-generation`       | text-to-image                | `vision/imggen.py`                                                                          |
| `video-generation`       | text-to-video                | `video/video_eval.py`                                                                       |

The judge sidecar is the one capability named for its consumer's job, `instruction-extraction`, and
not for symphron: another caller with the same need would share it.

The catalog also lists the capabilities this host deliberately does without (code completion,
translation, voice activity detection, source separation, sound effects, image editing, safety
filtering, draft models), each with its reason, so that "not needed" is recorded rather than implied.

"Capability" here is a model capability. OpenSpec also calls its specifications capabilities; those
describe this repository's own behavior (`catalog`, `host-check`, ...) and are always named with
"spec" where the two could be confused.

Alternatives: by modality (`audio/`, `text/`) puts speech recognition, OCR and multimodal embedding
on a border; by consumer repeats one model's facts in each consumer; by runtime moves with every
runtime upgrade. A capability changes only when the need changes.

### D2. Layout

```
catalog/                        declared facts, TOML, one file per kind
  capabilities.toml             capability -> effect, chosen model, alternatives, status
  models.toml                   model -> source, revision, runtime, licence, size
  runtimes.toml                 runtime -> how it is reached: interpreter path or server URL
  consumers.toml                consumer -> capabilities used, where the pin lives, who may unload
  weights/<package>.tsv         per-file size and sha256 of the weights this repository downloads
fixtures/<capability>/          evaluation inputs that are data, not code
src/local_models/
  core/                         paths, catalog, evidence, host, metrics, clients
  capabilities/<capability>/    one package per capability: its evaluations and helpers
  adapters/<runtime>.py         the only files that import a model library (see D5)
  cli.py                        local-models doctor | verify | eval
tests/                          one test module per core module and per capability
docs/
  reference/capabilities/<capability>.md   the current conclusion for one capability
  reference/catalog.md, reference/cli.md   generated from the catalog and the CLI's own help
  research/<capability>/<yyyy-mm-dd>-<topic>.md   dated measurements and surveys
  research/workstation/<yyyy-mm-dd>-retrospective.md   the daily retrospectives
  guides/                       how to run on this host: host admission, shared runtimes, measuring
  architecture/                 the layering and the shared-runtime model
  decisions/                    dr-NNNN records
  plans/                        dated plans
  governance/                   evidence rules
```

The capability names are kebab-case on disk and snake_case as Python packages, the one
transformation a language requires.

### D3. The catalog is the single source of current state

The tables now in `coverage.md`, `consumers.md` and `models.md` become catalog entries. A reference
page per capability is prose about trade-offs and limits, and it cites catalog keys instead of
restating models and numbers. Each number a page cites names its evidence file, which keeps the
repository's existing evidence rule.

A consumer entry records where its pin lives (file and key) and who may load or unload the shared
runtime. It does not copy the pinned value: `doctor` reads it from that file. Copying it would make
two sources of one fact.

### D4. A small core behind few functions

`core` exposes:

- `paths`: `REPO`, `BUILD`, `evidence(name)`, `models(name)`, `tool_cache(name)`, and the environment
  overrides, as `bench/paths.py` does now.
- `catalog`: `load()` returning validated, frozen records, and `capability(name)`.
- `evidence`: `writer(capability, run)` that refuses to write an empty truth set, a zero denominator
  or a NaN, and stamps start and end events. This makes the repository's existing evidence rule a
  function instead of a convention.
- `host`: the two memory readings of host admission rule 9 and `peak_rss(pid)`.
- `metrics`: edit distance and CER, recall@k, MRR and NDCG, and percentiles, now copied across
  scripts.
- `clients`: `ollama.chat`, `ollama.embed`, `openai_compatible.chat` and `runtime.call(name, argv)`.
  The last starts a command in a runtime's own interpreter, given by `catalog/runtimes.toml`, and
  reads JSON lines back.

### D5. Model libraries are reached through adapters across a process boundary

The package runs on 3.14 and its suite loads no model, while the model libraries live in interpreters
from 3.11 to 3.14 that this repository does not own. Code that imports such a library must run in
that library's interpreter. If evaluation code did that directly, every package module it imports
would have to parse on 3.11, and the 3.14 range would hold only on paper.

So the code has two layers with one boundary between them:

- Capability code (`capabilities/<capability>/`) runs on 3.14. It loads fixtures, asks for model
  output through `core.clients`, scores with `core.metrics` and writes through `core.evidence`. It
  never imports a model library. The suite covers it with fake clients.
- Adapters (`adapters/<runtime>.py`) are the only files that import a model library. Each is a
  self-contained script, run by file path in its runtime's interpreter, that reads JSON-line requests
  on standard input and writes JSON-line results. It imports only the standard library and its
  runtime, and is formatted for Python 3.11 so that every runtime parses it. `core.clients.adapter`
  starts it with the interpreter that `catalog/runtimes.toml` names and keeps it alive for the run, so
  a model loads once.

One adapter serves every capability that uses its runtime: `mlx_audio` covers recognition,
alignment, synthesis and audio understanding. Runtime names therefore appear in two places only, the
runtimes catalog and the adapters directory; capability code names a model and an operation.

Where a runtime already has a stable command or HTTP interface, the client uses it and no adapter is
written: Ollama's API, `mlx_vlm.server`'s OpenAI-compatible endpoint, `laya-apple predict`, the
`ltx-2-mlx` command and `glmocr parse`.

The suite covers each adapter by running it under the test interpreter with a stub of its runtime
library first on `sys.path`. That proves the request handling and the shape of the answers, not the
library; the library is proved by the first real run.

Alternatives considered. Lazy imports inside functions keep a module importable, but the module then
runs in the runtime's interpreter and drags the package's syntax floor down to 3.11. Declaring the
model-calling scripts as `tooling` exempts them from behavior coverage, but they would still have to
copy the scoring and evidence helpers, because they cannot import the package on an older Python.
Adding the libraries as package dependencies would pull torch and MLX into the suite and bind the
package to one runtime's Python.

### D6. One command, three verbs

- `local-models doctor [--deep]`: read-only. It compares the host with the catalog: runtimes present
  at their declared versions, models present, each consumer's pin equal to the chosen model, and the
  shared-runtime settings each caller sends. `--deep` adds the weight hashes. Exit status 1 when
  anything differs.
- `local-models verify <package>`: recomputes the per-file sizes and hashes of one weights package
  against `catalog/weights/<package>.tsv`. This replaces the shell block in `docs/models.md`.
- `local-models eval <capability> [<evaluation>] [options]`: runs one evaluation. Heavy evaluations
  refuse to start unless `ETHOS_HOST_TICKET` is set, so the command cannot bypass host admission.

The current per-script arguments remain, as each evaluation's options.

### D7. The judge sidecar moves with its capability

`src/local_models/capabilities/instruction_extraction/judge.py` keeps the sidecar's interface: a
JSON request on standard input and one JSON answer on standard output, runnable as a file with the
standard library only. After this Change lands I send the symphron session the new path and the one
line to change. Until it changes the line, symphron's judge abstains, which is its designed failure;
the old file is not kept as a forwarding copy.

### D8. Language

Docs, code, comments, CLI output and commit messages are English. Data in Chinese moves from code to
`fixtures/` as UTF-8 JSON, so the code holds none. Chinese stays in fixtures, in prompts and labels
whose language is the measured property, in the sidecar's agreement phrases that symphron sends, and
in quotations of the owner's words inside dated research. Translating the docs keeps every fact,
qualification, date and evidence path; a reviewer who has not seen the Chinese compares the two.

### D9. Toolchain

`pyproject.toml` declares `requires-python = ">=3.14,<3.15"`, no runtime dependencies, a dev group of
pytest, pytest-cov and pytest-reportlog, and the `local-models` script. mise pins Python 3.14.11,
uv 0.13.15, Node 26.15.0 and Prettier 3.10.3 (npm), with `locked = true`. Verbs:

- `bootstrap`: `uv sync --locked`
- `check`: `uv lock --check`, `ruff format --check`, `ruff check`, the suite, `openspec validate --all
--strict`, `prettier --check --prose-wrap preserve` on Markdown
- `fix`: `ruff format`, `ruff check --fix`, `prettier --write --prose-wrap preserve`, `uv lock`,
  `mise lock`

Ruff runs at line length 100 with `E,F,B,I,UP`, matching the proof's static gate, from
`.config/checks/ruff/ruff.toml`; that file sets `per-file-target-version` to py311 for `adapters/`, so
the formatter keeps syntax that older runtimes parse (at py314 it rewrites `except (A, B):` to the
3.14-only `except A, B:`). Coverage starts with a floor of 80 percent.

## Risks / Trade-offs

- [Rewriting 7,760 lines without running a model can break an evaluation in a way no stub sees] →
  Each capability keeps one smoke option that runs a single case with a real model. That run is
  heavy, takes a ticket, and is not part of this Change's proof; the first real run of each
  capability after landing is its acceptance, recorded in its research page.
- [The sidecar path change leaves symphron abstaining until its config changes] → The symphron
  session gets the change the moment this lands. The cost is proposals missed in that window, not
  wrong ones.
- [Translation loses a qualification] → The independent review compares each translated page with
  its source.
- [The ACE-Step and ltx-2-mlx venvs have broken entry points] → Workers call `python -m`, which does
  not depend on a shebang. Rebuilding those venvs belongs to the absorption Change.
- [One Change touches every file] → It lands as one Change, but commits go by layer (toolchain, core,
  each capability, docs), each passing `mise run check`, so a review can read them in order.

## Migration Plan

1. Toolchain and paradigm files, so that `mise run check` exists.
2. `core` with its tests, built from `bench/paths.py`, `bench/fixtures.py` and the helpers now copied
   across scripts.
3. Capabilities one at a time, `bench/` shrinking as each moves; `git mv` first where a file keeps its
   shape, so history follows.
4. The catalog from `coverage.md`, `consumers.md` and `models.md`, checked by `doctor` on this host.
5. Docs into role homes, in English.
6. Independent review, then the full proof under a ticket, then land and tell the symphron session.

Rollback is the previous accepted head: this Change adds no state outside the repository.

## Open Questions

None that change the specs, the approach or the tasks.
