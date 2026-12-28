---
subject: local-models:research:code-completion:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Quant-finance candidates for code completion (2026-12-26)

This page records the code-model candidates of the `code-completion` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26; No model was measured for this page; weight estimates follow the [survey method](../../../governance/surveys.md).

## Candidates

| Model                                       | Params           | Licence                  | Tier position                                     | Note                          |
| ------------------------------------------- | ---------------- | ------------------------ | ------------------------------------------------- | ----------------------------- |
| Qwen/Qwen3-Coder-Next                       | 79.7B            | Apache-2.0               | 32 to 64 at Q4 about 48 GB                        | code generation and review    |
| Qwen/Qwen3-Coder-30B-A3B-Instruct           | 30.5B, 3B active | Apache-2.0               | ≤32 at Q4 about 18 GB; Q8 about 33 GB in 32 to 64 | code, SQL, factor expressions |
| deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct | 15.7B MoE        | other (DeepSeek licence) | ≤32 at Q4 about 10 GB                             | lightweight code generation   |

## Notes

- The general LLMs of `text-generation` also write code.
- A code model can produce plausible but wrong logic: trading logic needs human review and a
  backtest before use.
- Code retrieval is the separate capability `code-retrieval`; its candidate
  `minishlab/blink-code-16M` is on the
  [code-retrieval candidates page](../code-retrieval/2026-12-26-quant-finance-candidates.md).
- Fine-tuning bases are training input, not a capability, and stay on the survey page.
