---
subject: local-models:research:code-retrieval:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/code-retrieval.md
---

# Code retrieval candidates

Candidates for the `code-retrieval` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-25 and 2026-12-26; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Candidates

| Model                    | Params | Licence | Tier | Note                                              |
| ------------------------ | ------ | ------- | ---- | ------------------------------------------------- |
| minishlab/blink-code-16M | 16M    | MIT     | CPU  | code retrieval; chosen (code-retrieval reference) |

## Notes

- The model is the capability's chosen model and runs on the CPU.
- The code models are on the [code-completion candidates page](../code-completion/candidates.md);
  text embeddings are on the [text-embedding candidates page](../text-embedding/candidates.md).
