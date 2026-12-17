# Design

## Context

The capability-layout Change (DR-0001) fixed the measurement scripts to the code that produced
their recorded evidence: only paths, fixture imports, comments and lint changed. The scripts
therefore kept defects that an audit found on 2026-12-17: they are real, but most do not change
a recorded number. One does change a parser's behaviour on inputs the recorded run never
produced, and the recorded run's rows confirm its numbers stay the same.

The owner directed on 2026-12-17: decide independently, fix what should be fixed, from the whole
repository and at the essence, aiming at the ideal end state. This Change is the repair that
follows, separate from `absorb-local-ai-evals`, which is about content absorbed from another
repository.

The host's memory readings (swap in use and memory-pressure level) were copied into
`video_eval.py` and `music_eval.py`; the Hugging Face snapshot path was built in three places
(`pipeline.py`, `ocr_glm.py`, and the catalog's pin); sibling report paths were derived with
`str.replace` / `re.sub` without a guard, so a path whose name happened to match would be read
and then overwritten.

## Goals / Non-Goals

**Goals:**

- One owner for each fact the scripts shared: host readings, the pinned snapshot path, a sibling
  report path.
- Every defect the audit named is fixed at its root, not at the instance.
- Every fix has a test that fails when it breaks.
- The recorded evidence of earlier runs remains what the pages cite.

**Non-Goals:**

- Changing any measurement's method, re-running a measurement, or changing a recorded number.
- Rewriting the scripts' logic beyond the named defects.
- Deleting or editing `~/projects/local-ai-evals`.

## Decisions

- **D1 — The script-freeze rule is amended, not dropped.** DR-0001 says a script is rewritten
  only when its capability is measured again. The owner's 2026-12-17 direction amends this to
  allow repairs that remove a defect without changing how a number is computed; a repair that
  would change a computation is allowed only when the recorded run's raw rows prove every
  recorded number unchanged. DR-0001 gains a dated amendment saying so and naming this Change.
- **D2 — `local_models.core.host` owns the host's entry readings.** `SWAP_STOP_MIB`,
  `swap_used_mib()` and `pressure_level()` move there from the two scripts, unchanged in
  behaviour. The module is standard library only and parses as Python 3.11, because the scripts
  run in their runtime interpreters. `tool-survey "host memory readings module shared by
measurement scripts (swap and pressure sysctl)"` found no installed skill, library entry or
  CLI that provides it. Alternative: keep the copies; rejected because the same host rule then
  lives in two scripts.
- **D3 — `paths.derived` derives a sibling report name and refuses an unchanged one.** It
  applies the pattern and replacement, and exits with a message naming the path and pattern
  when the result equals the input. The video script's judge and listen paths and the music
  script's transcripts and rated paths call it. Alternative: check inside each script; rejected
  because the guard belongs to the derivation, which is a path fact.
- **D4 — `catalog.Model.snapshot()` owns the pinned snapshot path.** It combines the model's
  `id`, the revision the catalog pins and `HF_HUB_CACHE` (default `~/.cache/huggingface/hub`),
  refusing a model that declares no revision. `pipeline.py` delegates to it; `ocr_glm.py` calls
  it and refuses a missing directory, replacing a `glob` that took the last snapshot by name.
- **D5 — `pick_zh` scopes a denial to its clause.** The old parser checked a class word anywhere
  in the answer first, so "没有雨声" named rain and "不是狗叫，是警笛" named the dog; the
  `NEGATIONS` tuple was unused. The new parser splits the answer at punctuation, cuts each
  clause at its first denial word, looks for a class in what remains, and returns "nothing"
  when the answer contains a denial and names no surviving class. The recorded run
  (`build/evidence/audio/audio_zh_sound-142028.out`, 440 rows) has 111 denial answers, every
  one "没有其他声音" naming no class, so its recorded numbers are unchanged.
- **D6 — Each live-replay run has its own seconds ledger.** The first run of a day writes
  `seconds.jsonl`; a later run writes the next free `seconds-N.jsonl`. The early-abstention
  gate and the summary read only this run's ledger. Alternative: refuse a run when the file
  exists; rejected because `--same-as` deliberately replays a day's messages again.
- **D7 — The review page substitutes in one pass.** `render_cards.page` builds a value map and
  replaces all four placeholders in one `re.sub` call, so a message that contains `__KEY__` or
  `__LEVELS__` is data and not a placeholder.
- **D8 — The pipeline waits against a clock, not a count.** `pipeline.main` takes a `clock`
  (default `time.monotonic`) and stops when `READY_SECONDS` has elapsed or the server exits,
  printing the elapsed seconds. Alternative: keep counting one-second sleeps; rejected because
  the bound is a duration, and a test can then advance a fake clock.
- **D9 — Product modules refuse bad input instead of crashing or hand-parsing.** `score.py`
  prints a no-rows latency line and uses the single value for p90 when one row exists;
  `judge_items.py --check` accepts an empty source; `eval_set.boundary` refuses empty rows
  without the dead `added` condition; `project_items.py` and `proposals.py` parse with
  `argparse`; `judge.main` takes `argv`.
- **D10 — Self-test entry points move into the test suite.** `reorder_regions.py --selftest`
  and `symphron_samples.py --selftest` duplicated assertions that belong in tests; they are
  removed and their checks live in `tests/capabilities/document_ocr/test_reorder_regions.py`
  and `tests/capabilities/instruction_extraction/test_ledgers.py`. `symphron_samples`'s default
  output comes from `paths.evidence("symphron-samples")` rather than a relative path.
  `reorder_regions.py` prints each region's new and old box only under `--dry-run`; a real run
  prints one line per page and writes the audit file.
- **D11 — One sweep removes duplicate imports.** Fourteen measurement scripts imported `os` or
  `sys` twice at top level, or repeated the script-directory `sys.path.insert` a second time.
  The duplicates are removed; behaviour is unchanged.
- **D12 — The static check, `AGENTS.md` and the spec name the shared core modules.** A script
  may import `local_models.core.paths`, `fixtures`, `host` and `catalog`; each of the four
  parses as Python 3.11 and compiles in the oldest runtime. The `evaluations` spec gains the
  derived-path requirement.

## Risks / Trade-offs

- `pick_zh` now reads some answers differently than the 2026-12-10 script did. A future run
  will score differently on answers that mix a denial with a class word; the recorded run did
  not produce any, so no recorded number changes.
- Removing `--selftest` changes two scripts' command lines; no declared evaluation passes it.

## Migration Plan

No data moves. The Change lands as ordinary commits; the archived specs and DR-0001 carry the
amendment.

## Open Questions

None.

## Independent review (2026-12-17)

A reviewer who had not seen the Change read commit `c6fc096` and returned two Must fix findings
and one Nice to have. Each is answered in the files or here:

1. `ocr_degraded.py` defined `TRUTH` as a string and the new close-a-file fix called
   `TRUTH.read_text()`, which would crash the declared `document-ocr degraded` evaluation.
   `TRUTH` is now a `Path`, and `tests/capabilities/document_ocr/test_ocr_scripts.py` checks
   its type and that it reads as a path.
2. `project_items.py --check` divided by zero on an empty source and the write path wrote an
   empty file. The script now refuses an empty source with "no rows to project", and the
   scoring test covers both the check and the write path.
3. The new `ocr_glm.model_path()` had no behavioural test. The same OCR script test stubs PIL
   and the catalog, and shows the pinned snapshot path and the refusal when it is absent.

The reviewer also confirmed against the recorded 2026-10-12 sound run's 440 rows that the old
and new `pick_zh` agree on every row. After the review, a further sweep of the scripts closed
the six remaining unguarded file reads (`audio_analysis.py`, `audio_understanding.py`,
`align_real.py`, `asr_noise.py`, `asr_noise_analysis.py`, `asr_zh_analysis.py`).

No finding remains open.
