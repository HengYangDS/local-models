---
subject: local-models:research:code-completion:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Code completion candidates

Candidates for the `code-completion` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Code models

| Model                                       | Params           | Licence                  | Tier position                                     | Note                          |
| ------------------------------------------- | ---------------- | ------------------------ | ------------------------------------------------- | ----------------------------- |
| Qwen/Qwen3-Coder-Next                       | 79.7B            | Apache-2.0               | 32 to 64 at Q4 about 48 GB                        | code generation and review    |
| Qwen/Qwen3-Coder-30B-A3B-Instruct           | 30.5B, 3B active | Apache-2.0               | ≤32 at Q4 about 18 GB; Q8 about 33 GB in 32 to 64 | code, SQL, factor expressions |
| deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct | 15.7B MoE        | other (DeepSeek licence) | ≤32 at Q4 about 10 GB                             | lightweight code generation   |

## Infrastructure and pipeline configuration

| Model                                             | Params  | Licence    | Tier position                                    | Note                                            |
| ------------------------------------------------- | ------- | ---------- | ------------------------------------------------ | ----------------------------------------------- |
| clglavan/magos-k8s-0.6b                           | 0.60B   | Apache-2.0 | ≤32                                              | Kubernetes triage for kubehealth                |
| K8sAIOps/kubernetes_operator_3b_peft_gguf         | 3B      | Apache-2.0 | ≤32                                              | kubectl help; Llama-3.2-3B base                 |
| zhenyangzhao/Qwen2.5-3B-Instruct-Kubernetes       | 3.09B   | Apache-2.0 | ≤32                                              | Kubernetes assistant                            |
| heartandkarma/finops-k8s-auditor-1.5b-GGUF        | 1.5B    | Apache-2.0 | ≤32                                              | Kubernetes cost audit                           |
| mangeelv/smollm2-135m-k8s-support                 | 0.13B   | Apache-2.0 | ≤32                                              | small Kubernetes support answers                |
| nurazwanh/granite-ansible-gguf                    | n/r     | undeclared | ≤32                                              | Ansible; no licence field                       |
| taguser/ansible-galaxy-epoch20-2025-Apr-29        | 14.77B  | other      | ≤32 at Q8 about 16 GB; 32–64 at BF16 about 33 GB | Ansible Galaxy; Qwen2.5-Coder-14B base (14.77B) |
| seanpoyner/smolcode-coder-terraform-3b-tools      | 3.40B   | Apache-2.0 | ≤32                                              | Terraform, tool use                             |
| shubh-3011/terramind-qwen2.5-coder-1.5b-terraform | 1.5B    | Apache-2.0 | ≤32                                              | Terraform HCL                                   |
| shubh-3011/terramind-7b-terraform                 | 7B      | Apache-2.0 | ≤32                                              | Terraform HCL                                   |
| andrea-t94/qwen2.5-1.5b-airflow-instruct          | 1.54B   | undeclared | ≤32                                              | Airflow                                         |
| TontanT/is_project-qwen2.5-coder-7b-airflow-lora  | 7B      | undeclared | ≤32                                              | Airflow LoRA                                    |
| tdelard/Qwen3-4B-DBT-Instruct-GGUF                | 4B      | Apache-2.0 | ≤32                                              | natural language to multi-file dbt DAGs         |
| Spandan98/starcoder2-3b-sas-dbt-v3                | 3.03B   | undeclared | ≤32                                              | dbt; StarCoder2-3B base                         |
| lanczos/Qwen3.6-35B-A3B-dbt-bench-LoRA            | 35B MoE | other      | ≤32 at Q4 about 21 GB                            | dbt benchmark LoRA                              |

## Notes

- The general LLMs of `text-generation` also write code.
- A code model can produce plausible but wrong logic: trading logic needs human review and a
  backtest before use.
- Code retrieval is the separate capability `code-retrieval`; its candidate
  `minishlab/blink-code-16M` is on the
  [code-retrieval candidates page](../code-retrieval/candidates.md).
- Fine-tuning bases are training input, not a capability, and stay on the survey page.
- Every entry is a community fine-tune; no vendor open-weight model for these tools was found.
  Most have low download counts on the API read.
- The catalogue effect of `code-completion` is now writing or completing code or configuration
  for a named tool; the capability stays `omitted` because coding agents write this today.
- A configuration file must still pass the tool's own validation (`kubectl apply --dry-run`,
  `ansible-lint`, `terraform validate`, `airflow dags test`, `dbt parse`) before anyone relies
  on it.
- `nurazwanh/granite-ansible-gguf`, `andrea-t94/qwen2.5-1.5b-airflow-instruct`,
  `TontanT/is_project-qwen2.5-coder-7b-airflow-lora` and `Spandan98/starcoder2-3b-sas-dbt-v3`
  declare no licence field; all rights stay with the author.
- No candidate was measured on this host.
