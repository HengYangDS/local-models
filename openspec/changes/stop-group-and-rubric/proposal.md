## Why

The first `answer-score` run on 2026-12-19 (`build/evidence/text-generation/answer-score-20261218-214239.rows.jsonl`)
answered all eight cases and then crashed while stopping `llama-server`: `os.killpg(pid, 0)`
raised `PermissionError`, so no summary was written. On macOS a process group whose only member
is an exited leader that has not been reaped answers `EPERM`, not `ESRCH`. The same rows showed
two rubric errors: both Qwen4 packages answered that the units digit of 3^100 is 1, which is
correct, and the rubric checked for 7; and both raised `ValueError` for `n <= 0`, a deliberate
guard the rubric scored as a failure.

## What Changes

- `stop_group` reaps an exited leader when the group answers `PermissionError` and asks again,
  in one helper used for the first `SIGTERM`, the liveness check and the `SIGKILL`.
- The math check passes on a units-digit claim of 1.
- The `zero` and `negative` code checks pass when `chunk` returns `[]` or raises its own
  `ValueError`; the `ValueError` that `range()` raises for a zero step still fails.
- An independent review of the three changes since 8b17c64 found eighteen defects, seventeen in
  the new evaluations and one in a rewritten test; each is answered here, as the design lists.

## Capabilities

### New Capabilities

None: a fix to a shared helper and a rubric; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/core/host.py`
- `src/local_models/capabilities/text_generation/scripts/answer_rubric.py`
- `src/local_models/capabilities/text_generation/scripts/llama_reasoning.py`
- `src/local_models/capabilities/text_generation/scripts/llama_smoke.py`
- `src/local_models/capabilities/text_generation/scripts/llama_longctx.py`
- `src/local_models/capabilities/text_generation/scripts/answer_score.py`
- `tests/core/test_host.py`
- `tests/capabilities/text_generation/test_llama_smoke.py`
- `tests/capabilities/instruction_extraction/test_live_replay.py`
- `tests/capabilities/text_generation/test_deeper_measurements.py`, split by job into
  `tests/capabilities/text_generation/conftest.py`,
  `tests/capabilities/text_generation/test_answer_rubric.py`,
  `tests/capabilities/text_generation/test_llama_longctx.py`,
  `tests/capabilities/text_generation/test_llama_reasoning.py` and
  `tests/capabilities/text_generation/test_answer_score.py`, because the file passed the
  repository's 500-line limit
