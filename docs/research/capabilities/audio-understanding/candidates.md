---
subject: local-models:research:audio-understanding:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/audio-understanding.md
---

# Audio understanding candidates

Candidates for the `audio-understanding` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-25 and 2026-12-26; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Candidates

| Model                   | Params | Licence    | Tier | Note                                                                                                  |
| ----------------------- | ------ | ---------- | ---- | ----------------------------------------------------------------------------------------------------- |
| Qwen2-Audio-7B-Instruct | 8.4B   | Apache-2.0 | ≤32  | chosen as audio-understanding; measured (audio-understanding reference); tone and paralinguistic cues |

## Notes

- The model is the capability's chosen model; its host measurements are on the
  [audio-understanding reference page](../../../reference/capabilities/audio-understanding.md).

## Unmeasured shortlist candidate

- `google/gemma-4-12B-it`, revision `707f0a3b8a3c7ad586ed01e27eafbad8a27dd0f7`, Apache-2.0: the
  candidate the shortlist named on 2026-10-08, as it stood on 2026-10-12. It was never measured;
  it was meant to answer questions about real audio including non-speech events. The runtime was
  the installed MLX-VLM 0.7.6 uv-tool environment, with both the audio model and its path
  unqualified. It awaits a real non-speech workload.
