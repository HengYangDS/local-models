---
subject: local-models:research:text-generation:2026-12-24-nemotron-scored-answers
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# Nemotron tier package: scored answers and long-context attempts (2026-12-24 to 2026-12-25)

The date is local time (UTC+8); times below are UTC unless a local one is said. The
[llama.cpp smoke of 2026-12-18](2026-12-18-tier-packages-llama-smoke.md) ran the 64 to 96 GB tier
package `nemotron-3.5-super-vl-120b-a12b-q4-0` on four unscored prompts at an 8,192-token
context. This record covers what ran later on the same package: the scored smoke answers
(`answer-score`) on 2026-12-24, which passed all 16 checks, and three attempts at
`llama-long-context` on 2026-12-24 and 2026-12-25, none of which produced a result. The
reasoning-level evaluation (`llama-reasoning`) has not been run.

The package is served by `llama-server` 1.2.0 (build 13368, commit 7b923e60a): GGUF Q4_0 of
67.1 GiB plus its BF16 mmproj of 1.6 GiB. The host's memory guard refuses a load unless the
package files plus 8 GiB fit in the memory `vm_stat` shows available; it needs 78,607 MiB
available. Evidence is under `build/evidence/text-generation/` (ignored by Git): each run's JSON
report, `.rows.jsonl` and server log, and the host-ticket logs in `tickets-20261224/`, which
print local time.

## Scored answers

`local-models eval text-generation answer-score llama:nemotron-3.5-super-vl-120b-a12b-q4-0`
asks the four smoke questions at an 8,192-token context with a 2,048-token generation cap,
temperature 0.7 and top-p 0.8, and scores each answer with the deterministic rubric
`answer_rubric.py`. The ticket was queued 2026-12-24 06:04:47, admitted 06:06:12 and released
06:07:36 (`tickets-20261224/nm-answer-score.log`); the server loaded in 30.2 s. Report
`answer-score-20261224-060613.json` with `.rows.jsonl`; rubric sha256
`2e5980c3e19de5338a59c7c33587d445e604b1e28b4c10626a8445d6335e995f`.

| Case     | Thinking | Generated | Rate   | Wall   | Resident | Checks |
| -------- | -------- | --------- | ------ | ------ | -------- | ------ |
| zh-short | off      | 74 tok    | 32.3/s | 2.8 s  | 68.9 GiB | 2 / 2  |
| math     | on       | 990 tok   | 32.7/s | 30.8 s | 69.4 GiB | 2 / 2  |
| code     | off      | 505 tok   | 33.3/s | 15.5 s | 69.9 GiB | 6 / 6  |
| vision   | off      | 90 tok    | 33.4/s | 3.9 s  | 70.5 GiB | 6 / 6  |

All 16 checks passed. The math answer reasoned for 546 characters before answering. Resident
memory is `ps -o rss` of the server process, recorded in the report. The one earlier run of this
package, the unscored smoke of 2026-12-18, was ready in 45.2 s and generated 17.3 to 32.3 tokens
a second at the same context with its answers unscored.

## Long context: three attempts, no result

`local-models eval text-generation llama-long-context nemotron-3.5-super-vl-120b-a12b-q4-0`
builds six prompts of about 134,000 characters (131,072 tokens by default) and serves them in a
163,840-token window with four slots. Each attempt took one host ticket; none reached a prompt
result.

| Started (UTC)       | Ticket queued | Ticket admitted | Outcome                                                               |
| ------------------- | ------------- | --------------- | --------------------------------------------------------------------- |
| 2026-12-24 06:18:03 | 06:08:02      | 06:18:03        | Refused before load: needs 78,607 MiB, 72,471 MiB available           |
| 2026-12-24 06:41:38 | 06:41:37      | 06:41:37        | Refused before load: needs 78,607 MiB, 49,481 MiB available           |
| 2026-12-25 07:47:06 | 07:47:06      | 07:47:06        | Loaded in 27.1 s at ctx=131,072; stopped on pressure 3 s into edge-00 |

The first two reports (`llama-longctx-...-20261224-061803.json` and `-064138.json`) record a
`kill_reason` of `headroom` with those two available figures, so the guard refused before any
load. Their ticket logs record queue waits of 10 minutes and under one minute. The third report (`llama-longctx-...-20261225-074706.json`) records a successful
load (27.1 s, 163,840-token window, 4 slots, 1.022 characters per token) and six cases ending
in HTTP 503 when the evaluation's own watchdog stopped the server: the kernel's memory-pressure
level reached 2 about 3 s into the first prompt (`edge-00`, 134,034 characters), with swap peak
19.2 MiB and `kill_reason` `pressure`. No prefill or generation timing was recorded.

From the model metadata, the package has 8 attention layers of 88 (the others are state-space
layers), 2 KV heads per attention layer and 128 dimensions each, so the KV cache is about 8 KiB
per token, or 1 GiB for 131,072 tokens in one slot and 1.25 GiB for the full 163,840-token
window. The report recorded no peak resident memory (`peak_rss_bytes` is null) and no timing
for the prompt, so what used the memory during prefill was not sampled; the KV cache alone is
far below the package's 68.7 GiB of weights plus the memory the load leaves.

## Not run

- `llama-reasoning nemotron-3.5-super-vl-120b-a12b-q4-0 --max-tokens 6144` has not been
  attempted: its guard needs 78,607 MiB available, and no ticket has been queued for it.
- No result exists for this package beyond the four scored smoke answers and the 2026-12-18
  smoke.
