---
subject: local-models:reference:capability:text-generation
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/text-generation/2026-10-12-generation-shortlist.md
    - ../../research/text-generation/2026-12-09-qwen4-measurements.md
    - ../../research/text-generation/2026-12-18-tier-packages-llama-smoke.md
    - ../../research/workstation/2026-12-09-local-model-survey.md
---

# Text generation

Answer, plan, call tools and read long context in text. Status in the catalog: `chosen`; chosen `qwen4-35b-a3b`; alternatives `qwen3-8-27b`, `qwen3-8-27b-mlx`. The catalog entry is `[text-generation]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen4-35b-a3b` is the general text model: answers, plans, tool calls and long context. It is a
mixture-of-experts model with about 3B parameters active, so it is fast for its size, and it
reads up to 1M tokens of context. Hindsight and opencode run `qwen3-8-27b` and
`qwen3-8-27b-mlx` for their own work; those are pinned by those consumers, not chosen here
(see [consumers](../consumers.md) and `catalog/consumers.toml`).

## Measured on this host

- Short Chinese answer, math, code and image reading all correct; 10 to 97 tokens a second
  after load, 38.3 s cold start; 20.3 GiB resident at an 8,192-token context.
- Long context: a single needle found at seven context sizes from 4.7K to 980K tokens; five
  positions and ten needles all found at 128K and at 1M. Evidence:
  `build/evidence/loose/longctx*.out`, `build/evidence/loose/probe.out`, `build/evidence/loose/probe1m.out`.
- A 1M-token prompt prefills in 16 to 19 minutes; resident memory rose from 21.8 GiB at 128K
  to 24.6 to 25.0 GiB at 1M.
- `qwen4-35b-a3b-q8` on `llama-server` 1.2.0 at an 8,192-token context: ready in 17.1 s, 36.6
  GiB peak resident, 76.9 to 78.3 tokens a second generated across the four smoke prompts; the
  code answer hit the 700-token cap. Evidence:
  `build/evidence/text-generation/llama-smoke-qwen4-35b-a3b-q8-20261218-133548.json`.
- `nemotron-3.5-super-vl-120b-a12b-q4-0` on the same server and context: ready in 45.2 s, 68.5
  GiB peak resident, 17.3 to 32.3 tokens a second generated; the math answer hit the 700-token
  cap. Evidence:
  `build/evidence/text-generation/llama-smoke-nemotron-3.5-super-vl-120b-a12b-q4-0-20261218-133938.json`.

## Run it

`ollama run qwen4:35b-a3b-q4_K_M` for direct use; llama.cpp's `llama-server` for the longest
contexts. Evaluations: `local-models eval text-generation smoke` and `long-context` (against
Ollama), `llama-smoke <model>` (starts `llama-server` on a catalog `llama-cpp` package),
`llama-long-context <model> [--ctx N]` (the needle prompts through `llama-server`, 131,072
tokens by default), `llama-reasoning <model>` (the math question at each Qwen4
`reasoning_effort` level) and `answer-score <target> ...` (the four smoke answers scored by a
fixed rubric for each `ollama:<model>` or `llama:<model>` target, back to back); all of these
need a ticket. `peak-rss` samples a llama-server's resident memory.

## Limits and unproved

The Ollama measurements are one batch on 2026-12-09 and 2026-12-10; the two `llama-server`
runs are one smoke run per tier package on 2026-12-18, four prompts at an 8,192-token context
with the answers unscored, each in its own host ticket. Wall-clock numbers vary with the disk
cache and with other models loaded; compare only runs made back to back in one ticket.

## Research

- [2026-10-12-generation-shortlist](../../research/text-generation/2026-10-12-generation-shortlist.md)
- [2026-12-09-qwen4-measurements](../../research/text-generation/2026-12-09-qwen4-measurements.md)
- [2026-12-18-tier-packages-llama-smoke](../../research/text-generation/2026-12-18-tier-packages-llama-smoke.md)
- [2026-12-09-local-model-survey](../../research/workstation/2026-12-09-local-model-survey.md)
