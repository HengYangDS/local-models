## Why

`local-models doctor` on 2026-12-20 reported that the Ollama server at `http://127.0.0.1:11434`
runs 0.40.24 while `catalog/runtimes.toml` declares 0.40.22. The owner's version policy is the
latest stable release, and on 2026-12-20 the owner said 「用最新版」 ("use the latest version").
The catalog declares what the host runs.

## What Changes

- `catalog/runtimes.toml` declares Ollama 0.40.24, with a comment naming the earlier declaration
  the research pages were measured on.

## Capabilities

### New Capabilities

None: a declaration of the runtime the host runs; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `catalog/runtimes.toml`
