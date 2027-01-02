---
subject: local-models:research:reranking:reranking-mmarco
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/reranking.md
---

# Reranking with mmarco-minilm-l12 (2027-01-02)

The [2026-12-23 run](reranking-measured-again.md) measured the chosen `jina-reranker-v3-5` and
left `mmarco-minilm-l12` (`cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`, revision `1427fd65`), the
cross-encoder Hindsight uses, untested. On 2027-01-02 the same two sets were run through mmarco
with `local-models eval reranking recall --reranker mmarco`, each in its own host ticket: the
clean 20 passages, and the 202 passages with the top-20 shortlist of `qwen3-embedding:0.6b`
(plain) for `--hard`. The mmarco snapshot is loaded with transformers under the hindsight-embed
interpreter, on CPU.

## Results

| Set                  | Date       | Embedding only: 1st / top five | After rerank: 1st / top five | p50 / p95   |
| -------------------- | ---------- | ------------------------------ | ---------------------------- | ----------- |
| clean                | 2027-01-02 | not scored                     | 19/20 / not reported         | 49 / 182 ms |
| `--hard`, 0.6b plain | 2027-01-02 | 7/20 / 19/20                   | 11/20 / 19/20                | 56 / 71 ms  |

The jina rows on the same sets, from the earlier pages: clean 20/20 first; `--hard` after the
0.6b plain shortlist 13/20 first and 19/20 in the top five (2026-12-23, repeated on 2026-12-31
in ticket 79386 with the same counts; p50 20 ms, p95 42 ms).

- On the clean set mmarco put 19 of 20 right answers first. One question missed first place:
  「登录不上提示账号异常怎么办」 (p05), p16 ranked first instead of the target p05.
- On `--hard` the shortlist held 7 first places and 19 in the top five, the same embedding
  counts as the 2026-12-23 jina run. After mmarco 11 of 20 were first (jina 13) and 19 of 20
  stayed in the top five.
- The model loaded in 3.5 s on the clean set and 2.8 s on `--hard`.

## How it was run

Each run alone in a host ticket. Times are UTC+8; the tickets are not compared with the earlier
jina runs.

| Step     | Report                                       | Ticket | Queued   | Admitted | Released |
| -------- | -------------------------------------------- | ------ | -------- | -------- | -------- |
| clean    | `recall-mmarco-20270102.ticket.log.out`      | 13037  | 16:39:51 | 16:39:51 | 16:39:56 |
| `--hard` | `recall-mmarco-hard-20270102.ticket.log.out` | 13655  | 16:40:14 | 16:40:13 | 16:40:25 |

## Evidence

- `build/evidence/reranking/recall-mmarco-20270102.ticket.log.out` and `.ticket.log`;
  `recall-mmarco-hard-20270102.ticket.log.out` and `.ticket.log`, holding the rerank@1 (and for `--hard`,
  embed@1, embed@5, rerank@1 and rerank@5) lines, the load time and the missed questions.
- The jina rows are on [Reranking measured again (2026-12-23)](reranking-measured-again.md) and
  [Reranking after weaker shortlists (2026-12-31)](reranking-weaker-shortlists.md).

## Unproved

- Twenty questions in one language on one self-made corpus are few; the counts say what
  happened here and no more.
- Each set is one run. The jina and mmarco rows come from different days and tickets, so their
  latencies are not compared; p95 with 20 questions is the last of the sorted values.
- Only the default 0.6b plain shortlist was reranked with mmarco; the 8b and instruction
  shortlists were not.
