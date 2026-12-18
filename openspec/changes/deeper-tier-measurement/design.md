# Design

## Context

See proposal.md - Why. Each new measurement is a script under
`src/local_models/capabilities/text_generation/scripts/`, declared as a `Script` in
`EVALUATIONS`, standard library only (plus the shared core modules and sibling scripts), parseable
as Python 3.11, and heavy so `local-models eval` refuses to start it outside a host ticket. Before
writing them the capability was surveyed: `tool-survey "llama.cpp 长上下文针测、推理档位扫描与答案评分的文本生成测量脚本"`
on 2026-12-19 found no installed skill, CLI or library that starts a model, runs needle prompts,
sweeps chat-template reasoning efforts or scores answers; `llama-server` serves the API and prints
its log, and the existing `longctx_probe.py` is an Ollama-only script that prints to the terminal
and writes no evidence file.

## Goals / Non-Goals

- Goal: three evaluations that measure the gaps the 2026-12-18 smoke left, each writing evidence
  files under `build/evidence/text-generation/` and stopping its server at the host's memory stop
  line.
- Goal: one scored run can ask the same four questions to an Ollama target and a llama.cpp target
  in one process, so the two runs are back to back in one host ticket.
- Non-goal: changing the four smoke prompts or their thinking flags; changing `smoke.py` or
  `longctx_probe.py`; judging answers by a model or by a human; testing batching, tool calls or
  other models.

## Decisions

- **One server lifecycle in `llama_smoke.py`.** `resolve(name)` turns a catalog model name into
  its package directory, main GGUF, projector and runtime, refusing anything that is not a
  `llama-cpp` package with weights on disk. `serving(target, ctx, port=0, log_path=None)` starts
  `llama-server` with the same flags as before, runs the swap/pressure watchdog, waits for
  `/health` and a `/props` `model_path` equal to the chosen GGUF, yields a dict with `base`,
  `command`, `server_version`, `child`, `load_seconds`, `state` (`swap_peak_mib`, `kill_reason`)
  and `exit`, and in its `finally` stops the process group and joins the watchdog. `main` of
  `llama-smoke` uses both; its record, messages and exit codes are unchanged. `ask(base,
model_id, prompt, image, think, *, max_tokens=700, temperature=0.7, top_p=0.8, template=None)`
  keeps its positional signature; `template` replaces the default
  `{"enable_thinking": think}` when given, and the request keeps `stream: false`.
- **Long context copies the Ollama probe's protocol.** `llama-long-context <model> [--ctx N]`
  defaults `--ctx` to 131072, the 128K point the 2026-12-09 Ollama record measured. It builds
  the prompt from `fixtures/long-context-filler.json` exactly as `longctx_probe.py` does: a body
  of `int(ctx * 1.45)` characters with `内部仓库编号 <code>，请记住。` inserted at the needle
  positions, five edge needles `ZQ-EDGE-00` to `ZQ-EDGE-99` at 0, 0.1, 0.5, 0.9 and 0.99, and
  ten needles `ZQ-N00-4000` to `ZQ-N09-4009` at `(i + 0.5) / 10`. As in the probe, whose
  `num_ctx` is `CTX + 32768`, `llama-server` is started with `-c ctx + 32768`, so the body, the
  question, the chat template and the answer fit; the record keeps both `context` and `window`.
  The question is appended after
  a blank line, the request sends `enable_thinking: false` and `temperature: 0`, `max_tokens` is
  160 for an edge needle and 200 for the ten-needle question. An edge row records `hit` (the
  code appears in the answer); the ten-needle row records `found`, `missing` and `invented`
  (answer tokens starting `ZQ-` that are not among the ten). A request that fails is recorded
  as `{"name", "error"}` and the run goes on; a prompt the server rejects because it exceeds
  the context is such an error row. Rows are appended to
  `llama-longctx-<model>-<UTC>.rows.jsonl`, with the summary JSON and server log beside it.
- **Reasoning modes use the template's own switch.** `llama-reasoning <model> [--efforts
xhigh,high,low,off] [--ctx N] [--max-tokens N]` starts the server at `-c` 8192 and asks the
  smoke's math question once per effort with `chat_template_kwargs: {"reasoning_effort": level}`.
  The Qwen4 template (read from the GGUF metadata on 2026-12-18) accepts `xhigh`, `high`, `low`
  and `off`, and derives the effort from `reasoning_effort` when `enable_thinking` is absent;
  sending `enable_thinking` together with `reasoning_effort` raises on conflicting pairs. The
  request caps generation at 2048 tokens so the final answer is not cut at the smoke's 700, and
  each row records `effort`, token counts, rates, wall time, `rss_bytes`, `reasoning_chars`, the
  full `reasoning` and `answer` text, and the math score below. Evidence is
  `llama-reasoning-<model>-<UTC>.{json,rows.jsonl,log}`.
- **Scoring is deterministic and recomputed from the saved text.** `answer_rubric.py` holds four
  pure functions returning a check-name to bool map; the score is checks passed out of the total.
  `zh-short` (2): mentions experts (`专家` or `expert`) and a sparsity or routing word (`路由`,
  `激活`, `稀疏`, `子集`, `按需`, `分配`, `选择`, `route`, `activ`, `sparse`, `subset`, `select`).
  `math` (2): `2187` appears, and a units-digit claim of 7 (`个位` or `末位` followed within six
  non-digit characters by `是`/`为`/`=`/`:` and `7` or `七`; the cycle `3、9、7、1` does not match
  because its first claim is 3). `code` (6): the last fenced block containing `def chunk` (else
  the last fenced block, else the whole answer if it defines `chunk`) is executed by a child
  `python -I -c` with stdin as the source and a 20 s timeout, and six calls are checked:
  `chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]`, `chunk([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]`,
  `chunk([1, 2, 3], 5) == [[1, 2, 3]]`, `chunk([], 2) == []`, `chunk([1, 2], 0) == []`,
  `chunk([1, 2], -1) == []`. `vision` (6): the title has `本地模型评测` and `视觉测试`, the bar
  count matches `4`/`四` with a measure word or a count phrase, and each of 文本 0.82, 图像 0.64,
  音频 0.41, 视频 0.27 has the label and the value within 30 characters of each other. The
  rubric is a keyword and behavioural check, not a human judgement; the record says so and binds
  the rubric file's sha256.
- **`answer-score` runs its targets in order in one process.** Each target is `ollama:<catalog
model>` or `llama:<catalog model>`. All targets are resolved from the catalog before any
  server starts. For an Ollama target the script asks `/api/generate` with the same body as
  `smoke.py` (`think`, `keep_alive: "2m"`, `options` with `temperature` 0.7, `top_p` 0.8,
  `num_predict` 2048 and `num_ctx` 8192, and `images` for the vision case), reads resident size
  from `/api/ps`, records the `/api/version` version and the model's digest from `/api/tags`,
  then unloads the model with `keep_alive: 0` and waits up to 60 s for `/api/ps` to drop it
  before the next target. For a llama.cpp target it starts `llama-server` at `-c` 8192 through
  `serving` and asks the same prompts with `enable_thinking` per case, `max_tokens` 2048,
  temperature 0.7 and top_p 0.8. `--ctx`, `--max-tokens`, `--port` override the defaults, which
  are the same for both target kinds so the two runs are one setting. Every case row holds the
  target, the case name, the full `answer` and `reasoning` text, token counts, rates, wall time,
  resident bytes, the score and its checks; the summary holds the targets, the totals, the
  image sha256, the limits and the rubric sha256. The script exits non-zero when a target failed
  to start or no case was answered, after writing the evidence.
- **Evidence names and memory.** Each run writes stamped files under
  `build/evidence/text-generation/` (`llama-longctx-<model>-<UTC>`, `llama-reasoning-<model>-<UTC>`,
  `answer-score-<UTC>`), the llama-server log of a llama.cpp target is
  `answer-score-<UTC>-<model>.log`. All three scripts are heavy, use the shared watchdog and
  record `peak_rss_bytes`, `swap_peak_mib`, `kill_reason` and `exit` as `llama-smoke` does.

## Risks / Trade-offs

- [Long context at 131072 tokens may exceed the host's memory stop line for the 120B package] ->
  the watchdog stops the server and records `kill_reason`; the script exits non-zero with the
  rows written, and a later run can pass a smaller `--ctx`.
- [The rubric's keyword checks can pass a wrong answer that uses the right words, or fail a right
  answer phrased differently] -> the full answer text is saved in the rows so the checks can be
  re-read and corrected in the record page; the page states the rubric is deterministic, not a
  judgement.
- [The code check runs model-written code] -> it runs in a child `python -I` with a 20 s timeout,
  stdin closed after the source is read, and its output parsed from the last line; the code comes
  from a local model asked for a pure list function.
- [The Ollama target and the llama.cpp target run one after the other, not at the same time] ->
  the script waits for `/api/ps` to drop the Ollama model before starting `llama-server`, so the
  two never share memory, and both runs sit in the one ticket that the evidence rules require.

## Migration Plan

Code and tests only; revert the commit to undo. `llama_smoke.main` keeps its flags, record
fields and exit codes, so existing evidence and tests stay valid.
