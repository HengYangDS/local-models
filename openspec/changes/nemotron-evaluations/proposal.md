## Why

The owner asked on 2026-12-19 for the Nemotron 120B tier package
(`nemotron-3.5-super-vl-120b-a12b-q4-0`) to be measured as the Qwen4 tier package was. Two of the
three evaluations cannot run it as written. `llama-reasoning` refuses its chat template, which
reads `enable_thinking` and `medium_effort` and no `reasoning_effort`. `llama-long-context` sizes
its prompts at a fixed 1.45 characters a token, a ratio that does not hold for either tokenizer:
`llama-tokenize` counts the long-context filler a hundred times over (13,800 characters) as 8,300
Qwen4 tokens (1.66 a token) and 13,500 Nemotron tokens (1.02 a token), in
`build/evidence/text-generation/tokenize-20261219/`. So the Qwen4 run of 2026-12-19 filled about
114,400 tokens, not 131,072, and a Nemotron run would hold a different number of tokens again. And a
load of its 68.8 GiB of GGUF files can page the host's other processes out before the pressure
watchdog stops it: the scored run of 2026-12-19 12:19 took swap from 4.8 GB to 18.5 GB.

## What Changes

- `llama-long-context` sizes each prompt from the characters per token that the served model's
  `/tokenize` gives for the filler, records that ratio, and refuses a server that cannot count.
- `llama-reasoning` asks at the levels of the first switch whose levels the server's
  `/apply-template` renders as distinct prompts: `xhigh`, `high`, `low` and `off` for
  `reasoning_effort` as before; `on`, `medium` and `off` for Nemotron's `medium_effort` with
  `enable_thinking`; `on` and `off` for `enable_thinking` alone. It refuses a template with no
  such switch, and a level that the switch lacks.
- The llama.cpp harness does not start a package whose loaded files and a margin do not fit in
  the memory the host has available, read from `vm_stat`; the run records why.

## Capabilities

### New Capabilities

None: changes to two evaluation scripts; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/core/host.py`
- `src/local_models/capabilities/text_generation/__init__.py`
- `src/local_models/capabilities/text_generation/scripts/llama_smoke.py`
- `src/local_models/capabilities/text_generation/scripts/llama_longctx.py`
- `src/local_models/capabilities/text_generation/scripts/llama_reasoning.py`
- `tests/core/test_host.py`
- `tests/capabilities/text_generation/conftest.py`
- `tests/capabilities/text_generation/test_llama_smoke.py`
- `tests/capabilities/text_generation/test_llama_longctx.py`
- `tests/capabilities/text_generation/test_llama_reasoning.py`
- `docs/reference/capabilities/text-generation.md`
- `docs/guides/running-on-this-host.md`
