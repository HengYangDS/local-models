---
subject: local-models:research:text-classification:2026-10-12-typed-decision-shortlist-and-laya-pilot
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-classification.md
---

# Typed-decision shortlist and the Laya decision pilots (2026-10-12, re-run 2026-11-08)

This page records the shortlist of the typed-decision role as it stood on 2026-10-08 and the
native forward pilots of the two Laya decision checkpoints, run on 2026-10-12 and re-run on
2026-11-08. The labelled quality failed in both rounds and admitted no default. The record was
absorbed from `~/projects/local-ai-evals` on 2026-12-17; its evidence is under
`build/evidence/local-ai-evals/`.

## Shortlist

The role's effect was a native choice, a probability of "none of the above" and an ordered
score, with labelled error and abstention.

| Arm           | Model                                             | Revision                                   | Licence                   | Note                                                                                  |
| ------------- | ------------------------------------------------- | ------------------------------------------ | ------------------------- | ------------------------------------------------------------------------------------- |
| Primary       | `Cloudflare/clef-flash` (tag `clef-flash:latest`) | `fde727a287004204b7518dcc983fe64379776712` | Apache-2.0                | Ollama 0.40.1 with the System One MLX encoding                                        |
| Escalation    | `Cloudflare/clef`                                 | `ed3eed331870db2eff4b0db01237128ede8a00ce` | Apache-2.0                | Same runtime                                                                          |
| Challenger    | `convaiinnovations/laya-typed-decisions`          | `f9ab0b228f0fc0f14d873dbc99038f135c2da1b2` | Apache-2.0                | Weights SHA-256 `4fa56de72383a9d3efa9cfa78955733c81b9fc8067a587ca4beb82c78107a24e`    |
| Challenger    | `convaiinnovations/laya-multilingual`             | `052592a15d198d9ad47da779604259b10b47b7aa` | Apache-2.0                | Weights SHA-256 `9d628fd971b700382ac6f65920a86f149777b2e748e0c955fb3b19695aa8f204`    |
| Challenger    | `Qwen/Qwen3.8-27B` (shared generation model)      | `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0` | Apache-2.0                | See the [generation shortlist](../text-generation/2026-10-12-generation-shortlist.md) |
| Closed hosted | TypeSafe Jev                                      | —                                          | No original local weights | Not a local candidate                                                                 |

Both clef arms needed the `clef` decision encoding, and their installed encoding was read from
pinned source only, not proved on this host. The disposition was awaiting pipeline and task
qualification. Considered and not taken as execution candidates:
`openjev/openjev` (revision `ac97900fd034fdd7e7e536f3d4c21b836cae0750`), a 27B open
recreation under CC-BY-NC whose per-question pass is not the original Jev or Clef joint-head
semantics; `SupersonicLabs/Julia-1` (revision `a85b127321d580d65176c89ced8273f305745d85`), a
144M Apache-2.0 model whose small footprint alone did not beat the selected labelled pilot;
and `bespokelabs/Bespoke-Nimble-9B-v3` (revision `8e927b9b4afdbb14479fac10a7364d1a695be208`),
a CC-BY-NC LoRA adapter rather than standalone weights.

## Laya native forward pilots

Both Laya checkpoints ran through the native one-shot LAYA-Apple path, offline on the GPU,
float16, with no serving endpoint and no shared Ollama scheduler. The native confidence, the
action probability and the four-decimal distributions were kept as returned rather than
rewritten into the System One schema.

- **2026-10-12, LAYA-Apple 1.6.3 with MLX 0.32.3:** the native forward ran and the labelled
  quality failed; neither the execution nor the controls qualified a default. Evidence:
  `build/evidence/local-ai-evals/20261012T0633-native-decision-comparison/`.
- **2026-11-08, LAYA-Apple 1.7.0 with MLX 0.32.4:** both arms ran again in a VM-free window.
  They made the same choices, every probability fell within 0.0003 of the 1.6.3 runs, and the
  labelled quality failed again. The binding therefore preserves behaviour and still qualifies
  no default. Evidence:
  `build/evidence/local-ai-evals/20261108T1258-laya-forward-laya-typed/` and
  `build/evidence/local-ai-evals/20261108T1258-laya-forward-laya-multilingual/`.

## Limits

The shortlist is a dated record of candidates, not a ranking; the clef arms were never run
here, and the host's 2026-12-12 coverage snapshot records clef-flash as deleted after a
partial download. The Laya pilot scored the decision pilot's own schema, which does not
establish population calibration or the hosted API's numeric or video primitives. The host's
own measurements of `laya-typed-decisions` and `laya-multilingual` on the Chinese intent and
urgency fixtures, and its chosen model for this capability, are on the
[reference page](../../../reference/capabilities/text-classification.md).
