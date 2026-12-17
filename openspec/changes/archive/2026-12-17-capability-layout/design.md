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
- Deep modules. The core offers a few functions with simple signatures, and the command is the one
  way to run anything: it knows which interpreter each evaluation needs, so no script or document
  has to say it.
- Every product module is exercised by the suite, and every measurement script is checked by it,
  without loading a model.
- English throughout, for docs, code, comments and output. Chinese stays only where it is data: corpora,
  prompts and labels whose language is under test, and the owner's verbatim words quoted in dated
  research.

**Non-Goals:**

- No re-run of any evaluation and no new numbers. Moved scripts are proved by the suite's static
  check and by compiling each with its runtime's interpreter, not by a model run. Re-running a number
  is the next Change that needs it.
- No move of weights or evidence under `build/`. The absorption Change renames
  `build/evidence/*/weights` to `build/runtime/models/` with its own checks.
- No absorption of `local-ai-evals` and no change to `agentic-workstation-notes`.
- No new runtime dependency in the package. It stays standard library only, like symphron.
- No rewrite of measurement logic. A script changes only where it must to move: its paths, its
  fixtures, its comments, its formatting and its lint.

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
fixtures/<name>.json            shared evaluation corpora, by name, read by several capabilities
src/local_models/
  core/                         paths, fixtures, catalog, pins, doctor, weights, evaluations
  capabilities/<capability>/    one package per capability; __init__ declares its evaluations
    scripts/                    measurement scripts, each run in its runtime's interpreter (D5)
  cli.py                        local-models doctor | verify | eval
tests/                          one test module per core module and per capability
docs/
  reference/capabilities/<capability>.md   the current conclusion for one capability
  reference/consumers.md        projects that may need a model but run none yet
  research/<capability>/<yyyy-mm-dd>-<topic>.md   dated measurements and surveys
  research/workstation/<yyyy-mm-dd>-retrospective.md   the daily retrospectives
  guides/                       running on this host (constraints, tickets, methods), weights
  decisions/                    dr-NNNN records; DR-0001 records this layout
  plans/                        dated plans
  governance/                   evidence rules
```

`docs/architecture/` is not created: the layering is this design and DR-0001, and a page there
joins when the shared-runtime model needs more than the running guide says. A capability that has
only a catalog entry (untested or omitted) has no reference page; its reason in the catalog is the
whole record.

The capability names are kebab-case on disk and snake_case as Python packages, the one
transformation a language requires. No page restates the catalog or the command: `catalog/` is read
as it is, and `local-models eval` with no names lists every evaluation, where it runs and whether it
needs a ticket.

### D3. The catalog is the single source of current state

The tables now in `coverage.md`, `consumers.md` and `models.md` become catalog entries. A reference
page per capability is prose about trade-offs and limits, and it cites catalog keys instead of
restating models and numbers. Each number a page cites names its evidence file, which keeps the
repository's existing evidence rule.

A consumer entry records where its pin lives (file and key) and who may load or unload the shared
runtime. It does not copy the pinned value: `doctor` reads it from that file. Copying it would make
two sources of one fact.

### D4. A small core behind few functions

`core` holds only what has a caller in this Change:

- `paths`: `REPO`, `BUILD`, `EVIDENCE`, `LOOSE`, `evidence(name)`, `tool_cache(name)` and
  `scripts(capability)`, as `bench/paths.py` did; `evidence` and `tool_cache` return strings, as the
  scripts use them.
- `fixtures`: `load(name)` for the JSON inputs under `fixtures/`.
- `catalog`: `load()` returning validated, frozen records; a runtime knows the command that starts
  its Python.
- `pins`: read the value at a consumer's declared file and key (plist, JSON, TOML, Python).
- `doctor` and `weights`: the read-only comparisons behind `doctor` and `verify`.
- `evaluations`: the two kinds of evaluation a capability declares (an in-process `Module` and a
  `Script`), whether this process runs inside a host ticket, and the command line of a script.

`paths` and `fixtures` are also imported by measurement scripts running in older interpreters, so
those two stay parseable by Python 3.11 (see D5). An evidence writer, metric helpers and model
clients were drafted and then left out: no evaluation in this Change calls them (D5).

### D5. Measurement scripts stay as they ran, and run in their runtime's interpreter

The package runs on 3.14 and its suite loads no model. 21 of the measurement scripts import a model
library directly (`mlx_audio`, `mlx_vlm`, `mflux`, `laya_apple`, `acestep`, `semble`, `torch`), and
those libraries live in interpreters from 3.11 to 3.14 that this repository does not own.

Each script is also the record of how its numbers were produced: the evidence under `build/` came
from that code. Rewriting a script without running it again would leave numbers whose producing code
no longer exists, and running all of them again is GPU work for days, not part of a layout change.

So the code has two kinds, told apart by place:

- Product code: `core`, the command, each capability's `__init__.py`, the judge sidecar a consumer
  runs, and the evaluation logic that calls no model. The suite exercises all of it.
- Measurement scripts: each capability's `scripts/`. A script keeps its logic; this Change changes
  only its paths, its imports of fixtures, its comments and its lint. `.gitattributes` marks
  `src/local_models/capabilities/*/scripts/**` as `ethos-role=tooling`, ETHOS's own way to exempt
  tooling from behavior coverage while keeping static analysis; ETHOS marks its `tools/**` the same
  way. A script imports only the standard library, its runtime's library, its sibling scripts and
  `local_models.core.paths` and `local_models.core.fixtures`, which therefore stay 3.11-parseable;
  `.config/checks/ruff/ruff.toml` formats all of these at py311.

`local-models eval <capability> <evaluation>` runs a script with the interpreter that
`catalog/runtimes.toml` names for it, so which Python runs what is declared once instead of in each
script's docstring.

Where an extension joins: when a capability is measured again, its script can move behind a process
boundary (an adapter in the runtime's interpreter exchanging JSON lines with 3.14 capability code
that scores and writes evidence), drop the helpers it copies, and gain tests. That is built per
capability when it is re-run, not here.

Alternatives considered. Rewriting every script behind such adapters now changes 5,000 lines that
nobody can run in this Change, and the suite would only prove the stubs. Lazy imports inside package
modules would put 3.11 constraints on the whole package. Adding the libraries as package dependencies
would pull torch and MLX into the suite and bind the package to one runtime's Python.

### D6. One command, three verbs

- `local-models doctor [--deep]`: read-only. It compares the host with the catalog: runtimes present
  at their declared versions with the module their scripts import loadable, each consumer's pin
  among the capability's chosen and alternative models, each file a consumer runs from this
  repository by path, and the shared-runtime settings each caller sends. `--deep` adds the weight
  hashes. Exit status 1 when anything differs.
- `local-models verify <package>`: recomputes the per-file sizes and hashes of one weights package
  against `catalog/weights/<package>.tsv`. This replaces the shell block in `docs/models.md`.
- `local-models eval <capability> <evaluation> [options]`: runs one evaluation, in process or as a
  script in its runtime's interpreter. A heavy evaluation refuses to start outside a host ticket
  (ETHOS sets `ETHOS_HOST_ADMISSION` in a ticket's child), so the command cannot bypass admission.
  The refusal exits 75 (`EX_TEMPFAIL`), apart from any evaluation's own statuses, and prints the
  queue command with this interpreter and `-m local_models.cli`, because the `local-models` script
  is on `PATH` only inside the repository's environment.

The current per-script arguments remain, as each evaluation's options.

### D7. The judge sidecar moves with its capability

`src/local_models/capabilities/instruction_extraction/judge.py` keeps the sidecar's interface: a
JSON request on standard input and one JSON answer on standard output, runnable as a file with the
standard library only. After this Change lands I send the symphron session the new path and the one
line to change. Until it changes the line, symphron's judge abstains, which is its designed failure;
the old file is not kept as a forwarding copy. `catalog/consumers.toml` declares symphron's
`[judge].args` as a run, so `doctor` reports that window instead of a match.

### D8. Language

Docs, code, comments, CLI output and commit messages are English. The shared corpora move from
`bench/fixtures.py` to `fixtures/` as UTF-8 JSON. Chinese stays where it is data: in fixtures, in a
script's own prompts, inputs and labels whose language is the measured property (they are part of
the record, D5), in the sidecar's prompt and the agreement phrases symphron sends, in commands quoted
as they were run, and in quotations of the owner's words inside dated research. Translating the docs keeps every fact,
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
`.config/checks/ruff/ruff.toml`; that file sets `per-file-target-version` to py311 for the scripts
and for `core/paths.py` and `core/fixtures.py`, so the formatter keeps syntax that older runtimes
parse (at py314 it rewrites `except (A, B):` to the 3.14-only `except A, B:`). Coverage starts with
a floor of 80 percent over product code; the scripts are omitted from it, as the gate omits
tooling. `.ethos/profile.toml` declares the proof's two code gates, `static` and `behavior`, with
ETHOS's own providers, which read these three carriers; the proof has no other code gate.

## Risks / Trade-offs

- [A moved script can break in a way no static check sees, such as a path it builds at run time] →
  The suite checks each script's file, runtime, Python 3.11 syntax and package imports, and each
  script is compiled with its runtime's interpreter once before landing. The first real run of each
  capability after landing is its acceptance, recorded in its research page.
- [Scripts keep duplicated helpers and no tests] → Accepted for this Change, because changing them
  without running them would leave numbers whose producing code no longer exists. D5 names where the
  shared evidence writer and clients join when a capability is measured again.
- [The sidecar path change leaves symphron abstaining until its config changes] → The symphron
  session gets the change the moment this lands. The cost is proposals missed in that window, not
  wrong ones.
- [Translation loses a qualification] → The independent review compares each translated page with
  its source.
- [The ACE-Step and ltx-2-mlx venvs were built under `~/qwen4-bench` and moved] → Their console
  scripts' shebangs name the old path, and ltx-2-mlx's editable install no longer resolves, so
  `video-generation generate` cannot start its command until that venv is rebuilt; `doctor` reports
  that runtime as absent until then. The command runs each
  interpreter directly, which works for ACE-Step. Rebuilding both venvs belongs to the absorption
  Change.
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

## Independent review (2026-12-17)

A reviewer who had not seen the Change read the whole diff, and a second compared each translated
page with its source. Each finding is answered in code or here:

- Answered in code and docs: the queue command and the refusal status (D6), `doctor`'s module and
  run checks (D6, D7), a hung interpreter, a non-table catalog entry, the `verify` spec's extra-file
  promise, plain imports and a 3.11 compile in the script check, stale usage lines and links, a
  hard-coded evidence path, guides that restated catalog values, and the reference pages whose
  numbers or qualifiers drifted from their research pages. Where a number's evidence file was not
  kept, the page now says it rests on the research page alone.
- Answered here: `alternatives` are the models a consumer may pin without `doctor` reporting it;
  not all are measured, and each reference page says which are. One field keeps this one meaning;
  a separate "pinnable" list would repeat most of it.
- Five translation slips were corrected; the reviewer found no number, date, version, path or owner
  quote lost.

## Open Questions

None that change the specs, the approach or the tasks.
