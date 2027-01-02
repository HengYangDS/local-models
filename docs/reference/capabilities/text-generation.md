---
subject: local-models:reference:capability:text-generation
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/text-generation/generation-shortlist.md
    - ../../research/capabilities/text-generation/qwen4-measurements.md
    - ../../research/capabilities/text-generation/tier-packages-llama-smoke.md
    - ../../research/capabilities/text-generation/tier-packages-deeper-measurements.md
    - ../../research/capabilities/text-generation/nemotron-scored-answers.md
    - ../../research/capabilities/text-generation/dory2-4b-llama-smoke.md
    - ../../research/capabilities/text-generation/nemotron-reasoning-and-long-context.md
    - ../../research/capabilities/text-generation/nemotron-long-context-five-needles.md
    - ../../research/capabilities/text-generation/dory2-4b-cap-2048.md
    - ../../research/workstation/local-model-survey.md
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
- `nemotron-3.5-super-vl-120b-a12b-q4-0` against the deterministic rubric of the four smoke
  answers, 2026-12-24: ready in 30.2 s at an 8,192-token context, 68.9 to 70.5 GiB resident
  (`ps`), 32.3 to 33.4 tokens a second generated, and all 16 checks passed. Evidence:
  `build/evidence/text-generation/answer-score-20261224-060613.json` and the research page
  below.
- `nemotron-3.5-super-vl-120b-a12b-q4-0` on the math question at each level of its
  `medium_effort` thinking switch (`on`, `medium`, `off`), 2026-12-26: all three passed both
  checks, 604 to 839 tokens generated at 36.4 to 37.0 a second, 68.8 to 69.8 GiB resident,
  24.2 s load at an 8,192-token context. Evidence:
  `build/evidence/text-generation/llama-reasoning-nemotron-3.5-super-vl-120b-a12b-q4-0-20261225-193930.json`.
- `nemotron-3.5-super-vl-120b-a12b-q4-0` in a 163,840-token window, 2026-12-26: the single
  needle at the start of a 131,132-token prompt was found (227.2 s, 578.4 tokens a second
  prefilled, 71.1 GiB resident); the server was then stopped on memory pressure and the other
  five needle cases returned HTTP 503. An earlier attempt the same night served no prompt
  (connection error). Evidence:
  `build/evidence/text-generation/llama-longctx-nemotron-3.5-super-vl-120b-a12b-q4-0-20261225-194151.json`.
- `nemotron-3.5-super-vl-120b-a12b-q4-0` in the same 163,840-token window, 2027-01-02: the
  single needles at 0, 10, 50, 90 and 99 % of a 131,132- or 131,133-token prompt were all
  found (245.3 to 269.0 s wall, 488.6 to 535.7 tokens a second prefilled, 69.5 to 70.4 GiB
  resident); the
  ten-needle prompt returned HTTP 503 after the server was stopped on memory pressure. Evidence:
  `build/evidence/text-generation/llama-longctx-nemotron-3.5-super-vl-120b-a12b-q4-0-20270102-012027.json`.
- `qwen4-35b-a3b-q8` against the chosen `qwen4:35b-a3b-q4_K_M`, back to back in one ticket:
  both passed all 16 checks of the four scored smoke answers. The q4_K_M package generated 30
  to 42 % more tokens a second on the three longer answers but wrote longer answers, so the Q8
  package finished the math and vision answers sooner. Q8 peaked at 36.7 GiB resident (`ps`);
  Ollama reported 20.4 GiB for q4_K_M (`/api/ps`), a different measure. The rubric is at its
  ceiling on both, so it does not separate the two packages. Evidence:
  `build/evidence/text-generation/answer-score-20261218-235034.json`.
- `qwen4-35b-a3b-q8` at about 114,400 prompt tokens in a 163,840-token window: a single needle
  found at five positions and ten of ten needles, 1,649 to 1,708 tokens a second prefilled, 42.6
  GiB peak resident. Evidence:
  `build/evidence/text-generation/llama-longctx-qwen4-35b-a3b-q8-20261219-000416.json`.
- `qwen4-35b-a3b-q8` on the math question at each `reasoning_effort` level: `high`, `low` and
  `off` answered correctly, `off` in 5.7 s with no reasoning; `xhigh` used the whole 6,144-token
  budget once without answering and answered correctly in an earlier run. Evidence:
  `build/evidence/text-generation/llama-reasoning-qwen4-35b-a3b-q8-20261219-013240.json`.
- `NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16` (7.68 GiB) on a local build of the fork branch
  `shan18/llama.cpp` `nemotron-academia` carrying the draft dory2 pull request (#32766;
  `llama-server` 1.2.0-dev build 299), 2026-12-26: ready in 9.1 s at an 8,192-token context,
  8.58 to 8.92 GiB resident (samples after each case), 24.3 to 25.5 tokens a second generated;
  the short Chinese answer stopped normally, the math reasoning and the code answer hit the
  700-token cap. The installed `llama-server` 1.2.0 cannot load it. Evidence:
  `build/evidence/text-generation/dory2-llama-smoke-20261226/report.json`.
- The same `NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16` on the same build at a 2,048-token cap,
  2026-12-27: ready in 9.1 s, 8.58 to 9.00 GiB resident, 21.3 to 23.2 tokens a second by wall
  time; the code answer stopped normally after 495 tokens, the math reasoning still ended at the
  cap with an empty `content` after concluding that the units digit of 3^100 is 1. Evidence:
  `build/evidence/text-generation/dory2-llama-smoke-20261227-cap2048/report.json`.

## Run it

`ollama run qwen4:35b-a3b-q4_K_M` for direct use; llama.cpp's `llama-server` for the longest
contexts. Evaluations: `local-models eval text-generation smoke` and `long-context` (against
Ollama), `llama-smoke <model>` (starts `llama-server` on a catalog `llama-cpp` package),
`llama-long-context <model> [--ctx N] [--only NAME]` (the needle prompts through `llama-server`, 131,072
tokens of the model's own tokenizer by default), `llama-reasoning <model>` (the math question
at each level of the thinking switch the chat template renders: Qwen4's `reasoning_effort`,
Nemotron's `medium_effort` with `enable_thinking`, or `enable_thinking` alone) and `answer-score <target> ...` (the four smoke answers scored by a
fixed rubric for each `ollama:<model>` or `llama:<model>` target, back to back); all of these
need a ticket. `peak-rss` samples a llama-server's resident memory.

## Limits and unproved

The Ollama measurements are one batch on 2026-12-09 and 2026-12-10; the two `llama-server`
smoke runs are one run per tier package on 2026-12-18, four prompts at an 8,192-token context
with the answers unscored, each in its own host ticket. The deeper measurements of 2026-12-19
cover `qwen4-35b-a3b-q8`, and in the scored answers also the chosen Ollama package, with one
counted run per evaluation; the long-context and reasoning-level results have no Ollama
counterpart in that batch. The Nemotron package has the unscored smoke, the scored answers of
2026-12-24, the three-level reasoning run of 2026-12-26, and the five single-needle
long-context cases of 2027-01-02; the ten-needle long-context case has no result (stopped on
memory pressure). Wall-clock numbers vary with the disk cache and with other models loaded;
compare only runs made back to back in one ticket.

## Research

- [Generation and visual-understanding shortlist: Qwen3.8-27B (2026-10-12)](../../research/capabilities/text-generation/generation-shortlist.md)
- [Qwen4-35B-A3B measurements and long context (2026-12-09)](../../research/capabilities/text-generation/qwen4-measurements.md)
- [llama.cpp smoke of the two tier packages (2026-12-18)](../../research/capabilities/text-generation/tier-packages-llama-smoke.md)
- [Deeper measurements of the Qwen4 tier package (2026-12-19)](../../research/capabilities/text-generation/tier-packages-deeper-measurements.md)
- [Nemotron tier package: scored answers and long-context attempts (2026-12-24 to 2026-12-25)](../../research/capabilities/text-generation/nemotron-scored-answers.md)
- [Dory 2.0-4B on a llama.cpp build with dory2 support (2026-12-26)](../../research/capabilities/text-generation/dory2-4b-llama-smoke.md)
- [Nemotron tier package: reasoning levels and one long-context needle (2026-12-26)](../../research/capabilities/text-generation/nemotron-reasoning-and-long-context.md)
- [Nemotron long context: five single needles found, ten needles stopped on pressure (2027-01-02)](../../research/capabilities/text-generation/nemotron-long-context-five-needles.md)
- [Dory 2.0-4B at a 2,048-token cap on the llama.cpp dory2 build (2026-12-27)](../../research/capabilities/text-generation/dory2-4b-cap-2048.md)
- [Local model survey on this host (2026-12-09)](../../research/workstation/local-model-survey.md)
