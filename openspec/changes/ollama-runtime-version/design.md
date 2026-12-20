## Context

Ollama runs as the Ollama application, which updates itself; the repository declares the
version `local-models doctor` compares with the server's `/api/version` answer. Research pages,
the host guide and a code comment name 0.40.22 where they record behaviour observed on it or
the version the measurements ran on; those are dated records and stay as they are.

## Goals / Non-Goals

**Goals:** `local-models doctor` reports no runtime version difference for Ollama; the catalog
is the one place the current version is declared.

**Non-Goals:** the `keep_alive` conflict between Hindsight and symphron, which is a separate
decision for the owner; re-measuring anything on 0.40.24.

## Decisions

- **Declare the version the host runs (0.40.24).** The owner said to use the latest version;
  0.40.24 is what the installed application and `ollama --version` report. Whether 0.40.24
  changed the `keep_alive` behaviour recorded for 0.40.22 is not checked here.

## Risks / Trade-offs

- The application can update again without a Change; `doctor` reports the difference again,
  and the next update is declared the same way.
