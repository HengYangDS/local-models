## Context

Retrospectives are history: what was done, decided and left open, with the evidence of the time.
The page follows the 2026-12-26 page's form and cites files under `build/`, which Git ignores, by
path and time.

## Goals / Non-Goals

**Goals:** the period from about 17:52 on 12-26 to about 06:22 on 12-27 is covered; each earlier
risk and open question is read again; each failure is traced to its cause, with the file its
correction lands in or why none can.

**Non-Goals:** rewriting an earlier page; changing a shared rule; editing the llama.cpp build or
its evidence under `build/`.

## Decisions

- **One page for the period.** The period contains one Change landed on `dev`
  (`record-dory2-llama-smoke`) and the local build and smoke run, which are not in Git; the page
  records both and marks what has no committed file.
- **Only facts with a file or a log are stated as facts.** Session-only observations are marked as
  the cause the session found, not as a logged reading.

## Risks / Trade-offs

- The build and the smoke run are local artifacts under `build/`; the page says what would be
  lost if that tree were cleared.
