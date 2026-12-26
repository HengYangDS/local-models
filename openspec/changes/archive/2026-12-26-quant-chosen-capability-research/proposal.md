# Quant-chosen capability research

## Why

After the 2026-12-26 split of the omitted capabilities, the quant-finance survey still carries
the candidate tables of the chosen capabilities it names: document OCR, speech recognition,
audio understanding, speech synthesis, text classification, text embedding, multimodal
embedding, code retrieval, reranking, text generation and visual understanding. The code-model
table belongs to the omitted `code-completion`. Moving these tables to their capability
directories leaves the scenario page as a map that links out and completes the research index
by capability.

## What Changes

- A dated `2026-12-26-quant-finance-candidates.md` page in each of the eleven chosen capability
  directories and in `code-completion`, taken row for row from the survey.
- New research directories for `code-retrieval` and `code-completion`; new index files for
  `visual-understanding` and `code-retrieval`; a line added to the index of each existing
  capability directory.
- The survey links these pages instead of carrying their tables; only the tables that are not
  a capability (fine-tuning bases, solvers, benchmarks) and the scenario-level guidance stay.
- `docs/research/README.md`, `docs/reference/capabilities/README.md` and `CHANGELOG.md` list
  the new pages.

## Capabilities

### New Capabilities

None: catalog entries are unchanged; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- New pages under `docs/research/<capability>/` for document-ocr, speech-recognition,
  audio-understanding, speech-synthesis, text-classification, text-embedding,
  multimodal-embedding, code-retrieval, reranking, text-generation, visual-understanding and
  code-completion
- `docs/research/quant-finance/2026-12-26-quant-finance-model-survey.md`
- `docs/research/README.md`, `docs/reference/capabilities/README.md`, `CHANGELOG.md`
