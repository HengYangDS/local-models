# Design

## Context

`catalog/consumers.toml` declares the keep-alive value each caller of the shared Ollama runner
sends: five settings read from Hindsight's plist keys and one read from `judge.py` `KEEP_ALIVE`.
`catalog/runtimes.toml [ollama]` marks the runtime `shared = true`. `local-models doctor`
currently reports only when declared callers send different values, so a single wrong value, or no
declared caller at all, passes. Ollama's runner takes the idle duration of the last request that
carries `keep_alive` (0.40.22 `server/sched.go:551-552`); the 2026-12-16 expiry watch in
`build/evidence/keepalive-watch/expires-20261216.log` saw a short Hindsight request shorten the
sidecar's 30 minutes to 5.

## Goals / Non-Goals

**Goals:**

- Every declared caller sends the same keep-alive, 15 minutes, the value the owner chose.
- The single value is declared in the catalog, and `doctor` reports a caller that deviates from
  it or a declaration set that is empty.

**Non-Goals:**

- `OLLAMA_MAX_LOADED_MODELS=1` and the server's own `OLLAMA_KEEP_ALIVE` setting; the committee
  kept both out of this decision.
- Changing the Hindsight plist and restarting the Hindsight API: the tool supply-chain session
  owns that configuration.
- Whether Ollama 0.40.24 keeps the 0.40.22 `keep_alive` rule; its source was not read.

## Decisions

- **D1 — One declared value on the shared runtime.** `Runtime.keep_alive` (string or `None`,
  default `None` so that an empty value cannot pass as absent) is read from
  `runtimes.toml [ollama] keep_alive = "15m"`. The catalog rejects a keep-alive value that is not
  a non-empty string, on a runtime not marked `shared`, or on a runtime that is not a server.
- **D2 — Doctor compares against the declared value.** In `doctor.consumers`, when a runtime
  declares `keep_alive`, each declared caller's `keep_alive` setting is compared with it, and the
  finding names the runtime, the declared value, and each deviating caller with its consumer
  name, pin key and value. A runtime that declares the value and that no consumer declares a
  caller for is a finding too, so removing the declarations cannot turn the check into a pass by
  default; a declared setting whose sources cannot be read is reported as unreadable only, not as
  missing. Settings without a declared value keep the present "callers send different values"
  check.
- **D3 — The sidecar keeps sending the value on both its load request and its judged call.**
  `KEEP_ALIVE` stays the one Python constant, now `15m`; the warm-up load and the judged call
  share it.

## Risks / Trade-offs

- The value lives in six sending places (five plist keys outside the repository and one constant
  in `judge.py`) and one declaration; a place missed in a later change makes `doctor` exit 1
  naming the caller. The plist change and this change land in the same batch so `doctor` is not
  left red between them.
- The runner stays loaded up to 15 minutes after a call instead of the 5-minute server default
  (about 20.4 GiB resident); the committee put the judged-proposal gain above that residency.

## Migration Plan

1. The tool supply-chain session sets the five Hindsight plist keys to `15m` and restarts the
   Hindsight API.
2. Land this change; `local-models doctor` exits 0 with no keep_alive difference.
