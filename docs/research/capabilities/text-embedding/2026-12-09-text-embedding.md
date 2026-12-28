---
subject: local-models:research:text-embedding:2026-12-09-text-embedding
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-embedding.md
---

# Text embedding: Qwen3-Embedding and e5-small (2026-12-09)

This page holds the text-embedding measurements of the 2026-12-09 measurement record. It is translated from section 6 of that record, the two text-embedding subsections: the run on Ollama and the hard-set retest added on 12-12. The Chinese original is in git history at docs/records/2026-12-09-测量记录.md.

## Text embedding on Ollama

20 short Chinese passages and 20 paraphrased queries (not using the passages' own wording); recall@1 and MRR were computed.

| Model                | recall@1    | MRR   | Dimensions | Encoding 20 passages          | Per query |
| -------------------- | ----------- | ----- | ---------- | ----------------------------- | --------- |
| qwen3-embedding:0.6b | 95% (19/20) | 0.975 | 1024       | 1.84 s (cold) / 0.23 s (warm) | 6 ms      |
| qwen3-embedding:8b   | 90% (18/20) | 0.950 | 4096       | 3.67 s (cold) / 1.43 s (warm) | 27 ms     |

On this set 0.6B beat 8B: both are close to the ceiling and differ by only 1 item, which is within noise. 0.6B is 4 times as fast and uses an order of magnitude less memory, so it is the better default on this host; 8B is worth it only when stronger semantics are needed. Adding an instruction prefix to the query (Qwen3's `Instruct: …\nQuery:` form) does not change the score on Ollama: the API ignores the `instruction` field in the request body, and the vectors with and without it are identical (checked on 12-12 with the same text: cosine similarity 1.0). The instruction can only go into the query text itself; retested that way on the hard set, 0.6B's hit rate did rise (see the next section).

## Hard-set retest (12-12)

The 20 questions above are easy: both models are close to the ceiling and cannot be told apart. This set uses instead 150 real Chinese search queries sampled by `hash(query)` from C-MTEB T2Reranking (dev, revision `76631901…`): each question comes with the positives and negatives that a search engine retrieved for it, and the candidate pool holds 2,316 passages. 4 of the 150 questions have no positive and cannot be scored; 146 remain after removing them. Per-question MAP is computed only over that question's own candidates (the T2Reranking protocol); the pooled metrics mix all candidates together and count other questions' candidates as irrelevant. Added to this are 20 near-synonym distractor questions: the questions of `embed_eval.py` plus 182 distractor passages that each differ by only one key fact (that script no longer exists; its questions and distractors are now in `fixtures/zh-passages.json`). All five variants ran back to back in one ticket (11:07:23–11:24:35Z).

| Variant               | hit@1 | MRR@10 | nDCG@10 | Per-question MAP | Near-synonym hit@1 / MRR | Query p50 | Encoding 2,518 passages |
| --------------------- | ----- | ------ | ------- | ---------------- | ------------------------ | --------- | ----------------------- |
| 8B with instruction   | 0.630 | 0.761  | 0.725   | 0.667            | 0.35 / 0.582             | 65 ms     | 766 s                   |
| 8B without            | 0.623 | 0.755  | 0.700   | 0.660            | 0.40 / 0.577             | 22 ms     | same as above           |
| 0.6B with instruction | 0.569 | 0.737  | 0.705   | 0.658            | 0.40 / 0.623             | 32 ms     | 168 s                   |
| 0.6B without          | 0.555 | 0.728  | 0.700   | 0.656            | 0.35 / 0.557             | 16 ms     | same as above           |
| e5-small (CPU)        | 0.610 | 0.752  | 0.692   | 0.658            | 0.45 / 0.589             | 5 ms      | 65 s                    |

Reading:

- On the hard set 8B leads: its hit@1 is 6.2 percentage points above 0.6B and its MRR 2.4 points higher; per-question MAP is only 0.9 points higher, because each question has few candidates and many positives, so MAP comes close to its ceiling easily. The old conclusion "0.6B beats 8B" holds only on the 20 easy questions.
- The instruction helps on 0.6B (hit@1 +1.4, near-synonym +5 points) and is almost neutral on 8B. The instruction is an English task sentence, and its gain on Chinese questions is limited; do not overstate it.
- e5-small has only 384 dimensions and encodes the whole batch in 65 seconds on CPU; its hit@1 of 0.610 falls between 0.6B and 8B, and it is the best on the near-synonym questions. Hindsight's memory retrieval uses exactly this model, and that choice holds up on the hard set.
- Cost: 8B took 766 seconds to encode the same passages, 4.6 times as long as 0.6B; its weights are 4.7 GB against 0.64 GB for 0.6B.

Unproved: a single run; T2Reranking was translated from an English retrieval set, and another dataset may not rank the models the same way; the near-synonym set has only 20 questions, so one question is 5 points; query latency was higher this time (0.6B at 32 ms against 6 ms in the old record), and other sessions were queuing tickets in the same period, which was not checked separately. Evidence `build/evidence/embed-hard-112435.out`, script `src/local_models/capabilities/text_embedding/scripts/embed_hard.py`.
