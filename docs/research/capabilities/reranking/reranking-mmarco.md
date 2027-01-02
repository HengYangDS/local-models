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
cross-encoder Hindsight uses, untested. On 2027-01-02 the same sets were run through mmarco
with `local-models eval reranking recall --reranker mmarco`, each in its own host ticket: the
clean 20 passages, the 202 passages with the top-20 shortlist of `qwen3-embedding:0.6b`
(plain), and then the three other shortlists of the [2026-12-31 page](reranking-weaker-shortlists.md):
`qwen3-embedding:0.6b` with the instruction, and `qwen3-embedding:8b` plain and with the
instruction. The mmarco snapshot is loaded with transformers under the hindsight-embed
interpreter, on CPU.

## Results

| Set                     | Date       | Embedding only: 1st / top five | After rerank: 1st / top five | p50 / p95   |
| ----------------------- | ---------- | ------------------------------ | ---------------------------- | ----------- |
| clean                   | 2027-01-02 | not scored                     | 19/20 / not reported         | 49 / 182 ms |
| `--hard`, 0.6b plain    | 2027-01-02 | 7/20 / 19/20                   | 11/20 / 19/20                | 56 / 71 ms  |
| `--hard`, 0.6b instruct | 2027-01-02 | 8/20 / 19/20                   | 11/20 / 19/20                | 61 / 75 ms  |
| `--hard`, 8b plain      | 2027-01-02 | 8/20 / 16/20                   | 11/20 / 19/20                | 58 / 191 ms |
| `--hard`, 8b instruct   | 2027-01-02 | 7/20 / 18/20                   | 11/20 / 19/20                | 66 / 79 ms  |

The jina rows on the same sets, from the earlier pages: clean 20/20 first; `--hard` after the
0.6b plain shortlist 13/20 first and 19/20 in the top five (2026-12-23, repeated on 2026-12-31
in ticket 79386 with the same counts; p50 20 ms, p95 42 ms), and after the 0.6b instruct, 8b
plain and 8b instruct shortlists 12/20 first, with 19, 19 and 20 of 20 in the top five.

- On the clean set mmarco put 19 of 20 right answers first. One question missed first place:
  「登录不上提示账号异常怎么办」 (p05), p16 ranked first instead of the target p05.
- Across the four shortlists mmarco put 11 of 20 first and 19 of 20 in the top five each time;
  jina put 13, 12, 12 and 12 of 20 first and 19, 19, 19 and 20 of 20 in the top five.
- On the 8b plain shortlist mmarco raised the top-five count from 16 to 19 and the first places
  from 8 to 11; on 8b instruct from 18 to 19 and from 7 to 11. On the two 0.6b shortlists the
  top-five count stayed 19 and the first places rose from 7 and 8 to 11.
- The embedding counts in this run match the 2026-12-31 table for the same query forms (0.6b
  plain 7 and 19, 0.6b instruct 8 and 19, 8b plain 8 and 16, 8b instruct 7 and 18).
- The model loaded in 3.5 s on the clean set and 2.8 s (0.6b plain), 3.1 s (0.6b instruct),
  3.7 s (8b plain) and 3.1 s (8b instruct) on the four `--hard` shortlists.

## How it was run

Each run alone in a host ticket. Times are UTC+8; the tickets are not compared with the earlier
jina runs.

| Step                    | Report                                                    | Ticket | Queued   | Admitted | Released |
| ----------------------- | --------------------------------------------------------- | ------ | -------- | -------- | -------- |
| clean                   | `recall-mmarco-20270102.ticket.log.out`                   | 13037  | 16:39:51 | 16:39:51 | 16:39:56 |
| `--hard`, 0.6b plain    | `recall-mmarco-hard-20270102.ticket.log.out`              | 13655  | 16:40:14 | 16:40:13 | 16:40:25 |
| `--hard`, 8b plain      | `recall-mmarco-hard-8b-20270102.ticket.log.out`           | 53808  | 17:07:24 | 17:07:23 | 17:07:40 |
| `--hard`, 8b instruct   | `recall-mmarco-hard-8b-instruct-20270102.ticket.log.out`  | 54111  | 17:07:45 | 17:07:45 | 17:08:00 |
| `--hard`, 0.6b instruct | `recall-mmarco-hard-06b-instruct-20270102.ticket.log.out` | 54486  | 17:08:06 | 17:08:06 | 17:08:21 |

## Evidence

- `build/evidence/reranking/recall-mmarco-20270102.ticket.log.out` and `.ticket.log`;
  `recall-mmarco-hard-20270102.ticket.log.out`; `recall-mmarco-hard-8b-20270102.ticket.log.out`;
  `recall-mmarco-hard-8b-instruct-20270102.ticket.log.out`;
  `recall-mmarco-hard-06b-instruct-20270102.ticket.log.out` and the `.ticket.log` beside each,
  holding the rerank@1 (and for `--hard`, embed@1, embed@5, rerank@1 and rerank@5) lines, the
  load time and the missed questions.
- The jina rows are on [Reranking measured again (2026-12-23)](reranking-measured-again.md) and
  [Reranking after weaker shortlists (2026-12-31)](reranking-weaker-shortlists.md).

## Unproved

- Twenty questions in one language on one self-made corpus are few; the counts say what
  happened here and no more.
- Each set is one run. The jina and mmarco rows come from different days and tickets, so their
  latencies are not compared; p95 with 20 questions is the last of the sorted values.
- Each shortlist is one run; the embedding counts match the 2026-12-31 runs, but the shortlists
  themselves were rebuilt through Ollama and not kept.
