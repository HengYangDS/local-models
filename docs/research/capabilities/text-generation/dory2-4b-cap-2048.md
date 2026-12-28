---
subject: local-models:research:text-generation:dory2-4b-cap-2048
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# Dory 2.0-4B at a 2,048-token cap on the llama.cpp dory2 build (2026-12-27)

The date is local time (UTC+8); times below are local unless a line says UTC. This page is a
rerun of the three prompts of the
[2026-12-26 Dory 2.0-4B smoke](dory2-4b-llama-smoke.md) at a 2,048-token cap instead
of 700, on the same build, model and server flags. It bears on the retrospective's unproved
question of whether Dory 2.0-4B answers the math prompt with more than 700 tokens: at 2,048
tokens the math prompt still ended at the cap inside `reasoning_content` with an empty
`content`, and the code prompt finished normally. It does not score the answers.

## Run

- **Ticket.** `build/runtime/work/dory2-smoke/ticket-long.log`: queued 12:09:32 (the log's
  `since=` is 04:09:31Z, 12:09:31 local), admitted 12:09:31, released 12:11:34 exit 0; 2 m 03 s
  in the slot.
- **Script.** `build/runtime/work/dory2-smoke/smoke_long.py`, which is
  `build/runtime/work/dory2-smoke/smoke.py` with one added option, `--max-tokens` (2,048 here);
  the three `llama-smoke` prompts (`zh-short`, `math`, `code`), temperature 0.7, top_p 0.8,
  `cache_prompt` false and the server flags (`-c 8192 -ngl 99 --jinja --no-webui --host
127.0.0.1 --port <free>`) are unchanged from the 12-26 run.
- **Model and build.** The same `NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16.gguf`
  (`build/runtime/models/text/dory2-4b-bf16/`, 8,243,634,912 bytes) and the same
  `build/runtime/work/llama-dory2/build/bin/llama-server` (`1.2.0-dev`, build 299). The model
  is not in `catalog/models.toml`; the 12-27 retrospective records the omission as a decision taken
  under delegation and lists adding it as still waiting on the owner.
- **Evidence.** `build/evidence/text-generation/dory2-llama-smoke-20261227-cap2048/report.json`
  and `server.log` beside it (both ignored by Git). The run started 04:09:31 UTC and finished
  04:11:34 UTC; the server was ready in 9.1 s.

## Result

| Case     | Thinking | Wall   | Prompt | Generation            | Resident | Note                                                  |
| -------- | -------- | ------ | ------ | --------------------- | -------- | ----------------------------------------------------- |
| zh-short | off      | 3.2 s  | 31 tok | 68 tok, 21.3 tok/s    | 8.58 GiB | stopped normally; one-sentence MoE answer             |
| math     | on       | 88.8 s | 51 tok | 2,048 tok, 23.1 tok/s | 8.73 GiB | hit the cap in reasoning; `content` empty             |
| code     | off      | 21.3 s | 58 tok | 495 tok, 23.2 tok/s   | 9.00 GiB | stopped normally; `chunk` implementation and examples |

- **Throughput** is generation tokens over the wall seconds of the case, as the report holds no
  server timings. The resident figure is the single `rss_bytes` sample after each case; the
  largest is 9,661,202,432 bytes (9.00 GiB) at the code case.
- **zh-short** stopped normally with a one-sentence answer (68 tokens, 3.2 s).
- **math** used the whole 2,048-token budget inside `reasoning_content` (`finish_reason`
  `length`, `content` empty, 4,528 characters of reasoning, 88.8 s). The reasoning gave 2187
  for 3^7 and concluded that the units digit of 3^100 is 1, then kept checking its formatting
  until the cap.
- **code** stopped normally after 495 tokens and 21.3 s with a `chunk` implementation and usage
  examples (`content` 940 characters); it has no tests.
- **Compared with 12-26.** zh-short was 61 tokens in 2.9 s at 8.58 GiB; the 12-26 math and code
  cases both hit the 700-token cap (700 tokens in 29.0 s and 27.7 s). At 2,048 tokens the code
  prompt now finishes; the math prompt does not.

## Limits and unproved

- One run at one cap (2,048 tokens) on this Mac (128 GiB unified memory), three unscored
  prompts; no figure for the RTX 6000 Pro.
- The math answer was not produced in `content` at 2,048 tokens, so whether a higher cap would
  return it in `content` is unproved; the `answer-score` rubric was not applied.
- The build is the draft pull request #32766 pending #32765; a rebuilt branch can differ.
- The package has no weights record or `local-models verify` entry; it is not in the catalog.
- Long context, other prompts and other quantisations were not tried.
