# Record Chinese image retrieval with EmbeddingGemma 2, 4-bit

## Why

The multimodal-embedding reference page leaves Chinese image retrieval untested. On 2027-01-02
ticket 21221 ran `local-models eval multimodal-embedding cross-modal --zh-captions`: the model
scored 100 Flickr8k images against 500 Chinese captions translated by `qwen4:35b-a3b-q4_K_M`,
and the English captions of the same images in the same run. The run is not yet in the record.

## What Changes

- A new research page records the run: 87.0% first and 100% top five in Chinese, 95.0% first and
  100% top five in English on the same 100 images, and the 500-image English number unchanged.
- The multimodal-embedding reference page's Conclusion, Measured on this host, Run it and Limits
  state the measured result, and its informed_by and Research list, the research README and the
  CHANGELOG gain the entry.

## Capabilities

### New Capabilities

None: a research record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/multimodal-embedding/embeddinggemma-2-zh-image.md`
- `docs/research/capabilities/multimodal-embedding/README.md`
- `docs/reference/capabilities/multimodal-embedding.md`
- `CHANGELOG.md`
