## Why

The callers of the shared Ollama runner send different keep-alive values. Hindsight's five
`*_EXTRA_BODY` entries in `~/Library/LaunchAgents/io.vectorize.hindsight.api.plist` send 15m, 5m,
5m, 5m and 60s, and the symphron judge sidecar (`judge.py` `KEEP_ALIVE`) sends 30m. Ollama gives
the runner the idle duration of the last request that carries `keep_alive` (0.40.22
`server/sched.go:551-552`; a 2026-12-16 expiry watch saw a Hindsight request shorten the sidecar's
30 minutes to 5), so the sidecar's 30 minutes no longer hold after a Hindsight call, and
`local-models doctor` reports the six values as different. A five-seat committee convened by the
owner on 2026-12-20 recommended one value, 15 minutes, sent by every caller with the catalog
declaring it; the owner chose that plan the same day.

## What Changes

- The symphron sidecar's `KEEP_ALIVE` becomes `15m`.
- `catalog/runtimes.toml [ollama]` declares `keep_alive = "15m"`, the one value every declared
  caller of the shared runtime sends.
- `local-models doctor` compares each declared caller's keep-alive with the declared value and
  reports a caller that sends another value, or a declared value that no caller declares.
- The host-check specification states the declared-value comparison.
- The guide and the capability page that describe the keep-alive conflict say the callers send
  the same value.

The five Hindsight plist values are set to 15m by the session that owns that configuration, in the
same batch.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `host-check`: the shared-runtime settings requirement gains the declared-value comparison.

## Impact

- `src/local_models/capabilities/instruction_extraction/judge.py`
- `src/local_models/core/catalog.py`
- `src/local_models/core/doctor.py`
- `catalog/runtimes.toml`, `catalog/consumers.toml`
- `openspec/specs/host-check/spec.md`
- `docs/guides/running-on-this-host.md`, `docs/reference/capabilities/instruction-extraction.md`
- `tests/core/test_doctor.py`, `tests/core/test_catalog.py`
- outside the repository: `~/Library/LaunchAgents/io.vectorize.hindsight.api.plist` (five
  `keep_alive` keys) and the Hindsight API restart
