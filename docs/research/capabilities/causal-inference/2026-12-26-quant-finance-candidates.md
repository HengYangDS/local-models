---
subject: local-models:research:causal-inference:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Quant-finance candidates for causal inference (2026-12-26)

This page records the candidates of the `causal-inference` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Library licences come from the GitHub API on 2026-12-26. No library was run on this host.

## Candidates

| Project       | Licence                | Note                                         |
| ------------- | ---------------------- | -------------------------------------------- |
| py-why/dowhy  | MIT                    | causal graphs, identification and refutation |
| py-why/EconML | other (custom licence) | heterogeneous treatment effects              |
| uber/causalml | other (custom licence) | uplift modelling and causal inference        |

## Notes

- All three are libraries. `EconML` and `CausalML` report their licence as `other`; read each
  card before external use. No weights were named in the survey.
- The effect named by the capability is estimating the causal effect of a factor or treatment
  from observational data. The estimate rests on assumptions the analyst states; these
  libraries are not a measurement on this host.
- No candidate was run on this host.
