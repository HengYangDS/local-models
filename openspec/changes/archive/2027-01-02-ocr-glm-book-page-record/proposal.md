# Record GLM-OCR alone on the multi-column book page

## Why

The document-ocr reference page leaves multi-column pages untested with GLM-OCR alone. On
2027-01-02 ticket 34281 ran `local-models eval document-ocr glm --page
build/runtime/work/glmocr/book-p2.png`: GLM-OCR alone read the whole book page in one pass. The
run is not yet in the record.

## What Changes

- A new research page records the run and compares its reply with the pipeline's reading of the
  same page: what each returned, where the order differs, and what has no reference text.
- The document-ocr reference page's Limits names the measured page instead of the untested case,
  and its Research list gains the page.
- The research README and the CHANGELOG gain the entry.

## Capabilities

### New Capabilities

None: a research record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/document-ocr/glm-ocr-alone-on-a-multi-column-page.md`
- `docs/research/capabilities/document-ocr/README.md`
- `docs/reference/capabilities/document-ocr.md`
- `CHANGELOG.md`
