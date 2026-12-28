---
subject: local-models:research:code-completion:2026-12-28-infrastructure-configuration-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Infrastructure and pipeline configuration candidates (2026-12-28)

This page records the Kubernetes, Ansible, Terraform, Airflow and dbt candidates that the
[2026-12-28 data-department survey](../../scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md)
names under `code-completion`, whose effect now covers code or configuration for a named tool.
Parameter counts and licences come from the Hugging Face API read on 2026-12-28. No model was
downloaded or measured on this host; the tier follows the
[survey method](../../../governance/surveys.md).

## Candidates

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
