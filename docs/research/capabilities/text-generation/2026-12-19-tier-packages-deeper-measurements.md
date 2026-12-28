---
subject: local-models:research:text-generation:2026-12-19-tier-packages-deeper-measurements
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# Deeper measurements of the Qwen4 tier package (2026-12-19)

The date is local time (UTC+8); every time below is UTC. Of what the
[llama.cpp smoke of 2026-12-18](2026-12-18-tier-packages-llama-smoke.md) left unmeasured, this
batch takes up three items for the Qwen4 package: context beyond 8,192 tokens, Qwen4's reasoning
levels, and a scored comparison with the chosen Ollama package `qwen4:35b-a3b-q4_K_M`. Three
evaluations were added for them (`llama-long-context`, `llama-reasoning`, `answer-score`) and
run on `qwen4-35b-a3b-q8` between 2026-12-18 21:42 and 2026-12-19 01:34 with `llama-server`
1.2.0 (build 13368, commit 7b923e60a) and Ollama 0.40.22. The 64 to 96 GB tier package,
`nemotron-3.5-super-vl-120b-a12b-q4-0`, was not run in this batch.

Evidence, under `build/evidence/text-generation/` (ignored by Git): each run's JSON summary,
`.rows.jsonl` and server `.log`, named below, and the host-ticket logs in `tickets-20261219/`,
which print local time. Each record binds the sha256 of the scripts it ran in its `sources`
field.

## Scored answers, Ollama q4_K_M against llama.cpp Q8

`local-models eval text-generation answer-score ollama:qwen4-35b-a3b llama:qwen4-35b-a3b-q8`
asks the four smoke questions of each target in turn, in one host ticket (queued 2026-12-18
23:39:53, admitted 23:50:34, released 23:51:50; `tickets-20261219/as-run-3.log`), at an
8,192-token context with a 2,048-token generation cap, temperature 0.7 and top-p 0.8, and
scores each answer with the deterministic rubric `answer_rubric.py`. Report
`answer-score-20261218-235034.json` with `.rows.jsonl`; rubric sha256
`2e5980c3e19de5338a59c7c33587d445e604b1e28b4c10626a8445d6335e995f`. Each cell gives the tokens
generated, the generation rate and the wall time.

| Case     | Thinking | q4_K_M (Ollama)               | Q8 (llama.cpp)              | Checks, each target |
| -------- | -------- | ----------------------------- | --------------------------- | ------------------- |
| zh-short | off      | 61 tok, 84.4 tok/s, 6.0 s     | 66 tok, 79.3 tok/s, 1.0 s   | 2 / 2               |
| math     | on       | 1934 tok, 104.9 tok/s, 18.6 s | 861 tok, 80.5 tok/s, 10.9 s | 2 / 2               |
| code     | off      | 887 tok, 114.1 tok/s, 7.9 s   | 726 tok, 80.4 tok/s, 9.2 s  | 6 / 6               |
| vision   | off      | 318 tok, 107.5 tok/s, 3.5 s   | 146 tok, 77.9 tok/s, 2.3 s  | 6 / 6               |

Both targets passed all 16 checks. The math answers reasoned for 2,456 characters (q4_K_M) and
490 characters (Q8) before answering. The q4_K_M package loaded in 5.1 s and the Ollama server
reported 20.4 GiB for it (`/api/ps` size); the Q8 server was ready in 15.1 s and its process
peaked at 36.7 GiB resident (`ps -o rss`). The two resident figures come from different sources
and are not the same measure. Swap in use did not rise above its queue-time reading of 4,991.1
MiB, and the watchdog did not stop either target.

What the comparison shows:

- On these four prompts the rubric cannot separate the two packages. It is at its ceiling on
  both, so it shows no quality difference between them; a harder or larger task set would be
  needed for that.
- The q4_K_M package generated 30 to 42 % more tokens a second on the three longer answers
  (104.9 against 80.5, 114.1 against 80.4 and 107.5 against 77.9 tok/s) and 6 % more on the
  short one. It also wrote longer answers (1,934 against 861 tokens on math, 318 against 146 on
  vision), so the Q8 package finished those two sooner end to end (10.9 against 18.6 s, 2.3
  against 3.5 s). The q4_K_M zh-short wall time of 6.0 s includes the 5.1 s load, which Ollama
  reports as the first request's `load_duration`.
- The q4_K_M math answer used 1,934 of the 2,048-token cap (94 %); in an earlier run it used
  the whole cap and returned no answer (see below).
- The targets differ in runtime as well as quantisation, so these differences belong to the
  two packages as served here, not to the quantisation alone.

## Long context

`local-models eval text-generation llama-long-context qwen4-35b-a3b-q8` builds the Ollama
`long-context` probe's prompts for `--ctx 131072` (prompts of about 190,100 characters, which
the Qwen4 tokenizer reads as about 114,400 tokens) and serves them in a 163,840-token window,
with thinking off and temperature 0: five prompts with one needle at 0, 10, 50, 90 and 99 % of
the text, and one with ten needles. Each prompt is prefilled whole (`cached_tokens` is 0 in
every row). Report `llama-longctx-qwen4-35b-a3b-q8-20261219-000416.json`; ticket queued
2026-12-18 23:56:20, admitted 2026-12-19 00:04:16, released 00:11:19
(`tickets-20261219/lc-run-qwen2.log`).

| Case     | Prompt     | Prefill    | Wall   | Resident | Result                  |
| -------- | ---------- | ---------- | ------ | -------- | ----------------------- |
| edge-00  | 114361 tok | 1708 tok/s | 67.1 s | 39.7 GiB | found                   |
| edge-10  | 114361 tok | 1702 tok/s | 67.9 s | 41.7 GiB | found                   |
| edge-50  | 114362 tok | 1691 tok/s | 68.5 s | 39.7 GiB | found                   |
| edge-90  | 114362 tok | 1679 tok/s | 68.7 s | 41.6 GiB | found                   |
| edge-99  | 114361 tok | 1669 tok/s | 68.7 s | 39.6 GiB | found                   |
| multi-10 | 114531 tok | 1649 tok/s | 71.6 s | 42.6 GiB | 10 of 10, none invented |

The server was ready in 10.1 s and peaked at 42.6 GiB resident. A sampler started when the
ticket was queued and read the kernel's memory-pressure level, swap and free memory every two
seconds (`llama-longctx-qwen4-35b-a3b-q8-memory-20261218-235623.tsv`, 430 readings, 201 of them
after admission). Pressure stayed at level 1 throughout. Swap fell from 4,991.1 to 4,879.1 MiB
while the ticket waited and did not change during the run. Free memory fell from 73 % at
admission to 31 % at its lowest, at 00:09:40.

An earlier attempt, admitted at 2026-12-18 23:07:38
(`llama-longctx-qwen4-35b-a3b-q8-20261218-230738.json`, `tickets-20261219/lc-run-qwen.log`),
answered edge-00 and edge-10 the same way and was then stopped by the script's watchdog on
pressure level 2, with the server at 40.2 GiB and swap not above its queue-time reading. No
sampler ran beside it, so whether the pressure came from this server or from other work on the
host is not known.

## Reasoning levels

`local-models eval text-generation llama-reasoning qwen4-35b-a3b-q8 --max-tokens 6144` asks the
smoke's math question (3^7, and the units digit of 3^100) once at each Qwen4 `reasoning_effort`
level, at an 8,192-token context, temperature 0.7 and top-p 0.8, and scores the answer with the
same rubric. The `chat_template` string returned by the server's `/props` has sha256
`32f281fe8dda4d01939d4e09d77804c507b5217f341525ec1b1e495638e9c64b`. Report
`llama-reasoning-qwen4-35b-a3b-q8-20261219-013240.json`; ticket queued 2026-12-19 01:15:54,
admitted 01:32:40, released 01:34:41 (`tickets-20261219/rs-run2.log`).

| Level | Generated            | Wall   | Reasoning   | Answer     | Score |
| ----- | -------------------- | ------ | ----------- | ---------- | ----- |
| xhigh | 6144 tok, 76.1 tok/s | 80.9 s | 8,020 chars | none (cap) | 0 / 2 |
| high  | 761 tok, 73.7 tok/s  | 10.5 s | 374 chars   | 755 chars  | 2 / 2 |
| low   | 763 tok, 73.9 tok/s  | 10.5 s | 264 chars   | 809 chars  | 2 / 2 |
| off   | 420 tok, 76.2 tok/s  | 5.7 s  | 0           | 603 chars  | 2 / 2 |

At `xhigh` the model reached both answers (2187, units digit 1) in the first lines of its
reasoning, then set out to compute the exact value of 3^100 by squaring 3^50 by hand, and
reached the 6,144-token cap before writing an answer (`finish_reason` `length`). In the earlier
run of 2026-12-18 23:54 with the same cap
(`llama-reasoning-qwen4-35b-a3b-q8-20261218-235415.json`), `xhigh` answered correctly after 893
tokens and 569 characters of reasoning, `high` after 752 tokens and `low` after 640.

The two runs used different versions of `llama_reasoning.py` (sha256 `cb2bf384…` and
`77315a72…`). For `xhigh` the later version only sends explicitly the `enable_thinking: true`
that the server already added, and both runs rendered the same 54-token prompt with the same
template, so the difference is most likely sampling at temperature 0.7. The runs were separate
tickets, so each row is one observation: on this question `xhigh` can spend the whole budget;
`high` and `low` answered correctly in both runs, and `off` in the one run that measured it, with
no reasoning text and the shortest answer. The server was ready in 13.1 s and peaked at 36.9 GiB
resident; swap peaked at 4,847.1 MiB.

## Runs that did not count

- `answer-score-20261218-214239` (ticket queued 2026-12-18 21:32:19, admitted 21:42:39,
  released 21:43:57 with exit 1; `tickets-20261219/as-run-053216.log`): all eight answers were
  written, then stopping `llama-server` raised `PermissionError` on macOS before the summary was
  written. Fixed in the Change `stop-group-and-rubric`, which also corrected two rubric checks
  the answers exposed.
- `answer-score-20261218-225500`: the run completed, and the rubric failed two correct answers:
  the Q8 math answer, whose last units-digit claim was a check that 2187 ends in 7, made after
  it concluded that 3^100 ends in 1; and the q4_K_M code answer, whose last `chunk` function was
  fenced inside a Markdown quote. Fixed in the Change `rubric-quoted-code`. The third answer that
  failed, the q4_K_M math answer, spent the 2,048-token cap on reasoning and returned no text, a
  real failure of that sample.
- `llama-reasoning-qwen4-35b-a3b-q8-20261218-235415`: `xhigh`, `high` and `low` were answered
  (cited above); `off` failed with HTTP 500, because the request sent only `reasoning_effort` and
  `llama-server`'s default `--reasoning auto` added `enable_thinking: true`, which the Qwen4
  template refuses with `off`. Fixed in the Change `reasoning-off-level`.

## What these runs do and do not show

- Per the [evidence rules](../../../governance/evidence.md), only the two targets of the one
  `answer-score` ticket are compared; every other number is one observation.
- `qwen4-35b-a3b-q8` holds a 114k-token prompt on this host at 42.6 GiB resident, finds a single
  needle at each of five positions and all ten of ten needles, and prefills at about 1,650 to
  1,700 tokens per second.
- On the math question, `off` answers correctly with no reasoning in 5.7 s, and `xhigh` once
  used the whole 6,144-token budget without answering; one or two runs per level are not enough
  to rank the levels by accuracy.
- The long-context and reasoning-level results are for `qwen4-35b-a3b-q8` alone. This batch did
  not measure the chosen Ollama package on them, and they are not comparable with its
  long-context results of 2026-12-09, which were another batch.
- Not measured here: the Nemotron tier package beyond 8,192 tokens, its scored answers, a prompt
  that fills 131,072 tokens, batching or concurrent requests, tool calls, the RTX 6000 Pro, and
  a task set hard enough to separate the two Qwen4 packages.
