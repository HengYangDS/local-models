---
subject: local-models:research:reranking:reranking-measured-again
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/reranking.md
---

# Reranking measured again, with evidence kept (2026-12-23)

The [2026-12-09 measurement](reranking.md) kept its candidates but not its scores or
timings. Both of its reranking sets were run again on 2026-12-23. The scores are the same, and the
kept candidates show something the first page did not say: **on this set, after the 0.6B embedding,
reranking improves the first place. The top five had room for one more question only, and did not
change.**

## Results

| Set                                   | Order             | First place     | In the top five |
| ------------------------------------- | ----------------- | --------------- | --------------- |
| 202 passages, 182 of them distractors | Embedding only    | 7 of 20 (35%)   | 19 of 20 (95%)  |
| 202 passages, 182 of them distractors | Embedding, rerank | 13 of 20 (65%)  | 19 of 20 (95%)  |
| 20 passages, no distractors           | Rerank all 20     | 20 of 20 (100%) | 20 of 20 (100%) |

- Question by question on the 202-passage set, reranking put six right answers in first place that
  the embedding had not, and lost none.
- The right answer was in the embedding's top 20 for all 20 questions, so the shortlist never
  hid it.
- This says nothing about a weaker shortlist. On the same questions and passages on 2026-12-12 other
  embeddings left more room in the top five, and reranking after them was not measured:

  | Embedding               | Query form       | First place | In the top five |
  | ----------------------- | ---------------- | ----------- | --------------- |
  | `qwen3-embedding:0.6b`  | plain, as here   | 7 of 20     | 19 of 20        |
  | `qwen3-embedding:0.6b`  | with instruction | 8 of 20     | 19 of 20        |
  | `qwen3-embedding:8b`    | plain            | 8 of 20     | 16 of 20        |
  | `qwen3-embedding:8b`    | with instruction | 7 of 20     | 18 of 20        |
  | `multilingual-e5-small` | with prefix      | 9 of 20     | 15 of 20        |

| Set          | Reranking, median | Slowest question | Model load |
| ------------ | ----------------- | ---------------- | ---------- |
| 202 passages | 23 ms             | 1,023 ms         | 0.2 s      |
| 20 passages  | 23 ms             | 53 ms            | 0.2 s      |

The times leave out embedding the question. The evaluation prints the slowest question as `p95`,
because with 20 questions that index is the last one; the 509 ms of the 2026-12-09 page is the same
kind of figure. It does not record which question was the slowest, so the 1,023 ms is unexplained.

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
  `-2`, belongs to a ticket that was never admitted; it holds no result.
- `build/evidence/loose/retr_hard.json`, written on 2026-12-10 at 13:59 for the 2026-12-09 record,
  holds the embedding's ordered top 20 for each question. The embedding row of the first table is
  counted from it against the right answers in `fixtures/zh-passages.json`.
- `build/evidence/embed-hard-112435.out` holds the rank of the right answer for each embedding of
  2026-12-12.

## Unproved

- Twenty questions in one language on one self-made corpus are few; the counts say what happened
  here and no more.
- The order before reranking was not scored in the same run, as the
  [evidence rules](../../../governance/evidence.md) ask for a comparison. The new run built its own
  candidates and did not save them. The comparison assumes that they match the kept ones. The first
  run did rerank exactly the kept candidates and gave the same scores, and the embedding gave the
  same first place and top five again on 2026-12-12.
- The embedding got the bare question, while the
  [text-embedding page](../../../reference/capabilities/text-embedding.md) advises an instruction. Reranking that shortlist was not measured.
- No other reranker was measured in this run, and neither was `mmarco-minilm-l12`, the one
  Hindsight uses; it was run later, on 2027-01-02 ([mmarco](reranking-mmarco.md)).
