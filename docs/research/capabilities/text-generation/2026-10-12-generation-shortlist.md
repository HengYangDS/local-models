---
subject: local-models:research:text-generation:2026-10-12-generation-shortlist
role: research
state: canonical
relations:
  informs:
    - ../../../reference/capabilities/text-generation.md
    - ../../../reference/capabilities/visual-understanding.md
---

# Generation and visual-understanding shortlist: Qwen3.8-27B (2026-10-12)

This page records the shared generation model the shortlist named on 2026-10-08 for four
roles, as it stood on 2026-10-12. It was an installed baseline, not admitted by inventory, and
it awaited real fixtures. The record was absorbed from `~/projects/local-ai-evals` on
2026-12-17.

- Model: `Qwen/Qwen3.8-27B`, revision `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0`, Ollama tag
  `qwen3.8:27b-mlx`, Apache-2.0, through the existing Ollama MLX runtime. The host catalog
  declares the same tag as `qwen3-8-27b-mlx` (and the quantised tag `qwen3.8:27b-q4_K_M` as
  `qwen3-8-27b`).
- Roles it was primary for, each awaiting a real fixture:
  - reasoning: ground-truth text reasoning and source attribution;
  - coding: an owned patch with independently passing tests;
  - tools: a native local tool loop with an independently verified result;
  - visual understanding: a grounded visual answer, with temporal claims requiring ordered
    frames.
- It was also a challenger for typed decisions (see the
  [typed-decision shortlist](../text-classification/2026-10-12-typed-decision-shortlist-and-laya-pilot.md))
  and for computer use (see the [Fara pilot](../computer-use/2026-10-12-fara-first-action.md)).

No measurement was recorded for these roles in the absorbed repository. Its evidence
directories for Qwen are admission and failure records only:
`20261012T0634-qwen-native-admission/` (admission), `20261012T0635-qwen-native-coding/`
(native worker admission refused before a client was created),
`20261012T0650-qwen-current-resource-admission/` (read-only admission, no generation),
`20261012T0651-qwen-coding-caller/` (caller exited 2) and
`20261012T0651-qwen-native-coding/` (held for want of an exact resident runner); none has a
scored result.

The host's own measurements of `qwen4-35b-a3b` are on the 2026-12-09 page; the two
Qwen3.8-27B tags have no measurement for these four roles: both are pinned by consumers
(Hindsight and opencode), and `qwen3.8:27b-q4_K_M` was measured on 2026-12-16 as the
instruction-extraction sidecar's judge (see the
[proposal contract and replays](../instruction-extraction/2026-12-14-proposal-contract-and-replays.md)).
See the [reference page](../../../reference/capabilities/text-generation.md) and the
[visual-understanding reference page](../../../reference/capabilities/visual-understanding.md).
