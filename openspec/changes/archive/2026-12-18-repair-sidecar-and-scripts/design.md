# Design

## Context

The 2026-12-17 reviews (ponytail audit and open-code-review) found the P0 defects listed in the
proposal. The online judge sidecar runs on every symphron message: a crash or a wrong answer
loses a proposal or records a wrong one. The measurement scripts produced the numbers the
capability pages publish, and the replaced ones in `docs/` still cite them. The long-running
evaluations spend tens of minutes on the GPU before the last write, and a few defaults delete or
overwrite paths chosen by their arguments.

## Goals / Non-Goals

**Goals:**

- Every model failure, malformed answer or invalid reply becomes the existing `ambiguous`
  abstention with a reason, and the sidecar exits 0.
- A failed model call is never counted as a judgment; a resumed batch retries it.
- Every fixed measurement reports the quantity its label names, with a model-free test for the
  parsing and measuring function.
- A finished row survives a failure at the next step; a destructive default names and checks its
  target before deleting or overwriting.

**Non-Goals:**

- Catalog pins, doctor checks, documentation single-sourcing and toolchain fixes (P1–P3 of the
  2026-12-17 plan).
- Changing a measurement's method where the method itself is sound; only the reported quantity,
  parsing and defaults change.
- Adding new capabilities or models.

## Decisions

- **D1 — One guard around the model call and validation.** `decide` catches the model call and
  `validate` together; any exception other than the explicit `NotReady` and timeout becomes
  `ambiguous` with `model call failed: <type>: <message>`, and a shape error in the answer is an
  abstention (`invalid answer: ...`). The sidecar's contract stays "answer one JSON object, exit
  0".
- **D2 — The form heading is stripped, not split on a word.** The rendered reply form is
  written by symphron's control widget, not by `render_cards.py`; its heading is `## 决定` and
  each question keeps the word 决定 inside its own text. `judge.FORM_HEADING` matches the
  Markdown heading line that precedes the question (any text, then `#+ 决定`) and removes only
  that heading, so "这个决定是谁做的？" arrives whole. Only the verdict phrases the form writes
  are accepted as an answer; ordinary prose falls through to the model.
- **D3 — `judge_items` records failed calls separately and retries them.** A row whose
  `abstain_reason` starts with `model call failed` is not added to `done`; on resume it is judged
  again. Each judged row keeps the same output shape; the request seconds are already stored in
  `seconds`. Consumers read one row per sample (`ledgers.one_per_sample`): the last non-failed
  row, or the last row when every call failed, so a retried message is counted once by
  `score.py` (plain and `--by safety`) and `proposals.py`.
- **D4 — `read_jsonl` splits only on `\n`.** `str.splitlines()` splits on U+2028, U+2029 and
  U+0085, which appear in message text; the JSONL contract is one object per line.
- **D5 — Script fixes stay inside each script's existing functions.** Where a parsing or metric
  function is embedded in `main`, it is moved to a module-level function so a test can call it;
  the CLI stays the same. Tests live in `tests/capabilities/<capability>/` and import the script
  module under its declared filename.
- **D6 — Durability is an append-only JSONL side file, summary derived from it.** A long run
  creates its output directory before the first model call, appends one JSON row per finished
  item to a side file named with the run's timestamp, and writes its report from the
  accumulated rows when it ends or fails, so a failure at the next item keeps every finished
  row on disk. A later run starts a new side file; it does not resume from an earlier one.
- **D7 — Destructive defaults carry a marker.** The live replay writes a marker file in the
  target it creates and refuses to delete an existing target without that marker; reorder
  regions writes to a new output by default and refuses `output == input`. `--check` paths
  delete nothing.
- **D8 — Re-runs are dated evidence.** After the fixes, the affected evaluations are re-run on
  the same fixtures; capability pages and dated research pages state the new number, the date
  and the correction, while the old measurement stays in `build/evidence/` as history.

## Risks / Trade-offs

- Re-running measurements takes GPU time and host-admission tickets; scripts whose defect only
  changes a label or a file name (for example a tag prefix) may be re-verified by a focused test
  instead when a full re-run adds no information. Each re-run decision is recorded in the task.
- Retrying failed calls on resume can repeat a slow failing call; bounded by the batch's existing
  `--stop-after-slow` and the caller's limit.
- Escaping the review page's interpolations changes the page's DOM for labels that contain HTML;
  the tests assert a script tag can no longer be injected.

## Migration

No data migration. Existing ledgers and judged rows remain readable: the `done` set on resume
ignores rows whose `abstain_reason` starts with `model call failed`, so an older output file
re-judges those rows once and appends new rows beside them.
