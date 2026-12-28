---
subject: local-models:research:text-generation:2026-12-18-tier-packages-llama-smoke
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# llama.cpp smoke of the two tier packages (2026-12-18)

Later on 2026-12-18, after the [96 GB survey](../../workstation/2026-12-18-local-model-survey-at-96gb.md)
was written, each of the two GGUF tier packages on disk was loaded once with `llama-server` 1.2.0
(build 13368, commit 7b923e60a) through `local-models eval text-generation llama-smoke <model>`.
The script starts the server on the catalog package with `-c 8192 -ngl 99 --jinja --no-webui`
and the package's vision projector, asks the same four questions and thinking flags as the
Ollama `smoke` evaluation — a short Chinese explanation (thinking off), a multi-step arithmetic
problem (thinking on), a small coding task (off) and a description of the same screenshot
(`fixtures/vision-test.png`, SHA-256 `47d7c72d35c2b485d36a95cfa516363d594c3fe8312af20ab5cfef63f5190604`,
the `image_sha256` in both files) — caps generation at 700 tokens, prints the first 200
characters of each answer, and writes one JSON summary, one JSONL row file and the server log
per run.

Evidence, under `build/evidence/text-generation/` (ignored by Git):

- `llama-smoke-qwen4-35b-a3b-q8-20261218-133548.json`, with `.rows.jsonl` and `.log`.
- `llama-smoke-nemotron-3.5-super-vl-120b-a12b-q4-0-20261218-133938.json`, with `.rows.jsonl`
  and `.log`.

Each run held its own host ticket (`build/runtime/work/smoke-qwen.log`,
`build/runtime/work/smoke-nemotron.log`): `qwen4-35b-a3b-q8` was queued and admitted at
13:35:48 UTC and released at 13:36:28 UTC; `nemotron-3.5-super-vl-120b-a12b-q4-0` was queued at
13:37:58 UTC, admitted at 13:39:38 UTC after waiting behind another host holder, and released at
13:41:40 UTC. Both tickets exited 0; at queue time each read swap used 20,471.62 MB and
pressure level 1. Neither run tripped the watchdog: `kill_reason` is empty in both JSON files,
and `exit` is null because the script stopped the server itself. Swap in use did not rise
during either run: `swap_peak_mib` is 20,471.6 MiB for `qwen4-35b-a3b-q8` and 20,463.6 MiB for
`nemotron-3.5-super-vl-120b-a12b-q4-0`.

## qwen4-35b-a3b-q8 (32 to 64 GB tier)

Qwen4-35B-A3B at Q8_0 with `mmproj-Qwen4-35B-A3B-Q8_0.gguf`, Apache-2.0, revision
`3491e7cd686ae33d406931faf76db98fc6cb9c06`, started 13:35:48 UTC. Ready in 17.1 s
(`load_seconds`); peak resident size 36.6 GiB (`peak_rss_bytes` 39,324,680,192).

| Case     | Thinking | Wall  | Prompt               | Generation          | Resident | Note                  |
| -------- | -------- | ----- | -------------------- | ------------------- | -------- | --------------------- |
| zh-short | off      | 1.3 s | 34 tok, 72.8 tok/s   | 69 tok, 78.0 tok/s  | 35.7 GiB |                       |
| math     | on       | 8.7 s | 53 tok, 226.9 tok/s  | 660 tok, 78.3 tok/s | 36.0 GiB | 398 reasoning chars   |
| code     | off      | 9.2 s | 56 tok, 344.8 tok/s  | 700 tok, 77.7 tok/s | 36.3 GiB | hit the 700-token cap |
| vision   | off      | 3.4 s | 466 tok, 969.1 tok/s | 221 tok, 76.9 tok/s | 36.6 GiB |                       |

## nemotron-3.5-super-vl-120b-a12b-q4-0 (64 to 96 GB tier)

NVIDIA-Nemotron-3.5-Super-VL-120B-A12B at Q4_0 with its BF16 projector,
`mmproj-NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16.gguf`, OpenMDW-1.1, revision
`03fd362d2386de0887ed9755f9ea61c8e2b41e81`, started 13:39:39 UTC. Ready in 45.2 s; peak resident
size 68.5 GiB (`peak_rss_bytes` 73,529,950,208).

| Case     | Thinking | Wall   | Prompt               | Generation          | Resident | Note                                       |
| -------- | -------- | ------ | -------------------- | ------------------- | -------- | ------------------------------------------ |
| zh-short | off      | 2.7 s  | 31 tok, 73.1 tok/s   | 73 tok, 32.3 tok/s  | 67.5 GiB |                                            |
| math     | on       | 36.5 s | 46 tok, 46.2 tok/s   | 700 tok, 19.7 tok/s | 67.9 GiB | hit the 700-token cap; 464 reasoning chars |
| code     | off      | 26.6 s | 53 tok, 75.8 tok/s   | 457 tok, 17.7 tok/s | 67.9 GiB |                                            |
| vision   | off      | 8.3 s  | 473 tok, 232.3 tok/s | 108 tok, 17.3 tok/s | 68.5 GiB |                                            |

The resident column is `rss_bytes` after each case; the wall column is `wall_seconds`; prompt
and generation give `prompt_tokens` at `prompt_per_second` and `generated_tokens` at
`generated_per_second`; the reasoning count is `reasoning_chars`.

## What the printed answers show

The script printed the first 200 characters of each answer to its output
(`build/runtime/work/smoke-qwen.log.out`, `build/runtime/work/smoke-nemotron.log.out`). The
answers were not scored, and several prompts ask for more than those 200 characters show.

| Case     | qwen4-35b-a3b-q8                                                                                                                                | nemotron-3.5-super-vl-120b-a12b-q4-0                                                                                                              |
| -------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| zh-short | the excerpt is a correct one-sentence definition of a mixture-of-experts model                                                                  | the excerpt is a correct one-sentence definition of a mixture-of-experts model                                                                    |
| math     | the excerpt is a table of powers reaching 3⁷ = 2187; the question's second part, the units digit of 3^100, is beyond the excerpt                | the 700-token cap ended the answer mid-derivation (the excerpt stops at 3⁷ = 729 ×); no result appears in the excerpt                             |
| code     | the 700-token cap ended the answer inside the docstring; the function body is beyond the excerpt                                                | the excerpt shows the function signature and the start of its docstring; the body is beyond the excerpt                                           |
| vision   | the excerpt names the title, the four bars and the first three labels and values (文本 0.82, 图像 0.64, 音频 0.41), and ends at the fourth item | the excerpt names the title, the chart number Q4-2026-1209, four bars and all four labels and values (文本 0.82, 图像 0.64, 音频 0.41, 视频 0.27) |

## What these runs do and do not show

- Per the [evidence rules](../../../governance/evidence.md), only runs made back to back in one
  host ticket are compared. These two runs were two tickets, separated by a 1 minute 40 second
  host-admission wait, so each number is one observation and the two are not compared here.
- Both packages load at an 8,192-token context on this host and stay within its memory rule:
  the largest peak resident size is 68.5 GiB of the Mac's 128 GiB of unified memory, swap did
  not rise and the watchdog did not stop either server.
- Not measured here: context beyond 8,192 tokens, Qwen4's reasoning modes beyond the one
  thinking-on case, batching or concurrent requests, tool calls, the RTX 6000 Pro, and any
  quality score against the chosen Ollama package `qwen4:35b-a3b-q4_K_M`.
