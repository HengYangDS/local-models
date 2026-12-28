---
subject: local-models:research:speech-synthesis:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-synthesis.md
---

# Speech synthesis candidates

Candidates for the `speech-synthesis` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-25 and 2026-12-26; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Candidates

| Model                                                        | Params                                      | Licence    | Tier | Note                                                                      |
| ------------------------------------------------------------ | ------------------------------------------- | ---------- | ---- | ------------------------------------------------------------------------- |
| Qwen3-TTS-1.7B (mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16) | 1.93B (MLX repo; the model is the 1.7B one) | Apache-2.0 | ≤32  | chosen; measured (speech-synthesis reference); synthesised test data only |

## Notes

- Synthetic audio must be labelled as generated.
- The model is the capability's chosen model; its host measurements are on the
  [speech-synthesis reference page](../../../reference/capabilities/speech-synthesis.md).
