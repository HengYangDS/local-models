## Why

The second `answer-score` run on 2026-12-19
(`build/evidence/text-generation/answer-score-20261218-225500.rows.jsonl`) scored three answers
below what they deserve. The Q8 llama.cpp package's math answer concludes that 3^100 ends in 1
and then checks its cycle against 3^7 ("2187 的个位确实是 7"); the rubric read that last claim
and failed the answer. The Ollama q4_K_M package's code answer gives a correct guarded `chunk`
and ends with a one-line version inside a Markdown quote; the rubric read the quoted fence with
its `> ` markers left in, the source failed to parse, and all six code checks failed. The third,
the same Ollama package's math answer, is a real failure: it spent the 2048-token cap on
reasoning and returned no answer.

## What Changes

- The units-digit check reads the last claim that names the exponent 100 on its own line since
  the previous claim, and falls back to the last claim when no claim names it.
- Code extraction removes Markdown quote markers at line starts before it reads fenced blocks;
  a `>>>` doctest prompt is kept.

## Capabilities

### New Capabilities

None: a fix to a rubric; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/text_generation/scripts/answer_rubric.py`
- `tests/capabilities/text_generation/test_answer_rubric.py`
