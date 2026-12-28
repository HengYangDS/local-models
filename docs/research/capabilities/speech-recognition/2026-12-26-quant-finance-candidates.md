---
subject: local-models:research:speech-recognition:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-recognition.md
---

# Quant-finance candidates for speech recognition (2026-12-26)

This page records the candidates of the `speech-recognition` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names, with one row from the separate capability `streaming-speech-recognition`. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was measured for this page; host figures are on the capability reference page, and the [survey method](../../../governance/surveys.md) holds the tier arithmetic.

## Candidates

| Model                                  | Params | Licence             | Tier | Note                                                           |
| -------------------------------------- | ------ | ------------------- | ---- | -------------------------------------------------------------- |
| Qwen/Qwen3-ASR-1.7B                    | 2.35B  | Apache-2.0          | ≤32  | chosen; measured (speech-recognition reference)                |
| Qwen/Qwen3-ASR-0.6B                    | 0.94B  | Apache-2.0          | ≤32  | smaller sibling                                                |
| microsoft/VibeVoice-ASR                | 8.67B  | MIT                 | ≤32  | long audio with speakers; BF16 about 19 GB                     |
| CohereLabs/cohere-transcribe-2.0       | 2.15B  | Apache-2.0          | ≤32  | multilingual transcription                                     |
| openai/whisper-large-v3-turbo          | 0.81B  | MIT                 | ≤32  | transcription and English translation                          |
| FunAudioLLM/Fun-ASR-Nano-2512          | ~0.8B  | Apache-2.0          | ≤32  | lightweight                                                    |
| nvidia/nemotron-3.5-asr-streaming-0.6b | 0.64B  | other (OpenMDW-1.1) | ≤32  | streaming; the card names OpenMDW-1.1, the API reports `other` |
| nvidia/parakeet-tdt-0.6b-v3            | 0.63B  | CC-BY-4.0           | ≤32  | English                                                        |
| nvidia/canary-qwen-2.5b                | 2.56B  | CC-BY-4.0           | ≤32  | English                                                        |

## Notes

- These serve earnings-call, roadshow and phone recordings.
- `nvidia/nemotron-3.5-asr-streaming-0.6b` is the streaming model of the separate
  `streaming-speech-recognition` capability (untested), not `speech-recognition`.
- `Qwen/Qwen3-ASR-1.7B` is the chosen model; its host measurements are on the
  [speech-recognition reference page](../../../reference/capabilities/speech-recognition.md).
