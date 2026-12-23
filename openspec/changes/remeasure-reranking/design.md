## Context

`local-models eval reranking recall` ran twice on 2026-12-23, each run alone in its host ticket:
the 202-passage set at 18:15 and the 20-passage set at 18:21. The evaluation reports the reranked
result only; it does not score the embedding's own order.

## Goals / Non-Goals

**Goals:** each number on the reference page has a file, and the page does not credit reranking
with what the embedding already does.

**Non-Goals:** changing the chosen model; measuring another reranker; changing the evaluation.

## Decisions

- **The embedding's order is scored from the kept candidates.** `retr_hard.json` holds the ordered
  top 20 of each question from 2026-12-09. Its rank-one score, 7 of 20, is the 35% that the
  2026-12-09 page reports, so the file is that run's order.
- **The two versions travel with this Change.** One of them is the release the measurement ran on,
  and a Change of their own would cost another full proof.

## Risks / Trade-offs

- Twenty questions are few. The page gives counts beside the percentages and claims no more than
  this set.
- The candidates of the new run were not saved, so the comparison question by question sets its
  reranked answers against the embedding order of 2026-12-09.
