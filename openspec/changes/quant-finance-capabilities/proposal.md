# Quant-finance capabilities

## Why

The 2026-12-26 quant-finance survey names model kinds the catalog has no capability for:
entity and relation extraction, anomaly and drift detection, symbolic regression and alpha
mining, causal inference, policy learning through reinforcement learning, and PII redaction.
Without a capability entry those kinds map to no job in the catalog, and their research has no
capability directory. The owner asked that the missing kinds be organised into new capabilities
and added to research, with no gap and no overlap.

## What Changes

- `catalog/capabilities.toml` gains six `omitted` capabilities, each named for the effect for the
  caller and carrying a reason: `entity-relation-extraction`, `anomaly-detection`,
  `symbolic-regression`, `causal-inference`, `policy-learning` and `pii-redaction`. No model is
  chosen or installed.
- Six research directories under `docs/research/<capability>/` each hold an index and a dated
  candidate survey taken from the 2026-12-26 quant-finance survey.
- The quant-finance survey's scenario map names the capability each model kind belongs to, links
  the new capability research pages instead of repeating their tables, and resolves the
  overlaps: code retrieval and code models, document parsing against vision-language reading,
  fine-tuning bases as training input, adversarial detection, alpha mining against policy
  learning, and the FinanceMTEB benchmark against text embedding.
- `docs/reference/capabilities/README.md`, `docs/research/README.md` and `CHANGELOG.md` list
  the new capabilities.

## Capabilities

### New Capabilities

None: catalog entries and dated research pages; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `catalog/capabilities.toml`
- `docs/reference/capabilities/README.md`
- `docs/research/README.md`
- `docs/research/quant-finance/2026-12-26-quant-finance-model-survey.md`
- `docs/research/entity-relation-extraction/` (new)
- `docs/research/anomaly-detection/` (new)
- `docs/research/symbolic-regression/` (new)
- `docs/research/causal-inference/` (new)
- `docs/research/policy-learning/` (new)
- `docs/research/pii-redaction/` (new)
- `CHANGELOG.md`
