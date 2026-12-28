---
subject: local-models:research:audio-understanding:2026-10-12-gemma-audio-candidate
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/audio-understanding.md
---

# Gemma 4 audio: an unmeasured candidate (2026-10-12)

This page records the audio-understanding candidate the shortlist named on 2026-10-08, as it
stood on 2026-10-12. It was never measured. The record was absorbed from
`~/projects/local-ai-evals` on 2026-12-17.

- Candidate: `google/gemma-4-12B-it`, revision `707f0a3b8a3c7ad586ed01e27eafbad8a27dd0f7`,
  Apache-2.0, meant to answer questions about real audio including non-speech events.
- Runtime: the installed MLX-VLM 0.7.6 uv-tool environment, with both the audio model and its
  path unqualified.
- Disposition: awaiting a real non-speech workload. There is no measurement and no evidence
  directory for this candidate.

The host's chosen audio-understanding model, `qwen2-audio-7b`, was measured separately on
2026-12-09; see the [reference page](../../../reference/capabilities/audio-understanding.md).
