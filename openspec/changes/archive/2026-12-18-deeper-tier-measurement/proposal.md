# Proposal

## Why

On 2026-12-18 the two GGUF tier packages `qwen4-35b-a3b-q8` and
`nemotron-3.5-super-vl-120b-a12b-q4-0` were smoke-tested with `llama-smoke`: four prompts at an
8,192-token context, one run per package, answers not scored. The roadmap's next measurement of
the tier packages names three gaps the smoke leaves: context beyond 8,192 tokens, Qwen4's
reasoning modes (the GGUF chat template accepts `reasoning_effort` xhigh, high, low and off,
while the smoke sends only `enable_thinking`), and a scored comparison with the chosen Ollama
package `qwen4:35b-a3b-q4_K_M`. No evaluation starts `llama-server` for a long-context probe,
sweeps reasoning efforts, or scores the smoke answers against a deterministic rubric for both the
Ollama and the llama.cpp runtime.

## What Changes

- Factor the server lifecycle of `llama_smoke.py` into `resolve(name)` and a `serving(...)`
  context manager, and let `ask(...)` take `max_tokens`, `temperature`, `top_p` and the
  `chat_template_kwargs` template, so the smoke script and the new scripts start, watch and stop
  `llama-server` the same way.
- Add `llama-long-context <model> [--ctx N]`: starts `llama-server` on a catalog `llama-cpp`
  package and asks the needle questions of the Ollama `long-context` probe (five edge positions
  and ten needles, built from the shared filler) through `/v1/chat/completions`, writing rows and
  a summary JSON under `build/evidence/text-generation/`.
- Add `llama-reasoning <model> [--efforts ...]`: asks the smoke's math question at each
  `reasoning_effort` level through `/v1/chat/completions`, recording reasoning length, tokens,
  wall time, resident size and the deterministic score of the final answer.
- Add `answer-score <target> ...` and the rubric module `answer_rubric.py`: asks the four smoke
  questions to each target (`ollama:<catalog model>` or `llama:<catalog model>`) back to back in
  one process, saves the full answers and scores them deterministically (MoE explanation terms;
  3^7 = 2187 and units digit 7; the `chunk` function run against six test calls; the chart title,
  four bars and four label-value pairs).
- Name the new evaluations on the text-generation capability page.

## Capabilities

### New Capabilities

None: measurement scripts and a rubric helper; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/text_generation/scripts/llama_smoke.py` (refactor),
  `llama_longctx.py`, `llama_reasoning.py`, `answer_score.py`, `answer_rubric.py` (new) and
  `__init__.py`.
- `tests/capabilities/text_generation/test_llama_smoke.py` (unchanged expectations) and
  `test_deeper_measurements.py` (new).
- `docs/reference/capabilities/text-generation.md`.
