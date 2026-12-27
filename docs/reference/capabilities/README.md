---
subject: local-models:reference:capabilities
role: index
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
---

# Capabilities

One page per job a local model does on this host. Each states the current conclusion (the
model to use, the numbers behind it, how to run its evaluations and what is unproved) and links
the dated research it rests on. Which model is chosen is declared once, in
[catalog/capabilities.toml](../../../catalog/capabilities.toml); a page explains that choice and
does not restate the catalog. `local-models eval` with no arguments lists every evaluation, the
interpreter it runs in and whether it needs a host ticket.

## Chosen and measured

- [Text generation](text-generation.md)
- [Visual understanding](visual-understanding.md)
- [Text classification](text-classification.md)
- [Speech recognition](speech-recognition.md)
- [Speech alignment](speech-alignment.md)
- [Speech synthesis](speech-synthesis.md)
- [Audio understanding](audio-understanding.md)
- [Music generation](music-generation.md)
- [Text embedding](text-embedding.md)
- [Multimodal embedding](multimodal-embedding.md)
- [Reranking](reranking.md)
- [Code retrieval](code-retrieval.md)
- [Document OCR](document-ocr.md)
- [Image generation](image-generation.md)
- [Video generation](video-generation.md)

## Untested and omitted

The catalog also lists capabilities whose status is `untested`:
`streaming-speech-recognition` (a model is installed, no measurement yet) and `computer-use`,
which no consumer needs. It also lists those this host deliberately does without (code
completion, translation, voice activity detection, source separation, sound effects, image
editing, safety filtering, speculative drafting, speech-to-speech, speech translation, image
perception, video editing, 3D generation, time-series forecasting, tabular prediction,
instruction extraction, entity and relation extraction, anomaly detection, symbolic regression,
causal inference, policy learning, PII redaction, text-to-SQL, entity resolution, web extraction),
each with its reason. They have no
reference page: the reason in the catalog is the whole record. Instruction extraction is the
exception: it was measured and, until 2026-12-19, used; its
[research pages](../../research/instruction-extraction/README.md) keep the numbers. Every capability the 2026-12-26 quant-finance survey's scenario map names and every capability
the 2026-12-27 data-department survey's map names has a dated research page under
`docs/research/<capability>/`; the log-anomaly candidates sit on a second page under
`anomaly-detection`, and `computer-use` names its candidates in the 2026-12-18 survey. For `computer-use`, the 2026-10-12
[Fara pilot](../../research/computer-use/2026-10-12-fara-first-action.md) records one first
action of `fara-1-5-4b` and does not qualify it. The 2026-12-12 [coverage
snapshot](../../research/workstation/2026-12-12-coverage-snapshot.md) keeps the candidates
that were considered for each, and the 2026-12-18 [local model survey at 96
GB](../../research/workstation/2026-12-18-local-model-survey-at-96gb.md) lists the 2026
candidates up to 96 GB for every one of the 33 capabilities the catalog then listed,
including the omitted ones, and the two tier packages on disk.

## Reading the numbers

Every number on these pages comes from a run on this host whose output is under
`build/evidence/`, named on the page; a figure from published material says so. Numbers compare
only when they were run back to back in one ticket; see
[the evidence rules](../../governance/evidence.md).
