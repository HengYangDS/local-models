# Give every capability reference page its limits section and gate it

## Why

Twelve of the fifteen chosen-capability reference pages have a `Limits and unproved` section;
`image-generation`, `multimodal-embedding` and `reranking` do not, although their research
pages state the limits. Nothing checked the page structure, so the three drifted.

## What Changes

- `image-generation`, `multimodal-embedding` and `reranking` gain a `Limits and unproved`
  section drawn from their research pages.
- A test in `tests/core/test_reference_pages.py` requires every chosen-capability reference
  page to declare the five sections `Conclusion`, `Measured on this host`, `Run it`,
  `Limits and unproved` and `Research`.
- `CHANGELOG.md` records it under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a documentation fix and its test; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/reference/capabilities/image-generation.md`
- `docs/reference/capabilities/multimodal-embedding.md`
- `docs/reference/capabilities/reranking.md`
- `tests/core/test_reference_pages.py`
- `CHANGELOG.md`
