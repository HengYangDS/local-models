---
subject: local-models:research:text-generation:2026-12-26-nemotron-reasoning-and-long-context
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/text-generation.md
---

# Nemotron tier package: reasoning levels and one long-context needle (2026-12-26)

The date is local time (UTC+8); times below are UTC unless a local one is said. The
[earlier record](2026-12-24-nemotron-scored-answers.md) left two evaluations of the 64 to 96 GB
tier package `nemotron-3.5-super-vl-120b-a12b-q4-0` without a result: `llama-reasoning` had
not been attempted, and `llama-long-context` had been stopped on memory pressure 3 s into the
first prompt. Both ran in the night of 2026-12-25 to 2026-12-26, in three host tickets while
Hindsight's services were unloaded.

The package is served by `llama-server` 1.2.0 (build 13368, commit 7b923e60a): GGUF Q4_0 of
67.1 GiB plus its BF16 mmproj of 1.6 GiB. Evidence is under
`build/evidence/text-generation/` (ignored by Git): each run's JSON report and the ticket logs
in `tickets-20261224/`, which print local time (`nm-reasoning-2.log`,
`nm-long-context-4.log`).

## Reasoning levels

`local-models eval text-generation llama-reasoning nemotron-3.5-super-vl-120b-a12b-q4-0 --max-tokens 6144`
asks the math question at each level of the template's thinking switch, which here is
`medium_effort` with `enable_thinking`. The ticket was queued and admitted 2026-12-26 03:39:29
local (19:39:29 UTC) and released 03:40:55 exit 0; the server loaded in 24.2 s at an
8,192-token context. Report
`llama-reasoning-nemotron-3.5-super-vl-120b-a12b-q4-0-20261225-193930.json`; peak resident
memory 69.8 GiB, swap peak 21.7 MiB.

| Level  | Prompt | Generated | Rate   | Wall   | Resident | Reasoning | Checks |
| ------ | ------ | --------- | ------ | ------ | -------- | --------- | ------ |
| on     | 51 tok | 839 tok   | 37.0/s | 23.0 s | 68.8 GiB | 416 chars | 2 / 2  |
| medium | 58 tok | 766 tok   | 36.4/s | 21.3 s | 69.3 GiB | 490 chars | 2 / 2  |
| off    | 51 tok | 604 tok   | 37.0/s | 16.6 s | 69.8 GiB | 0 chars   | 2 / 2  |

All three levels answered both checks correctly (3^7 = 2187 and the units digit of 3^100 is 1).
The `on` and `medium` prompts differ only by the `{reasoning effort: efficient}` line the
template adds. Resident memory is `ps -o rss` of the server process, recorded in the report.
Two levels that render the same prompt were passed over by the evaluation, as its report notes.

## Long context: one needle found, then stopped on pressure

Two tickets ran `local-models eval text-generation llama-long-context nemotron-3.5-super-vl-120b-a12b-q4-0`.

| Started (UTC)       | Ticket queued | Ticket admitted | Outcome                                                           |
| ------------------- | ------------- | --------------- | ----------------------------------------------------------------- |
| 2026-12-25 19:41:20 | 19:41:20      | 19:41:20        | Loaded in 6.1 s; every case failed with Errno 49; released exit 1 |
| 2026-12-25 19:41:51 | 19:41:51      | 19:41:51        | Loaded in 5.1 s; edge-00 hit, then stopped on pressure; exit 0    |

The first report (`llama-longctx-...-20261225-194120.json`) records six cases that each failed
before any prompt was served: `<urlopen error [Errno 49] Can't assign requested address>`. No
prompt, timing or memory reading exists for that attempt.

The second report (`llama-longctx-...-20261225-194151.json`) records a 5.1 s load at a
163,840-token window with four slots. `edge-00`, the needle at the start of a 134,034-character
prompt (131,132 tokens, 1.022 characters per token), was answered correctly: 227.2 s wall,
578.4 tokens a second prefilled, 9 tokens generated at 20.0 a second, 71.1 GiB resident, answer
`ZQ-EDGE-00`. The remaining five cases (`edge-10`, `edge-50`, `edge-90`, `edge-99`, `multi-10`)
each ended in HTTP 503 when the evaluation's own watchdog stopped the server: the kernel's
memory-pressure level reached 2, `kill_reason` `pressure`, swap peak 21.7 MiB. Peak resident
memory over the run was 76,364,709,888 bytes (71.1 GiB). No prefill or generation timing was
recorded for those five cases.

## Not proven

- Five of the six long-context cases were not measured: the needle at 10 %, 50 %, 90 % and 99 %
  of the prompt and the ten-needle prompt. The single hit shows a needle at the start of a
  131k-token prompt is found; it does not show retrieval across the window.
- The reasoning-level evaluation is one question with two checks at each level. It does not
  compare reasoning quality across packages.
- Why pressure rose on the second prompt was not sampled: the five cases returned 503 with no
  timing, and no diagram of resident memory over the run exists.
- The first long-context attempt's Errno 49 was not diagnosed in this run; no prompt was served.
