---
subject: local-models:research:causal-inference:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Causal inference candidates

Candidates for the `causal-inference` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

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
