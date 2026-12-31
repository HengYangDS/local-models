---
subject: local-models:research:reranking:reranking-weaker-shortlists
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/reranking.md
---

# Reranking after weaker shortlists (2026-12-31)

The [2026-12-23 run](reranking-measured-again.md) reranked the top-20 shortlist of
`qwen3-embedding:0.6b` with the bare question and noted that a weaker shortlist was not tested.
The 2026-12-12 embedding run had shown that `qwen3-embedding:8b` left fewer right answers in the
top five (16 of 20 plain, 18 of 20 with the instruction) than the 0.6b model. On 2026-12-31 the
reranker was run over the top-20 shortlists the 8b model builds, plain and with the instruction,
and over the 0.6b model's shortlist with the instruction. Each run counted the embedding's own
first place and top five from its shortlist before reranking.

## Results

20 questions over the same 202 passages (20 targets and 182 near distractors). Each row is one
host ticket; the 2026-12-23 row is from the earlier page and its ticket is not compared with
these.

| Shortlist (top 20)               | Date       | Embedding only: 1st / top five | After rerank: 1st / top five | p50 / p95     |
| -------------------------------- | ---------- | ------------------------------ | ---------------------------- | ------------- |
| `qwen3-embedding:0.6b`, plain    | 2026-12-23 | 7/20 / 19/20                   | 13/20 / 19/20                | 23 / 1,023 ms |
| `qwen3-embedding:0.6b`, instruct | 2026-12-31 | 8/20 / 19/20                   | 12/20 / 19/20                | 24 / 68 ms    |
| `qwen3-embedding:8b`, plain      | 2026-12-31 | 8/20 / 16/20                   | 12/20 / 19/20                | 43 / 183 ms   |
| `qwen3-embedding:8b`, instruct   | 2026-12-31 | 7/20 / 18/20                   | 12/20 / 20/20                | 35 / 231 ms   |

- After the 8b plain shortlist, reranking put 3 more right answers in the top five (16 to 19)
  and 4 more first (8 to 12). After the 8b instruction shortlist, 2 more in the top five (18 to 20) and 5 more first (7 to 12). After the 0.6b instruction shortlist, 4 more first (8 to 12)
  and the top five stayed at 19.
- Reranking after all three weaker shortlists gave 12 of 20 first and 19 or 20 of 20 in the top
  five, against 13 and 19 after the 0.6b plain shortlist.
- The embedding counts match the 2026-12-12 table for the same query forms: 0.6b instruction 8
  and 19, 8b plain 8 and 16, 8b instruction 7 and 18.
- The default run (0.6b plain) was repeated on 2026-12-31 in ticket 79386 (queued 14:42:26,
  admitted 14:53:17, released 14:53:23): embedding only 7/20 and 19/20, after rerank 13/20 and
  19/20, p50 20 ms and p95 42 ms, the same counts as 2026-12-23.

## How it was run

`local-models eval reranking recall --hard --embed <model>` (and `--instruct`), each alone in a
host ticket. Times are UTC+8; the tickets are not compared with each other.

| Step                  | Report                                  | Ticket | Queued   | Admitted | Released |
| --------------------- | --------------------------------------- | ------ | -------- | -------- | -------- |
| 8b, plain             | `recall-hard-8b-20261231.out`           | 52320  | 13:36:07 | 14:11:20 | 14:11:35 |
| 8b, instruct          | `recall-hard-8b-instruct-20261231.out`  | 24342  | 14:11:37 | 14:19:28 | 14:19:48 |
| 0.6b, instruct        | `recall-hard-06b-instruct-20261231.out` | 49465  | 14:19:51 | 14:36:07 | 14:36:14 |
| 0.6b, plain (default) | `recall-hard-default-20261231.out`      | 79386  | 14:42:26 | 14:53:17 | 14:53:23 |

Reranker `jinaai/jina-reranker-v3.5-mlx` at revision `3dd4ac90`; embeddings through Ollama.

## Evidence

- `build/evidence/reranking/recall-hard-8b-20261231.out` and `.ticket.log`;
  `recall-hard-8b-instruct-20261231.out` and `.ticket.log`; and
  `recall-hard-06b-instruct-20261231.out` and `.ticket.log`; and
  `recall-hard-default-20261231.out` and `.ticket.log`, each holding the embed@1, embed@5,
  rerank@1 and rerank@5 lines.
- 2026-12-23: `build/evidence/reranking/recall-hard-20261223-2.out`. 2026-12-12 embedding ranks:
  `build/evidence/embed-hard-112435.out`.

## Unproved

- Twenty questions in one language on one self-made corpus are few; the counts say what
  happened here and no more.
- `multilingual-e5-small` was not reranked: Ollama does not serve it on this host, and the
  script builds shortlists through Ollama.
- p95 with 20 questions is the last of the sorted values; the runs are separate tickets, so
  latencies are not compared between them.
