# Design

## Context

`~/projects/local-ai-evals` was frozen on 2026-11-14 with 57 tracked files: a `local_ai_evals`
package, 21 test files, two fixture directories, a `capabilities.toml` that lists 16 roles, 22
candidate identities and 4 considered ones, two design documents, and an untracked
`build/evidence/` of 180 directories and 3,903 files (188 MB). Its README holds the measured
result of each pilot and cites `build/evidence/<run-id>/` inside that repository. It has no
remote.

This repository already declares the same areas as capabilities, with `catalog/models.toml`,
`catalog/capabilities.toml`, dated pages under `docs/research/<capability>/` and
`docs/governance/evidence.md`. Two of its build paths predate the capability layout: the video
and music weights sit under `build/evidence/`, and the ACE-Step and ltx-2-mlx virtual
environments were installed from a directory `~/qwen4-bench` that no longer exists.

## Goals / Non-Goals

**Goals:**

- Each absorbed conclusion is readable where this repository keeps research: one dated page per
  affected capability, linked from its reference page and the research index, with its numbers
  and the evidence files they come from.
- Every citation resolves to a file on this host; every fixture the record names is present and
  its digest checked.
- The weights and the two environments follow the build layout the capability-layout Change
  declared.

**Non-Goals:**

- Absorbing the `local_ai_evals` package, its tests, its `pyproject.toml` or `uv.lock`. Its
  qualification flow (roles, candidates, run ids, headroom guards) is superseded by this
  repository's capability evaluations and ETHOS host admission.
- Re-running any pilot, changing any declared model choice, or promoting a candidate.
- Deleting or modifying `~/projects/local-ai-evals`.

## Decisions

- **D1 — One dated research page per affected capability.** Each pilot lands under
  `docs/research/<capability>/<date>-<slug>.md` with the date it ran (2026-10-12 for the original
  pilots; the Laya re-run on 2026-11-08 is a section of the text-classification page). The page
  keeps the pilot's scope, what passed or failed against its own threshold, the limits it
  recorded, and the evidence directories. Alternative: one page under
  `docs/research/workstation/`; rejected because capability is this repository's only directory
  axis for research, and reference pages already link their research per capability.
- **D2 — Evidence is copied whole to `build/evidence/local-ai-evals/`.** The page cites
  `build/evidence/local-ai-evals/<run-id>/`, which the evidence rule requires to be a file under
  this repository's `build/evidence/`. Copying the whole tree rather than the cited runs keeps
  every adjudication the record cites.
  Alternative: move the tree; rejected because the source repository must stay intact until the
  owner approves its deletion. The copy is untracked local evidence and is verified by count,
  size and a digest comparison after copying.
- **D3 — Two fixtures move in byte for byte, and the suite checks the stored sample's digest.**
  `fixtures/asr/{jfk.wav,reference.json,LICENSE}` and `fixtures/tts/reference.json` come from the
  source repository unchanged. `local_models.core.fixtures.load("asr/reference")` already
  resolves a subdirectory name. The spec delta `fixtures` states the contract: a fixture is read
  by its path below `fixtures/` without `.json`, and the suite recomputes the SHA-256 of each
  file a fixture JSON names. Alternative: keep the fixtures in the TTS and ASR capability
  packages; rejected because `fixtures/` is the declared shared corpus and two capabilities will
  use the speech sample.
- **D4 — Only measured checkpoints enter `catalog/models.toml`.** One original checkpoint was
  measured through a declared runtime and is not declared yet, so it is added:
  `qwen3-asr-1-7b-original` (`Qwen/Qwen3-ASR-1.7B`, revision `7278e1e7…`, runtime `mlx-audio`).
  The other original checkpoint named by the absorbed record,
  `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` (revision `0c0e3051…`), was not measured — one load
  attempt stopped on a resource guard — so it stays in its research page, not the catalog.
  Existing entries whose revision or licence the absorbed record gives and the catalog lacks
  are completed (`nemotron-asr-streaming-0-6b`, `fara-1-5-4b`, `laya-typed-decisions`,
  `laya-multilingual`). Candidates that were never installed or measured (clef, jev,
  higgs-tts, gemma-audio, qwen-image, ui-venus, the ACE-Step XL Turbo and LTX-2.5 original
  candidates, the four considered) stay in the research pages, because the catalog declares the
  current state of this host and every model there must name a declared runtime. The ACE-Step
  candidate (`ACE-Step/acestep-v15-xl-turbo`) is a different checkpoint from the declared
  `ace-step-1-5` (`ACE-Music/Ace-Step1.5`); the page records both and does not merge them.
- **D5 — The two weights trees move whole into `build/runtime/models/`.** `build/evidence/video/weights`
  becomes `build/runtime/models/video` and `build/evidence/music/weights` becomes
  `build/runtime/models/music`. Each tree moves with its manifest, download receipts and file
  lists because the paths inside them are relative to the tree; moving only model directories
  would split one package's records from its files. The weight records under `catalog/weights/`
  are relative to `build/`, so their prefixes change from `evidence/…/weights/` to
  `runtime/models/…/`. `local_models.core.paths` gains `MODELS = BUILD / "runtime" / "models"`
  and `models(name)`, and the two scripts that read weights ask it for the path instead of
  composing it from `evidence()`. Alternative: keep weights under `build/evidence/`; rejected
  because weights are current state, not evidence, and the capability-layout Change deferred the
  rename to this Change.
- **D6 — Both environments are rebuilt in place from their current source.** `uv sync` (or the
  editable install that produced them) runs in `build/evidence/video/ltx-2-mlx` and
  `build/evidence/music/ACE-Step-1.5`, so every `.pth`, `direct_url.json` and console-script
  shebang points at the path where the source lives now. No dependency version is changed
  (`uv.lock` and `pyproject.toml` stay untouched). Acceptance: `local-models doctor` no longer
  reports `runtimes.ltx-2-mlx` as missing, and each console script starts from the rebuilt
  environment.
- **D7 — Three evidence rules are added to `docs/governance/evidence.md`.** A fixture pass is
  not a qualification (installation, execution, qualification and consumer admission are
  distinct states; the pilot's rubric and its listening or human steps decide the rest); the
  parent recomputes the score from the raw output rather than trusting a number the model or
  scorer reports; and every run binds the inputs it rests on (source hash, model revision or
  digest, runtime and version, fixture hash, rubric, limits, resource profile, outcome, failures
  and cleanup). These are statements, so their owner is the governance document; the `fixtures`
  spec delta owns only the fixture contract.

## Risks / Trade-offs

- [Pages copied from a frozen README drift from the README] → The pages become the current
  record and cite the evidence directories, not the README; the source repository is frozen and
  later deleted.
- [Moving weights leaves a stale path in a page or script] → Before committing, search the
  repository for `evidence/video/weights` and `evidence/music/weights`; run
  `local-models verify` on all six recorded packages after the move.
- [The artifact of a venv rebuild differs from the original lock] → Both environments carry
  `uv.lock`; the rebuild uses the lock without upgrading, and the recorded runtime versions in
  `catalog/runtimes.toml` stay as declared; `doctor` confirms.
- [A copied evidence file is unreadable or differs from its source] → `cp -a` preserves modes
  and times; compare file counts, total bytes and a sorted digest list of both trees.

## Independent review (2026-12-17)

A reviewer who had not seen the Change read the whole diff and returned ten findings. Each is
answered in the files or here:

1. The multimodal-embedding page said neither candidate was measured. The absorbed evidence
   holds the `20261012T1600-embeddinggemma2-original-pipeline/` record of the original
   EmbeddingGemma 2 four-modality pipeline; the page now records that pilot and its limits,
   and keeps the jina challenger unmeasured.
2. The `computer-use` research page's `informs` pointed to a reference page that does not
   exist. It now names `reference/capabilities/README.md`, as the workstation survey does,
   and task 3.2 records that `computer-use` has no reference page.
3. The text-classification reference page gave one LAYA-Apple version for both pilots; the
   2026-10-12 pilot ran under 1.6.3 and the 2026-11-08 re-run under 1.7.0. Corrected.
4. The catalog and D4 said two measured original checkpoints enter the catalog; the original
   Qwen3-TTS checkpoint was not measured (one load stopped on a resource guard) and has no
   consumer. Its `catalog/models.toml` entry is removed and the page, proposal, CHANGELOG and
   D4 now name only `qwen3-asr-1-7b-original`; the D4 exclusion list no longer names the
   original Nemotron, which the catalog declares and the pilot measured.
5. The generation-shortlist page said there was no evidence directory and that the 2026-12-09
   pages measured both Qwen3.8 tags. Five Qwen admission or failure directories exist with no
   scored result; only `qwen4-35b-a3b` is measured on the 2026-12-09 page, and
   `qwen3.8:27b-q4_K_M` was measured on 2026-12-16 as the instruction-extraction sidecar's
   judge. Reworded.
6. The text-embedding page described a dated `/v1/embeddings` pilot with no evidence
   directory; it is the contract fixture of the evaluator in `~/projects/local-ai-evals`,
   exercised by its tests against a mock server, and the package itself was not absorbed. The
   page and indexes now say so and report no number.
7. D2 cited "the 42 bundles the preserved record names" with no source; the clause is removed.
8. Task 3.1 placed ACE-Step under speech-synthesis although its page is under music-generation;
   corrected. Evidence rule 3 now names the 2026-11-08 Laya run's `request.identity` as its
   measured example.
9. Evidence rule 1 said every absorbed record is marked `model_qualified: false`; 166 of the
   176 `result.json` files carry the field, none is true, and ten lack it. Corrected.
10. The capabilities index listed `computer-use` as installed but not measured and then called
    the Fara pilot its one measurement; the paragraph now gives its `untested` status and says
    the pilot records one first action, not a qualification.

A further read-only review of the same diff (`/ponytail:ponytail-review`, 2026-12-17) raised
two points: the text-embedding page and item 6 called the evaluator "absorbed" although the
package is out of scope, and `tests/core/test_fixtures.py` recomputed SHA-256 instead of
calling `local_models.core.weights.sha256`. The page and item 6 now name the evaluator of the
source repository and say the package was not absorbed, and the test calls `sha256`.

No finding remains open.
