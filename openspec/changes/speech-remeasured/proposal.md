## Why

mlx-audio, which runs the speech models here, was upgraded from 0.6.12 to 0.6.13 on 2026-12-23. The
published speech numbers come from 0.6.12 or earlier, and the page for synthesis and the part on real
recordings for alignment had not been measured again since 2026-12-09. The owner asked for all three
to be measured again.

## What Changes

- Three research pages of 2026-12-23 record recognition, synthesis and alignment on 0.6.13 and
  compare them with the earlier runs, value by value where the input was the same.
- The three reference pages rest on these runs. Three of their statements change: one synthesis run was
  faster than published, the largest start error on synthesized speech is 110 ms, not 100 ms, and up
  to four sentences of five jump under the loudest noise, not three.
- The comment on mlx-audio in `catalog/runtimes.toml` names what was measured on this release.

## Capabilities

### New Capabilities

None: a record of measurements; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/speech-recognition/`, `docs/research/speech-synthesis/`,
  `docs/research/speech-alignment/` and `docs/research/README.md`
- `docs/reference/capabilities/speech-recognition.md`, `speech-synthesis.md`, `speech-alignment.md`
- `catalog/runtimes.toml`, `CHANGELOG.md`
