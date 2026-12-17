---
subject: local-models:research:computer-use:2026-10-12-fara-first-action
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/computer-use.md
---

# Fara 1.5 first action on a synthetic browser (2026-10-12)

This page records one first action of the original `microsoft/Fara1.5-4B` checkpoint and the
shortlist of the computer-use role. One action on one synthetic browser task does not qualify
the model. The record was absorbed from `~/projects/local-ai-evals` on 2026-12-17; its
evidence is under `build/evidence/local-ai-evals/`.

## Shortlist

- Primary: `microsoft/Fara1.5-4B`, revision `776a33ae5b2ad503796a97ae20fdc66f61d2feea`, MIT,
  with a trained `computer_use` tool protocol (protocol revision
  `a675d6d61c41c47ae87bacefeab22caad18e3e84`). The host catalog declares this model as
  `fara-1-5-4b`.
- Challenger: the shared generation model `Qwen/Qwen3.8-27B` (see the
  [generation shortlist](../text-generation/2026-10-12-generation-shortlist.md)).
- Held: `inclusionAI/UI-Venus-2-9B`, revision `90d6dfe13ece735f82793635b69bcc10c710e2ab`,
  whose upstream weight licence was still pending; not admitted.

## The action

The original BF16 weights were strict-loaded through unchanged MLX-VLM 0.7.6: all 723
parameters, 297 of them visual, and all fourteen pinned source files matched their official
identities. The task ran in a unique native Playwright session with headless Chrome, an
in-memory profile, the Chromium sandbox enabled and the network blocked. The model received
only the 640 by 360 screenshot. Its one call finished with 1,958 prompt tokens, 103 output
tokens, `finish_reason=stop` and about 5.07 seconds of generation. The action mapped
`[501, 615]` in Fara's fixed display space to `[320.64, 221.4]` viewport pixels; a fresh
byte-identical screenshot accepted exactly those coordinates, the click was executed, and an
independent state read-back returned `Approved` with one click. The browser session and its
group were absent afterwards.

Two limits of memory evidence: the largest sampled process footprint was about 10.33 GiB
against a 16 GiB owned-process ceiling, and the native generation-interval MLX peak was about
9.31 GiB; the 24 GiB retained-headroom gate passed twice. These are sampled counters, not a
kernel cap or a whole-pipeline profile.

Evidence: `build/evidence/local-ai-evals/20261012T0850-fara-runtime-decision/`,
`build/evidence/local-ai-evals/20261012T0927-fara-original-first-action/`,
`build/evidence/local-ai-evals/20261012T0929-fara-first-action-application/`,
`build/evidence/local-ai-evals/20261008T120524-fara-trained-harness/`.

## Limits

MLX-VLM is a runtime port, not the official reference serving stack, so reference-logit and
numerical equivalence are unproved. The complete trained harness, multi-step tasks, real
applications, safety and consumer acceptance all stayed held. The host catalog lists
`computer-use` as untested because no consumer needs it; see
`catalog/capabilities.toml`.
