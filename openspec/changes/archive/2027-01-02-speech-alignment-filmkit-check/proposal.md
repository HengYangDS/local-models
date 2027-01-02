# Record filmkit's validation on the collapsed long alignment

## Why

The speech-alignment reference page says that filmkit's own check would pass a collapsed long
alignment, and that this was read from filmkit's code and not run against a recording. On
2027-01-02 the check was run on the 2026-12-23 real-recording alignments (whole and chunked),
which are saved with every item.

## What Changes

- A new research page records the run: the validation refused no pause on the Chinese collapsed
  whole alignment, refused long unmarked pauses in English (33 whole, 21 chunked, 7 in both),
  and has no check on repeated start times.
- The speech-alignment reference page's Limits states the measured result, and the page's
  informed_by and Research list, the research README and the CHANGELOG gain the entry.

## Capabilities

### New Capabilities

None: a research record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/speech-alignment/filmkit-validation-on-the-collapsed-alignment.md`
- `docs/research/capabilities/speech-alignment/README.md`
- `docs/reference/capabilities/speech-alignment.md`
- `CHANGELOG.md`
