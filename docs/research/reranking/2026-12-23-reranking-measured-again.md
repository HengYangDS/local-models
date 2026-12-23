---
subject: local-models:research:reranking:2026-12-23-reranking-measured-again
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/reranking.md
---

# Reranking measured again, with evidence kept (2026-12-23)

The [2026-12-09 measurement](2026-12-09-reranking.md) kept its candidates but not its scores or
timings. Both of its reranking sets were run again on 2026-12-23. The scores are the same, and the
kept candidates show something the first page did not say: **reranking improves the first place,
not the top five.**

## Results

| Set                                   | Order             | First place     | In the top five |
| ------------------------------------- | ----------------- | --------------- | --------------- |
| 202 passages, 182 of them distractors | Embedding only    | 7 of 20 (35%)   | 19 of 20 (95%)  |
| 202 passages, 182 of them distractors | Embedding, rerank | 13 of 20 (65%)  | 19 of 20 (95%)  |
| 20 passages, no distractors           | Rerank all 20     | 20 of 20 (100%) | not scored      |

- Question by question on the 202-passage set, reranking put six right answers in first place that
  the embedding had not, and lost none.
- The right answer was in the embedding's top 20 for all 20 questions, so the shortlist never
  hid it.
- For a caller that reads only the first result, reranking helps. For one that hands the first
  five to a model, this set shows no gain.

| Set          | Median per question | Slowest question | Model load |
| ------------ | ------------------- | ---------------- | ---------- |
| 202 passages | 23 ms               | 1,023 ms         | 0.2 s      |
| 20 passages  | 23 ms               | 53 ms            | 0.2 s      |

The evaluation prints its last column as `p95`; with 20 questions that index is the slowest one.
The 2026-12-09 page's 509 ms is the same kind of figure.

## How it was run

- `local-models eval reranking recall`, with `--hard` for the 202 passages. Each run was alone in
  its host ticket: admitted 18:15:05 and released 18:15:13, and 18:21:22 to 18:21:25 (UTC+8).
- Interpreter: hindsight-embed 1.4.1, upgraded at 18:12 that day, with mlx 0.32.4 and mlx-lm
  0.32.2.
- Reranker: `jinaai/jina-reranker-v3.5-mlx` at revision `3dd4ac90`. Embedding:
  `qwen3-embedding:0.6b` through Ollama, image `ac6da0dfba84`.

## Evidence

- `build/evidence/reranking/recall-hard-20261223-2.out` and `recall-clean-20261223.out`, with the
  ticket times in the `.ticket.log` file of the same name. `recall-hard-20261223.out`, without the
  `-2`, is a ticket that ended with its application before it was admitted; it holds no result.
- `build/evidence/loose/retr_hard.json` holds the embedding's ordered top 20 for each question,
  from 2026-12-09. The embedding rows above are counted from it against the right answers in
  `fixtures/zh-passages.json`.

## Unproved

- Twenty questions in one language on one self-made corpus are few; the counts say what happened
  here and no more.
- The new run built its own candidates and did not save them. The question-by-question comparison
  assumes that they match those of 2026-12-09, which the equal scores support and do not prove.
- No other reranker was measured, and neither was `mmarco-minilm-l12`, the one Hindsight uses.
