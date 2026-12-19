## Why

The owner asked on 2026-12-19 for the Nemotron 120B tier package
(`nemotron-3.5-super-vl-120b-a12b-q4-0`) to be measured as the Qwen4 tier package was. Two of the
three evaluations cannot run it as written. `llama-reasoning` refuses its chat template, which
reads only `enable_thinking` and no `reasoning_effort`. `llama-long-context` sizes its prompts at
a fixed 1.45 characters a token, a ratio that does not hold for either tokenizer:
`llama-tokenize` counts one 23,806-character prompt as 14,317 Qwen4 tokens (1.66 a token) and
23,284 Nemotron tokens (1.02 a token), so the Qwen4 run of 2026-12-19 filled about 114,400
tokens, not 131,072, and a Nemotron run would hold a different number of tokens again.

## What Changes

- `llama-long-context` sizes each prompt from the characters per token that the served model's
  `/tokenize` gives for the filler, records that ratio, and refuses a server that cannot count.
- `llama-reasoning` asks at the levels of the switch the chat template reads: `xhigh`, `high`,
  `low` and `off` for `reasoning_effort` as before, `on` and `off` for a template that reads only
  `enable_thinking`; it refuses a template that reads neither, and a level that the switch lacks.

## Capabilities

### New Capabilities

None: changes to two evaluation scripts; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/text_generation/scripts/llama_longctx.py`
- `src/local_models/capabilities/text_generation/scripts/llama_reasoning.py`
- `tests/capabilities/text_generation/conftest.py`
- `tests/capabilities/text_generation/test_llama_longctx.py`
- `tests/capabilities/text_generation/test_llama_reasoning.py`
- `docs/reference/capabilities/text-generation.md`
