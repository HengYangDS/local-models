## Context

`local-models eval reranking recall --reranker mmarco --hard` ran on 2027-01-02 with
`--embed qwen3-embedding:8b` (ticket 53808), with `--embed qwen3-embedding:8b --instruct`
(ticket 54111) and with `--instruct` alone (ticket 54486), each in its own host ticket.

## Goals / Non-Goals

**Goals:** put the three shortlists on the mmarco page beside the 0.6B plain one.

**Non-Goals:** repeating jina; new queries or shortlists.

## Decisions

- **The jina rows for these shortlists are cited from the 2026-12-31 page**, not rerun.

## Risks / Trade-offs

One run per shortlist; 20 questions on one self-made corpus.
