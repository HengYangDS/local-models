## Why

`~/projects/local-ai-evals` is a frozen repository (no commits since 2026-11-14, no remote) that
holds the dated pilots of original model checkpoints: Qwen3-ASR-1.7B, Nemotron-3.5-ASR,
GLM-OCR, jina-reranker-v3.5, Laya typed decisions, Fara1.5, Qwen3-TTS-CustomVoice, ACE-Step and
the candidate shortlist. Its conclusions and three evidence methods (example-based qualification,
parent-recomputed scoring, and run-bound inputs) exist nowhere in this repository, which was
declared the one home for local-model topics. The owner asked on 2026-12-17 to absorb it, after
which it will be deleted.

The capability-layout Change deferred two build items here: the weights directory still sits
under `build/evidence/`, and the ACE-Step and ltx-2-mlx environments still point at the paths
they were installed from under `~/qwen4-bench`, so `local-models doctor` reports
`runtimes.ltx-2-mlx: declared 0.18.0, found nothing`.

## What Changes

- Two shared fixtures move in byte for byte: `fixtures/asr/{jfk.wav,reference.json,LICENSE}` and
  `fixtures/tts/reference.json`. A fixture file recorded with a SHA-256 is checked against it by
  the suite.
- The recorded evidence of every pilot is copied to the untracked `build/evidence/local-ai-evals/`,
  so each research page cites a file that exists here.
- Dated research pages, one per affected capability, record what each pilot measured, its
  limits and its evidence directory. Reference pages and the research index link to them.
- `docs/governance/evidence.md` gains the methods that the pilots applied and this repository
  did not yet state: a fixture pass is not a qualification, the parent recomputes the score from
  the raw output, and every run binds the inputs it rests on.
- `catalog/models.toml` declares the two original checkpoints this repository measured but does
  not yet name, and fills missing revisions from the absorbed record.
- `build/evidence/video/weights` and `build/evidence/music/weights` become
  `build/runtime/models/video` and `build/runtime/models/music`; the weight records, the path
  helper, the two measurement scripts and the weights guide follow.
- The ACE-Step and ltx-2-mlx environments are rebuilt at the paths where their source now lives.

## Capabilities

### New Capabilities

- `fixtures`: the shared inputs under `fixtures/`, read by name, with the digest of each stored
  sample checked by the suite.

### Modified Capabilities

None.

## Impact

- Research pages, reference pages and the research index gain content; no declared model choice
  changes.
- Weight records change their path prefix, so `local-models verify <package>` reads the new
  locations; the weights themselves are moved, not copied.
- `local-models doctor` no longer reports the ltx-2-mlx runtime as missing.
- Out of scope: the `local_ai_evals` package and its tests (superseded by this repository and by
  ETHOS host admission), deleting `~/projects/local-ai-evals` (a separate step on the owner's
  word), and a hosted archive or bundle of that repository.
