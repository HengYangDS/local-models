## Context

`google/embeddinggemma-2` has two snapshots in the local Hugging Face cache, `f9972ac` and
`914f7f89`. The 2027-01-02 bf16 run used `f9972ac` and listed `914f7f89` as not run.

## Goals / Non-Goals

**Goals:** state whether the two snapshots hold different weights.

**Non-Goals:** running the evaluation again.

## Decisions

- **Compare every file's sha256:** every file under `914f7f89` equals the one under `f9972ac`
  except `README.md` and `.gitattributes`, which only the first snapshot has;
  `model.safetensors` is the same `197a3296…` in both.

## Risks / Trade-offs

The cache can change later; the note records what the files held on 2027-01-02.
