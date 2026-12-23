---
subject: local-models:reference:capability:instruction-extraction
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/instruction-extraction/2026-12-14-judge-sidecar.md
    - ../../research/instruction-extraction/2026-12-14-proposal-contract-and-replays.md
---

# Instruction extraction

Judge whether a person's message is a lasting instruction, a decision, a task or none, and draft its reading. Status in the catalog: `chosen`; chosen `qwen3-8-27b`; alternatives `qwen4-35b-a3b`. The catalog entry is `[instruction-extraction]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

The sidecar `src/local_models/capabilities/instruction_extraction/judge.py` judges whether a
person's message is a lasting instruction, a decision, a task or none, and drafts its
reading. No consumer runs it today: symphron started it by file path and offered its answer as
a proposal for a person to accept or reject, until it removed its judge on 2026-12-19. Since
2026-12-16 the sidecar uses `qwen3-8-27b`, the model Hindsight keeps loaded, so an evaluation
shares that runner.

## Measured on this host

- 225 labelled messages (186 distinct) with `qwen3-8-27b`: level agreement 96/186 = 0.516
  (105/186 = 0.565 with `qwen4-35b-a3b`), no false confirmation, and 99.6% within the 8-second
  deadline. No harmful misrecord either, counted on the split labels, which cover the 39
  messages the record kept as nothing new.
- 100 real messages the owner had reviewed, replayed: 45 of the 46 accepted cards came out,
  40 at the same level, all within 8 seconds.
- Evidence: `build/evidence/symphron-samples/`, `build/evidence/symphron-live-trial-qwen38/`.

## Run it

`local-models eval instruction-extraction` lists the steps: `samples`, `eval-set`,
`project`, `judge` (ticket), `score`, `proposals`, `cards`, `live-replay` (ticket).

## Limits and unproved

Real use has been replayed on 100 messages only; acceptance on the first 100 real proposals was
not done before symphron removed its judge. `live-replay` needs `SYMPHRON_SRC` set to the source
of symphron 0.5.0 (tag `v0.5.0`): 0.6.0 changed the call it makes, and 0.7.0 removed the module.
Every caller of the shared Ollama runner sets `keep_alive` and the last request wins:
Hindsight's five entries and this sidecar all send the 15 minutes the catalog declares
(`runtimes.ollama` `keep_alive`, the owner's decision of 2026-12-20), `local-models doctor`
reports a declared caller that sends another value, and a test holds the sidecar to it. The
runner therefore stays loaded up to 15 minutes after a call.

## Research

- [2026-12-14-judge-sidecar](../../research/instruction-extraction/2026-12-14-judge-sidecar.md)
- [2026-12-14-proposal-contract-and-replays](../../research/instruction-extraction/2026-12-14-proposal-contract-and-replays.md)
