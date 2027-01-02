## Context

`mmembed_eval.py` scores three tasks with EmbeddingGemma 2 4-bit: sound to class names (English
and Chinese), 500 Flickr8k images against their 2500 English captions, and the Chinese text set.
The image task has no Chinese side, so Chinese image retrieval is unmeasured.

## Goals / Non-Goals

**Goals:** an option that scores image to Chinese captions on the fixture's images, next to the
English captions of the same images in the same run.

**Non-Goals:** changing the default run or the English numbers; translating the whole 500-image
set; rerunning bf16.

## Decisions

- **The fixture is keyed by image name and holds the first 100 images.** `--zh-captions` scores
  the fixture's images that the run loaded, among themselves; with the default 500 images that is
  the 100 fixture images against their 500 Chinese captions. `image_en_same_images` scores the
  English captions of the same images from the scores already computed, so the pair is like for
  like without a second run.
- **The translation is the fixture's provenance.** The fixture records the model and prompt; the
  numbers are a lower bound that includes translation quality.

## Risks / Trade-offs

A machine translation is not a human caption set: a low score can come from the translation, not
the model.
