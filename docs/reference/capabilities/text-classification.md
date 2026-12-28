---
subject: local-models:reference:capability:text-classification
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/text-classification/typed-decision-shortlist-and-laya-pilot.md
    - ../../research/capabilities/text-classification/decision-models-and-intent.md
---

# Text classification

Assign a short text one label from a fixed set, such as an intent or an urgency. Status in the catalog: `chosen`; chosen `qwen4-35b-a3b`; alternatives `laya-typed-decisions`, `laya-multilingual`. The catalog entry is `[text-classification]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen4-35b-a3b` assigns intents and urgencies: 40 of 40 intents and 29 of 30 urgencies on
the Chinese fixtures, at 0.24 s and 0.23 s median. The Laya decision models are kept only
where a call must finish in tens of milliseconds or no large model is loaded:
`laya-multilingual` with described options reached 85% (34 of 40) intents at 56 ms median,
and both Laya checkpoints fail Chinese urgency (46.7% and 50.0%).

## Measured on this host

The fixtures are `fixtures/zh-intent.json` and `fixtures/zh-urgency.json`. The Laya runs
are in `build/evidence/loose/` (`eval-*.json`, `laya_zh_*.out`). The Qwen4 runs left no file on
disk; their numbers rest on the 2026-12-09 research page. The urgency run was repeated end to
end on 2026-12-14 with the same 29 of 30, as the retrospective of that day records.
Native forward pilots of both Laya checkpoints failed their labelled decision quality on
2026-10-12 under LAYA-Apple 1.6.3 and again on 2026-11-08 under LAYA-Apple 1.7.0
(`build/evidence/local-ai-evals/`).

## Run it

`local-models eval text-classification intent`, `urgency`, `intent-laya`, `urgency-laya`;
all four need a ticket.

## Limits and unproved

100% on 40 self-made questions does not carry over to real tickets. The one urgency miss
(「尽快，明天之前也行」 judged "today") is itself ambiguous.

## Research

- [Typed-decision shortlist and the Laya decision pilots (2026-10-12, re-run 2026-11-08)](../../research/capabilities/text-classification/typed-decision-shortlist-and-laya-pilot.md)
- [System One decision models, intent routing and urgency (2026-12-09)](../../research/capabilities/text-classification/decision-models-and-intent.md)
