## Why

On 2026-12-19 the owner ruled out tests that guard a past fix by asserting that a removed or
wrong thing is absent; a test states the behaviour it expects as a positive contract: an exact
closed set, a positive equality or an allow-list. The suite has 32 assertions of absence or
inequality (`not in`, `assert not`, `not any`, `!=`, `not ....exists()`). Some only guard an old
defect, others state a real contract in a weaker form that also passes on output nobody expects.

## What Changes

- Replace each absence or inequality assertion in the suite with the positive contract it stands
  for: the exact output, row, key set or directory listing; `is False` or the exact tuple for a
  predicate; an allow-list of the review page's unescaped template expressions in place of a
  pattern of forbidden ones.
- Delete the assertions that only repeat a positive equality already in the same test.
- Keep, unchanged, the tests that already state a positive contract (an empty string for an
  absent package, an exact list of kept rows) and the refusal tests that assert the refusal
  message with `pytest.raises(..., match=...)`.

## Capabilities

### New Capabilities

None: tests only; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

Tests only; no script, catalog entry or document changes. The files:

- `tests/capabilities/document_ocr/test_pipeline.py`
- `tests/capabilities/document_ocr/test_ocr_degraded.py`
- `tests/capabilities/document_ocr/test_reorder_regions.py`
- `tests/capabilities/audio_understanding/test_audio_understanding.py`
- `tests/capabilities/audio_understanding/test_audio_zh_sound.py`
- `tests/capabilities/speech_alignment/test_align_noisy.py`
- `tests/capabilities/video_generation/test_video_eval.py`
- `tests/capabilities/text_generation/test_llama_smoke.py`
- `tests/capabilities/text_generation/test_deeper_measurements.py`
- `tests/capabilities/multimodal_embedding/test_mmembed_eval.py`
- `tests/capabilities/instruction_extraction/test_live_replay.py`
- `tests/capabilities/instruction_extraction/test_review_page.py`
- `tests/capabilities/instruction_extraction/test_ledgers.py`
- `tests/capabilities/instruction_extraction/test_scoring.py`
- `tests/capabilities/instruction_extraction/test_judge.py`
- `tests/core/test_doctor.py`
- `tests/core/test_evaluations.py`
- `tests/capabilities/speech_recognition/test_asr_noise.py`
