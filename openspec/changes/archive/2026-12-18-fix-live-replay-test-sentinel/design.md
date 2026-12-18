# Design

## Context

See proposal.md - Why. The assertion fails only when the interpreter path contains the fake
command string, which the ETHOS proof's scratch venv under `/var/folders/` does.

## Goals / Non-Goals

- Goal: the assertion fails when the old `[judge]` command survives, whatever interpreter runs
  the test.
- Non-goal: changing `scratch_home` or any sidecar behavior.

## Decisions

- **Sentinel, not a common word.** The fake command becomes `stale-judge` and the
  assertion tests that string. It cannot appear in `sys.executable`, so the test checks only
  the rewritten table.

## Risks / Trade-offs

- None material; the test still fails if `scratch_home` keeps the old command.

## Migration Plan

Revert the test change to undo.
