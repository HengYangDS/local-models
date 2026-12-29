# Record the music generation re-run after the environment rebuild

## Why

The music-generation reference page says the ace-step environment was rebuilt at its current
path on 2026-12-17 and that `generate` was not re-run after the rebuild. On 2026-12-29 the
same 20 official examples (10 Chinese, 10 English) were generated again on the rebuilt
environment in one host ticket: all 20 were produced, the peak memory matched the 2026-12-09
batch, and the wall time was longer (20.0 to 62.3 s a song).

## What Changes

- A research page records the 2026-12-29 re-run with its figures and evidence.
- The music-generation reference page and its research index link the page, and the
  reference page's unproved note now states the re-run result.
- `CHANGELOG.md` records the re-run under `[Unreleased]`.
- `.gitignore` ignores `/.cache/`, where ACE-Step writes its progress cache when the
  evaluation runs from the repository root.

## Capabilities

### New Capabilities

None: a dated measurement record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/music-generation/ace-step-after-rebuild.md`, new
- `docs/research/capabilities/music-generation/README.md`
- `docs/reference/capabilities/music-generation.md`
- `CHANGELOG.md`
- `.gitignore`
