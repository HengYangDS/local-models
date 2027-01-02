# Score Chinese image captions in the multimodal embedding evaluation

## Why

The multimodal-embedding reference page lists Chinese image retrieval as not tested: the
picture-to-text task used the English Flickr8k captions only. A Chinese caption fixture is being
translated on this host, and the evaluation has no option that scores it.

## What Changes

- `mmembed_eval.py` takes `--zh-captions`: for the fixture's images among those loaded, it scores
  the Chinese captions and the English captions of the same images, both in the same run.
- `fixtures/flickr8k-captions-zh.json` holds the Chinese captions of the first 100 Flickr8k
  images, translated by `qwen4:35b-a3b-q4_K_M`.
- Tests cover the option and the unchanged default report.

## Capabilities

### New Capabilities

None: an evaluation option; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/multimodal_embedding/scripts/mmembed_eval.py`
- `fixtures/flickr8k-captions-zh.json`
- `tests/capabilities/multimodal_embedding/test_mmembed_eval.py`
- `CHANGELOG.md`
