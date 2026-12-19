## Context

Retrospectives are history: what was done, decided and left open on a day, with the evidence of
that day. They follow the form of the 2026-12-16 page and cite the evidence files under
`build/evidence/`, which Git ignores.

## Goals / Non-Goals

**Goals:** each day with work since 2026-12-16 is covered by a recorded retrospective; each
correction names the file it lands in; the earlier page's risks are read again against current
evidence.

**Non-Goals:** a retrospective for each of 2026-12-18 and 2026-12-19 separately. The rule asks
for one at the first safe boundary after the date changes, covering the period since the last one,
and a missed day is covered by the next one rather than written afterwards.

## Decisions

- **The 2026-12-17 draft is recorded, not rewritten.** It is that day's own account; the 12-19 page
  says what became of its risks. Its Chinese quotations of the 12-16 page's root causes are
  replaced by that page's English headings, as the repository's language rule asks, and the
  owner's words keep their Chinese with an English rendering beside them.
- **The rule is widened where it lives.** The correction for building requests on an assumed
  behaviour goes into the existing rule in `AGENTS.md` rather than a new rule beside it.
- **The page was read before it was recorded.** A reader who had not seen it checked it against
  the repository and its evidence and reported thirteen findings, five of them fidelity errors:
  - a commit named for code it did not hold;
  - a correction described as done before it was made;
  - a measurement described as made when only the script supported it;
  - a reading inferred from a successful load;
  - two of the 12-17 page's risks left out.

  Each is answered on the page.

## Risks / Trade-offs

- The 2026-12-19 page describes a Change, `nemotron-evaluations`, that had not landed when it
  was written. Its commits are named on the lane branch, and the page says so.
