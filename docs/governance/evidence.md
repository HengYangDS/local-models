---
subject: local-models:governance:evidence
role: policy
state: canonical
relations: {}
---

# Evidence rules

What a number on these pages must rest on, and what an evaluation must check before it writes
one. These rules apply to every capability and to anything added later.

## A number has a file

- Every number in a reference page or a research page can be traced to a file under
  `build/evidence/`. The page names the file or its directory.
- A figure taken from published material, not measured here, is labelled as such.
- Raw output stays in `build/evidence/` and is never committed; what must last is written into
  `docs/` and points to the file.

## Comparisons are made in one ticket

- Two models or two settings are compared only when their runs were made back to back in one
  host ticket. Wall-clock time on this host varies by up to a factor of two between batches
  with the disk cache and with other loaded models; across batches, report a single
  observation and do not compare.
- When the same setting gives very different numbers in two runs, compare the two inputs
  (hash or modification time) before blaming the model. On 2026-12-13 a "drift" in Qwen4's OCR
  turned out to be a transform that had mirrored the page.

## An evaluation checks its own bounds

- Before an evaluation writes evidence it asserts its bounds: no empty ground truth, no class
  without positives, no division by zero, no NaN. The counts appear in its `start` event.
- A `--limit` sample is not proof that the bounds hold for the full run.

## Memory is read from the running process

- Memory is reported from the running process (`/usr/bin/time -l`, `ps -o rss`,
  `ollama ps`), never from the size of the model file.
- A script that calls Ollama sets `num_ctx` in its options from its longest prompt; the model's
  default is not used.

## Choices are written per consumer

- A chosen model names who on this host pins it, which version and who upgrades it; that is
  `catalog/consumers.toml`.
- Before calling a model "installed but untested", check whether a consumer already runs it.

## Third-party behaviour is read, not inferred

A claim about how a third-party tool behaves is checked once against its own source or
configuration before it is written. Results alone have led to wrong explanations here: the
`at` field symphron records turned out to be the hook's start time, not the judging time.

## A fixture pass is not a qualification

A record that says a fixture passed says only that the declared fixture passed. Installation,
execution, qualification and a consumer's admission are separate states, and each is stated on
its own; a passing control, a strict load or an evaluator's test suite does not stand for the
next one. The pilots absorbed from the earlier local evaluation repository carry `model_qualified: false`
on 166 of their 176 `result.json` records, and none marks a model qualified; the other ten
carry no such field. A single literal PNG with zero character errors
(`build/evidence/local-ai-evals/20261012T1025-glm-original-reference-resume/`) does not
qualify OCR, and a saved-artifact control with valid signal does not show that the model made
it.

## The parent recomputes the score

A score is computed by the parent from the raw output against the ground truth, not taken
from the model, a scorer or a summary the child reports. Word and character error are
recomputed from the returned transcript (for example, 7 of 76 English reference words on the
original Qwen3-ASR pilot), and reranking scores are computed only after the raw model rows
are saved.

## A run binds the inputs it rests on

A measurement record names what it rests on: the hash of the source it ran, the model's
revision or digest, the runtime and its version, the fixture hash, the rubric, the limits,
the resource profile, the outcome with any failure, and the cleanup. Values the caller
declares are reconciled against the native runtime before they are accepted. The identity the
absorbed pilots required held exactly `model_digest`, `runtime`, `runtime_version`, `engine`,
`engine_version`, `quantization`, `context`, `batch` and `fixture_hash`; retrieval added
`vector_space` with its revision, tokenizer, query instruction, query template, document
instruction, pooling, normalization and dimensions. The 2026-11-08 Laya typed-forward run
binds these values in `request.identity`: model digest `4fa56de7…`, runtime `laya-apple`
1.7.0, engine `mlx` with its binary hash, quantization `float16`, context 1,024, batch 1 and
the fixture hash
(`build/evidence/local-ai-evals/20261108T1258-laya-forward-laya-typed/result.json`).
