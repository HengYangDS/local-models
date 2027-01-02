## Context

`local-models eval reranking recall --reranker mmarco` was run on the clean 20-passage set
(ticket 13037) and on the 202-passage `--hard` set with the 0.6B plain top-20 shortlist
(ticket 13655), each in its own host ticket on 2027-01-02.

## Goals / Non-Goals

**Goals:** record what mmarco scored on the same sets as jina, with its tickets and limits.

**Non-Goals:** a back-to-back comparison in one ticket; repeats; changing the evaluation.

## Decisions

- **The jina rows stay as they are and are cited from the earlier pages**, not rerun; the two
  rerankers were measured on different days and their latencies are not compared.

## Risks / Trade-offs

One run per set; 20 questions on one self-made corpus.
