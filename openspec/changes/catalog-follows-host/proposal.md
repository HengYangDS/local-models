## Why

On 2026-12-23 `local-models doctor` reports four differences between `catalog/` and this host.
Three are versions: the tool environments of mlx-audio, mlx-vlm and hindsight-embed were
upgraded that morning. The fourth is a consumer that no longer exists: symphron removed its
judge on 2026-12-19 (its commit `19340f7`, Change `destinations`), and the installed 0.7.0 has
no module that starts this repository's sidecar. The catalog and three documents still say that
symphron runs it.

## What Changes

- `catalog/runtimes.toml` declares mlx-audio 0.6.13, mlx-vlm 0.8.6 and hindsight-embed 1.4.0.
- `catalog/consumers.toml` no longer declares symphron. No other consumer uses
  `instruction-extraction`; the capability, its model choice and its evaluations stay.
- A test holds the sidecar's model and `keep_alive` to the catalog, which `doctor` did through
  the removed consumer.
- The reference pages and the host guide say what is true now: who runs the sidecar, which
  evaluation needs an older symphron, and which release each measurement used.

## Capabilities

### New Capabilities

None: the catalog's declarations follow the host; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `catalog/runtimes.toml`, `catalog/consumers.toml`
- `tests/capabilities/instruction_extraction/test_judge.py`
- `docs/reference/consumers.md` and the capability pages for instruction extraction, document
  OCR, speech alignment, speech synthesis and audio understanding
- `docs/guides/running-on-this-host.md`
- The Purpose line of `openspec/specs/judge-sidecar/spec.md`, and comments and one
  `--help` line in the sidecar's package; no requirement and no judgment changes
- `CHANGELOG.md`
