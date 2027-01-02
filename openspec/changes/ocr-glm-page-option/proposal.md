# Read one arbitrary page with GLM-OCR alone

## Why

The reference page leaves multi-column pages untested with GLM-OCR alone: the pipeline read one
(`book-p2.png`, two columns above and four below) with no reference text to score it. The `glm`
evaluation only reads the nine variants of the degraded page, scored against its truth file, so
that page cannot be passed to it.

## What Changes

- `ocr_glm.py` takes `--page PATH`: reads that image once with the same prompt and no reference
  text, refuses a missing file and a page given with a variant name, and writes the reply text
  with the seconds it took.
- Tests cover the page option, its refusals and that a page run does not read the truth file.

## Capabilities

### New Capabilities

None: an evaluation option; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/document_ocr/scripts/ocr_glm.py`
- `tests/capabilities/document_ocr/test_ocr_scripts.py`
- `docs/reference/capabilities/document-ocr.md`
- `docs/research/capabilities/document-ocr/`
- `CHANGELOG.md`
