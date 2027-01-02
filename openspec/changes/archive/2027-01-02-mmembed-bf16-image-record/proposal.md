# Record the bf16 original on the image and text tasks

## Why

The multimodal-embedding reference page said bf16 was tested on audio only, and the image and
text tasks have 4-bit numbers only. On 2027-01-02 ticket 45071 ran
`local-models eval multimodal-embedding cross-modal --model google/embeddinggemma-2 --zh-captions`,
so the image and text tasks now have bf16 numbers in one run. The run is not yet in the record.

## What Changes

- A new research page records the bf16 run on every task and sets it beside the 4-bit numbers.
- The multimodal-embedding reference page's Measured on this host, Limits, informed_by and
  Research list, the two earlier multimodal research pages' bf16 wording, the research README
  and the CHANGELOG gain the entry.

## Capabilities

### New Capabilities

None: a research record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/multimodal-embedding/embeddinggemma-2-bf16-image.md`
- `docs/research/capabilities/multimodal-embedding/embeddinggemma-2.md`
- `docs/research/capabilities/multimodal-embedding/embeddinggemma-2-zh-image.md`
- `docs/research/capabilities/multimodal-embedding/README.md`
- `docs/reference/capabilities/multimodal-embedding.md`
- `CHANGELOG.md`
