## Context

Ollama runs as the Ollama application, which updates itself; the repository declares the version
`local-models doctor` compares with the server's `/api/version` answer. Research pages, the host
guide and code comments name 0.40.22 where they record behaviour observed on it or the version the
measurements ran on; those are dated records and stay as they are.

## Goals / Non-Goals

**Goals:** `local-models doctor` reports no runtime version difference for Ollama; the catalog is
the one place the current version is declared.

**Non-Goals:** checking whether 0.40.25 changed the `keep_alive` behaviour recorded for 0.40.22, or
re-measuring anything on 0.40.25.

## Decisions

- **Declare the version the host runs (0.40.25).** `/api/version` returns 0.40.25 and the installed
  `ollama --version` reports 0.40.25 (read on 2026-12-20). Whether 0.40.25 changed the
  `keep_alive` behaviour recorded for 0.40.22 is not checked here; the callers now all send 15m
  and `doctor` checks that.

## Risks / Trade-offs

- The application can update again without a Change; `doctor` reports the difference again, and
  the next update is declared the same way.
