## Context

Retrospectives are history: what was done, decided and left open, with the evidence of the time.
The page follows the 2026-12-20 page's form and cites files under `build/`, which Git ignores,
by path and time.

## Goals / Non-Goals

**Goals:** the period from 04:50 on 12-20 to the afternoon of 12-23 is covered; each earlier risk
is read again; each failure and repeated piece of work is traced to its cause, with the file its
correction lands in or why none can.

**Non-Goals:** one page for each missed day; rewriting an earlier page.

## Decisions

- **One page for the whole period.** The rule covers a missed day by the next retrospective, not
  by a catch-up.
- **A habit, not a scheduled job, for `doctor`.** It reads this host, so it cannot join
  `mise run check`, which must give the same answer on any machine. A scheduled task would be one
  more thing to keep for a check that takes seconds and matters only on days with work here.

## Risks / Trade-offs

- A habit can be skipped. The next retrospective reads `doctor` again, so a skipped day costs at
  most the time until then.
