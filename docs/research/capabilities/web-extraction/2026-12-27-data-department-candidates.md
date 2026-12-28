---
subject: local-models:research:web-extraction:2026-12-27-data-department-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Data-department candidates for web extraction (2026-12-27)

This page records the candidates of the `web-extraction` capability that the
[2026-12-27 data-department survey](../../scenarios/data-department/2026-12-27-data-department-model-survey.md)
names. Parameter counts, licences and download counts come from the Hugging Face API read on
2026-12-27. No model was downloaded or measured on this host; the tier and weight estimates follow the [survey method](../../../governance/surveys.md).

## Candidates

| Model                   | Params | Licence      | Tier | Note                                                       |
| ----------------------- | ------ | ------------ | ---- | ---------------------------------------------------------- |
| numind/NuExtract3       | 4.54B  | Apache-2.0   | ≤32  | base Qwen/Qwen3.5-4B; text and images; 19,097 downloads    |
| numind/NuExtract-2.0-2B | 2.21B  | MIT          | ≤32  | base Qwen2-VL-2B-Instruct; 26,872 downloads                |
| numind/NuExtract-2.0-4B | 3.75B  | MIT          | ≤32  | base Qwen2.5-VL-3B-Instruct; 743 downloads                 |
| jinaai/ReaderLM-v2      | 1.54B  | CC-BY-NC-4.0 | ≤32  | HTML to Markdown or JSON; 39,213 downloads; non-commercial |

## Notes

- The three NuExtract models fill a JSON template the caller supplies, so the output has a
  declared shape; `NuExtract3` also accepts images. `ReaderLM-v2` turns HTML into clean text or
  JSON and is non-commercial.
- A general text model or a `visual-understanding` model can also read a page or its text;
  nothing here compares the two.
- A page that needs a browser to render stays with `computer-use` (untested; candidates on the
  [2026-12-18 survey](../../workstation/2026-12-18-local-model-survey-at-96gb.md)); a scanned page
  stays with `document-ocr`.
- The licence of each candidate was read from the card; no model was measured on this host.
