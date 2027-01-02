# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `audio_eval.py` writes a `memory` row with the MLX peak and the process peak RSS of a speech-synthesis run.
- On 2027-01-02 that row recorded an MLX peak of 8.08 GB and a process peak RSS of 3.33 GB for `round-trip` (ticket 26352), and 8.66 GB and 6.32 GB for `clone-round-trip` (ticket 27751); both runs scored 2.63% character error rate.
- `local-models eval speech-synthesis clone-round-trip` runs the five-sentence round trip in a voice cloned from a 4.02-second FLEURS Chinese reference clip (`fixtures/tts/clone-reference.wav`); `audio_eval.py` takes `--clone`.
- On 2027-01-02 `clone-round-trip` (ticket 67418) scored the same 2.63% character error rate as `round-trip` in the next ticket (70409): the one difference in both was 「IP68」, written as 「IP六十八」 by the cloned voice's transcript and 「 IP 六十八」 by the default voice's; the cloned voice made longer audio for each sentence (4.16 to 5.92 s against 3.44 to 5.36 s).
- `local-models eval reranking recall --reranker mmarco` scores the same candidates with `mmarco-minilm-l12`, the cross-encoder Hindsight uses (default `jina` unchanged); both snapshots come from the catalog.
- On 2027-01-02 `mmarco-minilm-l12` ran the same reranking sets as the chosen jina reranker: 19 of 20 clean targets first (jina 20), and after each of the four `--hard` shortlists 11 of 20 first and 19 of 20 in the top five (0.6B plain, 0.6B instruct, 8b plain, 8b instruct: jina 13, 12, 12 and 12 first, 19, 19, 19 and 20 in the top five).
- On 2027-01-02 the bf16 original `google/embeddinggemma-2` (ticket 45071) ran the image and text tasks too: 83.6% first and 98.2% top five on 500 images, 80.0% and 100% on the 100-image Chinese row, 95.0% and 100% on the 100-image English row, 100% on the text row; its audio rows equal the 2026-12-09 bf16 run.
- On 2027-01-02 `embeddinggemma-2-4bit` scored 100 Flickr8k images against 500 Chinese captions translated by `qwen4:35b-a3b-q4_K_M` (ticket 21221): 87.0% first and 100% top five, against 95.0% first and 100% top five for the English captions of the same images; the 500-image English row stayed 85.2% and 98.6%.
- `local-models eval multimodal-embedding cross-modal --zh-captions` also scores the Chinese captions of a 100-image Flickr8k fixture (translated by `qwen4:35b-a3b-q4_K_M`) against the images, and the English captions of the same images in the same run.
- On 2027-01-02 filmkit's narration pause validation was run on the 2026-12-23 real-recording alignments: it accepted the collapsed Chinese whole alignment (0 refused pauses, 174 repeated item starts) and refused English at long unmarked pauses (33 whole, 21 chunked, 7 in both).
- On 2027-01-02 GLM-OCR alone read the multi-column book page the pipeline had read on 2026-12-23 (ticket 34281): 17.3 s, plain text, including the page header and footer and the diagram labels, which the pipeline keeps only as images; the readings differ in order in one band and in one word.
- `local-models eval document-ocr glm --page PATH` reads one named page with GLM-OCR alone and no scoring, keeping the reply text and its time.
- `llama-long-context` takes `--only NAME` to run one named case, such as `multi-10`, and records the name in the report.
- On 2027-01-02 `llama-long-context` on `nemotron-3.5-super-vl-120b-a12b-q4-0` (ticket 29078) found the single needle at 0, 10, 50, 90 and 99 % of a 131,132- or 131,133-token prompt (245.3 to 269.0 s, 488.6 to 535.7 tokens a second prefilled, 69.5 to 70.4 GiB resident); the ten-needle prompt returned HTTP 503 after the server was stopped on memory pressure.
- On 2026-12-31 the reranker was run over the top-20 shortlists of `qwen3-embedding:8b` (plain and with instruction) and of the 0.6B model with instruction; reranking gave 12 of 20 first and 19 or 20 of 20 in the top five, against 13 and 19 after the 0.6B plain shortlist; `rerank_eval.py` gained `--embed` and `--instruct`.
- `docs/guides/releasing.md` now describes the `accepted_ff` release mirror: closeout fast-forwards `main` to the accepted head, and `ethos land --release` uses the accepted head for both coordinates and only signs the tag.
- A `Limits and unproved` section was added to the `image-generation`, `multimodal-embedding` and `reranking` reference pages, and a test now requires every chosen-capability page to declare its five sections.
- `docs/guides/releasing.md` records the steps that cut a release: the release Change, proof, closeout, the signed tag, publishing `dev`, `main` and the tag separately, and retiring the lane.
- The video-generation re-run on the rebuilt ltx-2-mlx environment continued on 2026-12-30: image to video kept the first frame (PSNR 38.5 and 41.1 dB) for LTX-2.3 and LTX-2.5; two-stage with LTX-2.5 ran without `--low-ram` in ticket 10682 (247.6 s, 31.9 GB peak) and with it in ticket 60620 (363.5 s, 23.9 GB); a separate 2026-12-09 run with `--low-ram` took 413 s and one without it was stopped for memory pressure at 20.2 s; and looking at the judge's four-frame tiles overturned the ocean, ocean-repeat, ocean-hd and sign "no" answers (4 of 5 for LTX-2.3, 7 of 8 for LTX-2.5), keeping the dog's fur colour as a strict call.
- The vision judge was run on 2026-12-30 for the 8-second, 16-second and 2026-12-30 image-to-video and two-stage video clips (1 to 3 of 3 "yes", no control clip), and a look at their four-frame tiles showed waves, a sandy beach and warm golden light in all seven.

### Changed

- The 2027-01-02 EmbeddingGemma 2 bf16 page now records that the other cached snapshot
  `914f7f89` holds the same files as `f9972ac` apart from `README.md` and `.gitattributes`
  (sha256 compared), so it is the same weights and was not run.

## [0.3.0] - 2026-12-29

### Added

- `docs/guides/rewriting-history.md` records how tracked paths are removed from the whole history, re-signed and confirmed.
- `local-models eval video-generation` was run again on the ltx-2-mlx environment rebuilt on 2026-12-17 with LTX-2.3 and LTX-2.5: both made all 8 clips (LTX-2.3 51.4–94.7 s for the 4-second clips and 144.0 s at 1280×704; LTX-2.5 55.0–89.3 s and 151.8 s), each repeat matching the first by sha256; one 8-second `ocean` clip took 95.8 s (LTX-2.3) and 98.4 s (LTX-2.5) and one 16-second clip with LTX-2.5 253.9 s at 31.1 GB peak; the judge said yes to 19/24 (LTX-2.3) and 16/24 (LTX-2.5) against 2/24 and 1/24 for the control, and the recogniser transcribed the speaker clip word for word for both models.
- `local-models eval music-generation generate` was run again on the ace-step environment rebuilt on 2026-12-17: all 20 songs were produced, 20.0–62.3 s a song, peak memory 16.8–19.0 GB. Their lyric error was measured on 2026-12-29: median 9.4% Chinese and 7.3% English.
- A test keeps the `docs/` tree to the role homes `docs/README.md` declares and checks that every page declares its `subject`, `role` and `state`.

## [0.2.0] - 2026-12-29

### Added

- A 2026-12-28 data-department survey covers the standard-component model family (Grafana,
  Prometheus/PromQL, Loki/LogQL, Kubernetes, Ansible, Terraform, Airflow, dbt, Flink SQL,
  Kafka, SIEM/Sigma), query authoring, monitoring and alerting, analytics, data quality, schema
  matching, regulated formats (ISO 20022, XBRL, FHIR) and the Toto 2.0 family, with new dated
  candidate pages under `code-completion`, `text-classification`, `text-generation`,
  `query-authoring`, `entity-resolution`, `policy-learning` and `time-series-forecasting`.
  `docs/governance/surveys.md` owns the candidate-survey method; candidates are merged into one
  `candidates.md` per capability.
- A 2026-12-27 data-department model survey follows the data department's charter, organisation
  model and production-quality guide across information collection, development and production,
  production operations, analysis and modelling, data science, platform engineering and
  infrastructure. `catalog/capabilities.toml` gains three omitted capabilities named there —
  `text-to-sql`, `entity-resolution` and `web-extraction` — each with a research directory and
  candidates; log anomaly detection and log parsing candidates sit under `anomaly-detection`.
- `catalog/capabilities.toml` lists six omitted capabilities named by the 2026-12-26 quant-finance survey: `entity-relation-extraction`, `anomaly-detection`, `symbolic-regression`, `causal-inference`, `policy-learning` and `pii-redaction`, each with its reason; six capability research directories under `docs/research/` carry their candidates, and the quant-finance survey now maps each model kind to its capability. The omitted translation, time-series forecasting, tabular prediction and safety filtering candidates also moved to their capability research directories.
- The candidate tables of the eleven chosen capabilities the 2026-12-26 quant-finance survey
  names, and of `code-completion`, moved from the survey to
  `docs/research/capabilities/<capability>/candidates.md`; the survey links them,
  and the research index lists every page.
- Dory 2.0-4B (`NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16`) loaded on a local build of the draft
  llama.cpp dory2 pull request (`shan18/llama.cpp` branch `nemotron-academia`) on 2026-12-26:
  ready in 9.1 s, 8.58 to 8.92 GiB resident; the short Chinese prompt answered and the math
  and code prompts stopped at the 700-token cap, 24.3 to 25.5 tokens a second; the research page
  and the text-generation reference page record it.
- Dory 2.0-4B on the same build at a 2,048-token cap, 2026-12-27: the code prompt stopped
  normally after 495 tokens and the math prompt still ended at the cap with an empty `content`
  (the reasoning reached the units digit of 3^100, 1); 21.3 to 23.2 tokens a second by wall
  time, 8.58 to 9.00 GiB resident; the research page and the reference page record it.
- Automatic language detection was repeated on mlx-audio 0.6.13 on 2026-12-27 on the first
  100 FLEURS clips: 0.6B 7.02% and 1.7B 6.28%, the same text as the 2026-12-17 check for 100 of
  100 clips in both models.
- The five synthesized sentences under white noise were repeated on mlx-audio 0.6.13 on
  2026-12-27 as the new declared evaluation `speech-recognition synth-noise`: 0.6B character
  error rate 2.63% clean and at 20 dB, 4.39% at 10 dB and 2.63% at 5 dB, against the 2026-12-09
  table's 2.63% at 10 dB and 4.39% at 5 dB.
- The model-free `speech-alignment onsets` check was run again on mlx-audio 0.6.13 on 2026-12-27
  after a new `synthetic` run; `onsets` now reads the newest synthetic report and compares each
  sentence's last word end as well as its first word start with the waveform: starts within
  90 ms of the acoustic onset, ends late by 50 to 150 ms in Chinese and 120 to 500 ms in English.
- `potion-code-16m`, the catalog alternative for `code-retrieval`, was measured beside the
  chosen `blink-code-16m` on this repository with semble 0.9.2 on 2026-12-27 (936 chunks):
  the two tie on description hit@1 at the default hybrid (0.400) and with reranking off blink
  is ahead (0.742 against 0.683); `blink_eval.py` gains a `--model` option that records the
  model in the evidence file.

### Changed

- `audio_eval.py` passes the model's language name `chinese` to the TTS call instead of `zh`, which the model ignores and leaves the language to detection.
- **BREAKING** No tracked file name carries a date: measurement records and shortlists are
  renamed to their subject, with links and subjects updated. Daily retrospectives, working
  plans and superseded snapshots are no longer tracked; the local copies and the copies in
  the Git history were then deleted, and the history was rewritten without them. Host-private
  paths and private-repository names are replaced with neutral wording in tracked documents.
- The GitHub publication peer declares the role `public_distribution`, because the repository
  is public; the publication specification states the public case beside the private one.
- **BREAKING** Candidate research is one undated `candidates.md` per capability and each scenario
  has one undated `survey.md`; the dated candidate pages and dated surveys are removed and their
  content merged. Dated measurement records keep their dates as evidence.
- The catalog's Ollama version is now 0.40.26, the version found on this host on 2026-12-28.
- **BREAKING** `text-to-sql` is renamed to `query-authoring`, one capability for writing a query
  in SQL, PromQL, LogQL and other query languages; `code-completion` now covers code or
  configuration for a named tool. Research is grouped by axis under
  `docs/research/capabilities/`, `docs/research/scenarios/` and `docs/research/workstation/`,
  and each directory keeps one index.
- The repository moves to ETHOS 0.3.0-beta.4 (`rebind-ethos-0-3-0-beta-4`): the pin in
  `.config/mise/config.toml` and the `.config/mise/mise.lock` entry move from 0.3.0-beta.3,
  which brings the default forge template set, the `document-role-home` obligation, `style`
  among the commit types, and the fixes to spec-free Change acceptance and commit-range
  admission.
- `docs/guides/running-on-this-host.md` notes that `queue-ticket.py` runs the command in the foreground under the ticket and how to start it detached and wait for its `RELEASED` line in the `--log` file when a background task may be ended before the ticket is released.
- `openspec/config.yaml` gains the paradigm's shared design rule on derived measures and
  protected outcomes. The third-party tools move to the latest stable releases the 24-hour age
  admits: uv 0.14.0, ruff 0.17.8, node 26.15.1; `uv.lock` moves pygments to 2.21.1. No
  requirement of a specification changes (`skip_specs`).
- `catalog/runtimes.toml` declares mlx-audio 0.6.13, mlx-vlm 0.8.6, hindsight-embed 1.4.1 and semble 0.9.2, the releases this host has.
- The Nemotron tier package `nemotron-3.5-super-vl-120b-a12b-q4-0` passed all 16 checks of the four scored smoke answers on 2026-12-24, passed the math question at all three levels of its thinking switch on 2026-12-26, and found the needle at the start of a 131k-token prompt on 2026-12-26 before the server was stopped on memory pressure (the other five needle cases have no result).
- The emotion evaluations of audio understanding, music transcription and the listening check of video generation were run again on 2026-12-24 on mlx-audio 0.6.13 and gave the same answers.
- The Chinese sound questions were run again on mlx-audio 0.6.13 on 2026-12-24: the same answers on the 320 recorded clips, and 6 of 72 backgrounds named behind speech, 10 before, on newly synthesized speech.
- GLM-OCR, its pipeline and the three English tasks of audio understanding were run again on 2026-12-23 on mlx-vlm 0.8.6 and mlx-audio 0.6.13, and gave the same answers as before.
- The speech pages rest on runs of 2026-12-23 on mlx-audio 0.6.13: recognition gives the same text as before for every recording, clean and under noise, alignment the same start for every sentence of the real recordings, and synthesis the same error rate.
- The reranking page rests on a run of 2026-12-23 whose evidence is kept, and no longer credits reranking with 95% in the top five, which the 0.6B embedding alone already has.

### Removed

- The consumer `symphron`, which removed its judge on 2026-12-19.
- **Breaking:** `local-models eval instruction-extraction`, its eight evaluations, the sidecar `judge.py` and their specification. Nothing ran them any more. The catalog lists the capability as `omitted`, and the research pages keep what was measured.

## [0.1.0] - 2026-12-23

### Added

- `local-models`, a command with three verbs: `doctor` compares the catalog with this host, `verify` recomputes a weights package's sizes and hashes, and `eval` lists every evaluation or runs one in its runtime's interpreter, refusing heavy ones outside a host ticket.
- `catalog/`, the one declaration of capabilities, models, runtimes, consumers and weight records.
- One reference page per capability under `docs/reference/capabilities/`, and the evidence rules in `docs/governance/evidence.md`.
- The proof's two code gates, `static` (Ruff) and `behavior` (the suite with coverage), declared in `.ethos/profile.toml`.
- `.ethos/release.toml`, which declares the private GitHub repository as the one publication peer.
- The dated pilots and candidate shortlist of the earlier local evaluation repository, as research pages under `docs/research/<capability>/` with their evidence under `build/evidence/local-ai-evals/`, and the shared fixtures `fixtures/asr/{jfk.wav,reference.json,LICENSE}` and `fixtures/tts/reference.json`.
- `catalog/models.toml` declares `qwen3-asr-1-7b-original`, and completes the revision and licence of `nemotron-asr-streaming-0-6b`, `fara-1-5-4b`, `laya-typed-decisions` and `laya-multilingual`.
- Three evidence rules in `docs/governance/evidence.md`: a fixture pass is not a qualification, the parent recomputes the score from raw output, and every run binds the inputs it rests on.
- `local_models.core.paths.models()` gives the directory of a downloaded weights package.

### Fixed

- `local_models.core.host` holds the host's swap and memory-pressure readings once, for the video and music measurement scripts.
- `local_models.core.paths.derived` derives a sibling report path and refuses one that equals its input; the video and music scripts derive their judge, listen, transcripts and rated reports through it.
- `catalog.Model.snapshot()` is the one mapping from a catalog model and its pinned revision to its Hugging Face cache snapshot; the OCR script and the pipeline runner use it, and the pipeline waits against a monotonic clock.
- The Chinese sound parser scopes a denial to its clause, so "没有雨声" is silence and "不是狗叫，是警笛" names the siren; the recorded 2026-12-10 numbers are unchanged.
- The multimodal embedding report records the picture token counts it observes.
- A live replay run writes its own seconds ledger, so two runs on one day do not share rows.
- The review page substitutes its four placeholders in one pass.
- `project_items` and `proposals` parse arguments with `argparse`; `score` handles zero and one judged row; `judge_items --check` accepts an empty source; `eval_set.boundary` refuses empty rows; `project_items` refuses an empty source.
- Duplicate imports and repeated path inserts are removed from the measurement scripts; `reorder_regions` and `symphron_samples` drop their `--selftest` entry points, whose checks live in the test suite.
- The text-embedding shortlist page names where the evaluator's repository is archived instead of the removed earlier local evaluation repository.

### Changed

- The repository is organised by model capability: measurement scripts moved from `bench/<modality>/` to `src/local_models/capabilities/<capability>/scripts/`, and the shared corpora to `fixtures/`.
- The documents are in English, in ETHOS's role homes; dated records are split by capability under `docs/research/`, and the Chinese originals remain in Git history.
- The OCR pipeline's shell runner is replaced by `local-models eval document-ocr pipeline`.
- The video and music weights moved from `build/evidence/{video,music}/weights/` to `build/runtime/models/{video,music}/`; their records, the two measurement scripts and the weights guide follow.
- The ACE-Step and ltx-2-mlx environments were rebuilt at their current paths from their locks.

### Removed

- `bench/`, its path and fixture modules, and the Markdown weights record with its shell check; `catalog/weights/` and `local-models verify` replace them.
