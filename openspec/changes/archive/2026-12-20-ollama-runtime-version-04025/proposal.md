## Why

`local-models doctor` on 2026-12-20 reported that the Ollama server at `http://127.0.0.1:11434`
runs 0.40.25 while `catalog/runtimes.toml` declares 0.40.24. The Ollama application bundle changed
at 13:03 CST that day, and 0.40.24 was declared that morning. The catalog declares what the host
runs; on 2026-12-20 the owner asked to change the declaration to 0.40.25.

## What Changes

- `catalog/runtimes.toml` declares Ollama 0.40.25, with a comment naming the earlier 0.40.22 and
  0.40.24 declarations.

## Capabilities

### New Capabilities

None: a declaration of the runtime the host runs; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `catalog/runtimes.toml`
