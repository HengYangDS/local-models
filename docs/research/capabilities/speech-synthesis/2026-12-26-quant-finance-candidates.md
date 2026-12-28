---
subject: local-models:research:speech-synthesis:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-synthesis.md
---

# Quant-finance candidates for speech synthesis (2026-12-26)

This page records the candidate of the `speech-synthesis` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter count and licence come from the Hugging Face API read on 2026-12-25 and
2026-12-26.

## Candidates

| Model                                                        | Params                                      | Licence    | Tier | Note                                                                      |
| ------------------------------------------------------------ | ------------------------------------------- | ---------- | ---- | ------------------------------------------------------------------------- |
| Qwen3-TTS-1.7B (mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16) | 1.93B (MLX repo; the model is the 1.7B one) | Apache-2.0 | ≤32  | chosen; measured (speech-synthesis reference); synthesised test data only |

## Notes

- Synthetic audio must be labelled as generated.
- The model is the capability's chosen model; its host measurements are on the
  [speech-synthesis reference page](../../../reference/capabilities/speech-synthesis.md).
