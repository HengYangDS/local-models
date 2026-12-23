## Why

mlx-audio and mlx-vlm were upgraded on 2026-12-23, to 0.6.13 and 0.8.6. The published numbers for
audio understanding and document OCR come from earlier releases. The Change `speech-remeasured` did
the same for speech and left these two open.

## What Changes

- A research page of 2026-12-23 for each capability compares its run with that of 2026-12-17, answer
  by answer. The page for OCR also covers the pipeline with layout, whose published figure came from
  a run of which only a note was kept.
- The two reference pages and the comments in `catalog/runtimes.toml` say what was measured on which
  release.

## Capabilities

### New Capabilities

None: a record of measurements; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/audio-understanding/`, `docs/research/document-ocr/`, `docs/research/README.md`
- `docs/reference/capabilities/audio-understanding.md`, `document-ocr.md`
- `catalog/runtimes.toml`, `CHANGELOG.md`
