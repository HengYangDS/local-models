---
subject: local-models:research:workstation:2026-12-12-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-12: qwen4-bench (local model survey)

This page is the daily retrospective of 2026-12-12, kept as a dated record. It is translated from the Chinese original, which is in git history at `docs/retro/2026-12-12.md`. File and page names are those of that day; where a page has since moved, its link points to the page that now holds its content, and moved scripts are named by their current path.

## Goal and result

Measure the last remaining mode of video generation: the `--two-stage` high-quality flow (dev model + CFG). Achieved: the flow runs end to end on this host, but the default loading triggers memory pressure, so `--low-ram` is required.

## Facts and evidence

- Weights: downloaded the missing `transformer-dev.safetensors` (20.6 GB) and `ltx-2.5-22b-distilled-lora-450-bf16.safetensors` (8.9 GB); both sha256 checks passed (`video/weights/ltx25-dev-done.json`, 15:30:57Z); the whole 2.5 package is 70 GB.
- First attempt (default loading): the watchdog stopped it at 20.2 seconds on pressure level 2, while it was loading the dev weights; no frames came out (`video/gen-ts-1.log`).
- Second attempt (`--low-ram`): finished in 413.2 seconds, 4.04 seconds / 97 frames / 768×512, peak 23.88 GB (below the distilled flow's 25.7 GB), swap did not grow (`video/gen-ts-lowram-1.log`, `lowram-two-stage-v25-ocean.mp4`).
- Timing by stage: stage one 30 steps × 4 forward passes, about 14.2 seconds per step; stage two 3 steps, 8.0 seconds per step; decoding 11.0 seconds. The distilled flow at the same size takes about 80 seconds; the two-stage flow about 5 times as long.

## Root causes and corrections

- **The default loading does not fit**: Gemma stays resident after encoding, and loading the 20.6 GB dev weights on top drives pressure to 2. Correction: `--low-ram` streams the blocks, and the peak drops to 23.9 GB, lower even than the distilled flow. The report now says "must add --low-ram".
- The watchdog's new rule (stop at pressure level 2 as well) worked correctly on the first attempt and avoided one memory squeeze.

## Unproved

- The image quality of the two-stage and distilled flows was not compared objectively (no judging or reference scoring).
- Clips longer than 16 seconds, character consistency and Wan 2.2 were not measured.

## Next steps

No gap that must be filled; everything left is an on-demand variant. Wan 2.2 stays deferred.

## Afternoon: moved into projects/local-models, verification records added

### Facts and evidence

- Move: the 47 scripts and 4 documents of `~/qwen4-bench` moved into this repository; the sha256 of all 52 files matched before and after the move; the old directory held only `__pycache__`, which was deleted, and the directory was removed.
- Reread `agentic-workstation-notes/models.md`: Ollama has a new `qwen4:35b-a3b-q4_K_M` (36,981,025,364 bytes, pulled 12-09 21:47, for the OCR evaluation); the Hugging Face cache has new metadata for FLUX.2-klein-4B, `convaiinnovations/laya`, a new revision of `google/embeddinggemma-2`, `minishlab/blink-code-16M-int8` and `mlx-community/embeddinggemma-2-4bit`, and three snapshots gained small files. The three check commands (Ollama service, Ollama files, Hugging Face cache) all passed.
- This repository's [`docs/models.md`](../../guides/weights.md) (now `catalog/weights/` and the weights guide): per-file sha256 for 109 files in six packages; the check command in the file ran to the end with all six packages `matches`.

### Root causes and corrections

- The first recomputation compared the 40-character Git blob ids in the list as if they were sha256 and reported 47 false failures. Correction: choose the hash function by the length of the expected value (64 characters: sha256; 40 characters: `git hash-object`); after the rerun only 2 real differences remained, both in ACE-Step.
- ACE-Step's `configuration_acestep_v15.py` (212 bytes locally, a forwarding shell) and `modeling_acestep_v15_turbo.py` (108,712 bytes locally) are written by the installed ACE-Step package and differ from the upstream revision (13,130 and 96,036 bytes); `.gitattributes` and `README.md` are not in the download list `files.txt`. The record states both points and says that it records the copy that actually runs locally.

### Unproved

- Which version the two `.py` files written by the package come from, and how they differ from upstream: only their sizes were compared, not their content.

### Next steps

Nothing required; the script paths in `agentic-workstation-notes/local-models.md` now point to this repository.

## Afternoon to evening: coverage inventory, two OCR questions, embedding remeasured

### Goal and result

Three things: turn "which tasks have a model and which do not" into a table that can be looked up; move OCR from "one model" to "a pipeline that outputs coordinates, tables and formulas"; and replace the weakest evidence in the whole repository (text embedding had only 20 easy questions) with a remeasurement on hard questions. The first two were finished and committed. For the third, the script was written; the first full run exposed a scoring defect midway, so it was stopped, fixed and rerun; the results came out at 11:24:35Z and are written into three documents.

### Facts and evidence

- Coverage inventory (`f6e9035`, 12:04): 13 categories covered and measured, 7 groups installed but not measured, 9 categories with nothing (8 of them with a written reason for not installing).
- OCR two-model comparison (`8599d9a`, 12:52): back to back in one ticket, 04:47:26–04:48:32Z, two evidence files. GLM-OCR got 8 of 9 items right character for character and missed 4 characters at blur σ=2.5, 1.2–1.4 s per page; Qwen4 got seven items fully right and missed 1–2 characters each on perspective, photo and σ=2.5, 4.5–11.3 s per page (`ocr-glm-044832.out`, `ocr-degraded-044817.out`). Both ran on the same pages with the same set of degradations, so the numbers are comparable.
- The comparison had failed twice before: the first run output 8 characters (`ocr-glm-041222.out`, character accuracy 0.022), the second 469 characters, all of them the repr of `GenerationResult` (`ocr-glm-041613.out`, 0.117). From the third, `ocr-glm-044308.out`, it was right, with the same content as the final one.
- GLM-OCR's official SDK pipeline (`edb934e`, 16:41): `glmocr` 0.1.5 installed into the uv tool directory (1.0 GB, torch included); layout by `PP-DocLayoutV3`, 0.6–0.9 s per page on CPU, 25 label classes; the whole pipeline did two pages in 53 seconds (4 concurrent, 26.8 s/page). Each region outputs `bbox_2d`, `polygon`, label and content; tables are restored to HTML tables, formulas to `$$`. Text coverage on the synthetic page was 0.978, against 1.0 for reading the whole page directly; the difference comes from 「发布」 ("publish") read as 「评审」 ("review") and one extra duplicated line. Page 5 of the sample book kept only 2 regions; the headers and footers were merged or dropped by post-processing (`build/evidence/glmocr-out/`).
- clef-flash (found at `abb7442`, 17:00; deleted at `e6bb7e5`, 18:47): Cloudflare's 9B decision model; locally there was only the 243 MB head, and the 18.8 GB backbone was missing. Deleted the whole 2.7 GB; `agentic-workstation-notes/models.md` was regenerated in the same batch and all three checks passed.
- Embedding remeasurement on hard questions: the script `src/local_models/capabilities/text_embedding/scripts/embed_hard.py`. The first ticket was queued at 10:56:41Z and stopped by me at 11:04:56Z. Of the 150 T2Reranking questions, 4 had no positives (sample lines 10, 40, 56 and 90); nDCG divided by zero and gave NaN, and MAP counted these 4 as 0, which pulled MAP down by about 1.7 percentage points (4/150×0.6399). Fix: the 4 questions leave the scoring, their passages stay in the pool as distractors, and the `start` event and the evidence JSON each record a `dropped_no_positive`. The smoke test after the fix (12 questions, which happened to include line 10) ran through: 11 scored, 1 dropped, wall clock 19.7 s, CPU 25.3 s, ratio 1.28. A new ticket was queued at 11:06:48Z and was running at the time of writing.
- Remeasured results (same ticket, 11:07:23–11:24:35Z, 146 scorable questions): 8B with instruction hit@1 0.630, MRR@10 0.761, nDCG@10 0.725; 0.6B with instruction 0.569 / 0.737 / 0.705; e5-small (384 dimensions, CPU) 0.610 / 0.752 / 0.692. On near-synonym questions e5 is best (0.45), 0.6B with instruction next (0.40). Encoding the 2,518 passages took 766 / 168 / 65 seconds respectively; query p50 was 65 / 32 / 5 ms. The old conclusion "0.6B beats 8B" holds only on the 20 easy questions; on hard questions 8B leads by 6.2 points (`embed-hard-112435.out`).
- Two things found along the way: the coverage document does not pass Prettier (`prettier --check` reports `docs/research/模型覆盖-2026-12-12.md`, now the [coverage snapshot](2026-12-12-coverage-snapshot.md)); and semble 0.7.4's default model for semantic search is `minishlab/blink-code-16M-int8`, preloaded when the MCP server starts, so recording it as "installed but not measured" in the coverage document is not accurate — it runs on every search; only its quality has never been measured.
- Bindings of this host's three memory components (configuration read only, no tokens read): Hindsight uses `qwen3.8:27b-mlx` for generation, `multilingual-e5-small` for embedding and `mmarco-mMiniLMv2-L12-H384-v1` for reranking.

### Root causes and corrections

1. **The prompt was not formatted, and the text was taken from the wrong object.** mlx-vlm 0.8.4's `generate` takes an already formatted prompt; without `apply_chat_template` there is no `<|image|>` placeholder, the model sees only 4 tokens and emits EOS at once; at the same time the code took the repr of `GenerationResult` as the text. Correction: format first, take `result.text`, and check on CPU that `input_ids` grows from 4 to 2,520. The root cause was not the model but not verifying the input shape first: a shape check without loading weights would have shown it in a few seconds.
2. **I wired in a third-party SDK without first reading the source that builds its requests.** `glmocr parse` takes only one input, and passing a second makes it exit with 2 at once; writing the display name in the request body's `model` makes the mlx-vlm server look it up on HF as a repository name. Both are written into the [deployment practice](2026-12-12-deployment-practice.md). The correction is to grep the code where the SDK builds its request first, then decide the parameters.
3. **The wrapper script was written for the success path only.** `run.sh` did not pass through the inner exit code, so the ticket showed rc 0 while `glmocr` had failed; after the keeper pointed it out, it was changed to `exit "$STATUS"`.
4. **A small-sample smoke test does not cover the edge cases.** The first smoke test used `--limit 5`, which stopped just before the 4 edge-case questions, so the metric defect did not show. Correction: the script explicitly drops questions without positives and counts them in the event; a smoke test either picks edge cases deliberately or first asserts "no NaN" on the metrics.
5. **A number was attributed to a mechanism that had not taken effect.** The two "with instruction" groups of the old test actually sent the same request: Ollama ignores the `instruction` field, and the vectors with and without it were identical. This is a problem of fidelity, not only a technical one. Correction: the instruction is written into the query text as the model card says; the sentence "may be ignored, unproved" in the survey report (its embedding part is now [the text embedding page](../text-embedding/2026-12-09-text-embedding.md)) is corrected together with the remeasurement.
6. **Records were kept by task category instead of by consumer.** The coverage document says "text embedding defaults to 0.6B", but the largest consumer on this host, Hindsight, uses e5-small with mmarco reranking, and semble uses blink-code. The document did not answer "who is pinned to which model, and who upgrades it", so the word "default" has no one on this host responsible for it.
7. **I did not use the existing ticket tool and wrote START/DONE by hand.** `~/.local/libexec/agent/queue-ticket.py` (linked to `libexec/` in the notes repository) was written for exactly this: it first checks itself against rules 2, 4 and 9, marks the ticket's holder from `ETHOS_ACTOR`, after queueing reads the file name and `since` from the queue file, and records `RELEASED` at the end — exactly the three moments START/DONE need. Today both tickets called `ethos host run` directly, so the ticket's owner field was empty and the queue time was inferred afterwards; the keeper corrected me four times (a missed report, the owner field, the time zone, the exit code). The root cause was that the local-models rules said only "report to the keeper", not which tool to report with, and in a new repository I followed the letter of the rules and redid something already solved. Correction: every ticket in this repository goes through that script, with `ETHOS_ACTOR=agent:claude:session:<会话 id>` set (`<会话 id>` is the session id).
8. **The format check was not part of the gate.** The coverage document was changed three times in one day, and the last change did not pass Prettier.

### Unproved

- The numbers of the first embedding ticket are void; the remeasurement is a single run; T2Reranking was translated from an English retrieval set, and another dataset may not rank the models the same way; query latency was high this time (other sessions had tickets at the same time), which was not checked separately.
- The SDK pipeline ran on only two pages; why the headers and footers were dropped, and whether they can be kept, is not verified; for coordinate accuracy there are no annotated boxes to compare against.
- Mem0's embedding configuration was not found; `~/.mem0/config.json` has no model field.
- Qwen4 on perspective missed 99 characters on 12-10 and 1 character on 12-12; this shows only that a single run is no evidence of stability; the cause was not investigated.
- The counts at the top of the coverage document ("5 models in Ollama, 28 repositories") held only at the last regeneration; after clef-flash was deleted today they were not recounted one by one.

### Next steps

1. Write the embedding results into the coverage document, the deployment practice and the survey report, and correct the old statement that "instruction may be ignored" (me; done in this round).
2. Add to the coverage document a section on the bindings of this host's three retrieval components, and give each of the 13 categories' rows a consumer column; move blink-code from "installed but not measured" to the measured table (me; done in this round, see groups B and C at the end).
3. Write the metric assertions, the consumer convention and the ticket tool into `AGENTS.md`, and fix Prettier in the same batch (me; done in this round).
4. From the next ticket on, go through `~/.local/libexec/agent/queue-ticket.py` and set `ETHOS_ACTOR`; the rule is already in `AGENTS.md` (me; to be verified at the next ticket).

## Night: groups B and C (code retrieval and consumers)

### Goal and result

Do B and C in the order planned in the evening: first measure the code retrieval model that semble already uses but nobody had ever measured, then add "who uses it" to the coverage table. Both are done: B has numbers, and C added a consumer column and a format gate. B was then rechecked on a TypeScript corpus; the direction held, but one sentence of the conclusion had to be rewritten.

### Facts and evidence

- B, first round (22:3x): `src/local_models/capabilities/code_retrieval/scripts/blink_eval.py`; the corpus was this repository's 486 code chunks, using semble 0.7.4's own index and search. 70 behaviour questions (the first paragraph of each docstring as the query, the chunk holding the definition as the target), 43 symbol questions (the definition's name itself) and 10 handwritten Chinese probes; four settings ran in the same round (`build/evidence/blink-143339.out`).
- First-round results: default hybrid with reranking, behaviour questions hit@1 0.571, hit@5 0.843, MRR 0.700; reranking off 0.829 / 0.886 / 0.843; pure BM25 0.529 / 0.871 / 0.686; pure vector 0.500 / 0.786 / 0.618. Symbol questions: default 0.488 / 0.535 / 0.516, pure BM25 0.488 / 0.721 / 0.575, reranking off 0.279 / 0.605 / 0.412. Indexing 0.3 seconds, about 1 millisecond per query, CPU only.
- Recheck (23:1x): the script gained `--root` to switch corpus and accepts TypeScript `/** */` comments as a question source; the question bank is cut by query hash to 120 per type, and the Chinese probes are resolved only in this repository. The new corpus `teamai-cli` (a TypeScript monorepo) indexed to 37,311 chunks, building the index took 6.0 seconds, and the median per query was 2.6–3.9 milliseconds (`build/evidence/blink-teamai-cli-151534.out`).
- Recheck results: behaviour questions default 0.400 / 0.558 / 0.471, reranking off 0.583 / 0.708 / 0.647, pure BM25 0.342 / 0.550 / 0.430, pure vector 0.275 / 0.575 / 0.390. Symbol questions default 0.900 / 0.917 / 0.909, pure BM25 0.908 / 0.908 / 0.911, pure vector 0.617 / 0.642 / 0.631, reranking off 0.250 / 0.683 / 0.432.
- This repository rerun with the refactored script: 491 chunks, 72 behaviour questions, 45 symbol questions; behaviour questions default 0.569, reranking off 0.792; symbol questions default and pure BM25 both 0.511 (`build/evidence/blink-smoke-151502.out`). The 5 extra chunks are exactly `blink_eval.py` itself growing from 12 chunks to 17 in the refactor (measured by indexing the two versions of the script separately); the 2 extra behaviour questions and 2 extra symbol questions come from its new docstrings. The corpus itself changed; this is not measurement jitter.
- Chinese: the 10 probes had empty ranks in all four settings. The cause is certain: semble's tokenizer regex accepts only `[a-zA-Z_][a-zA-Z0-9_]*`, a Chinese query splits into zero tokens, and BM25 gets no signal; the remaining vector comes from a 16M static model trained only on English code, and its ranking is close to random. The automatic weighting gives such queries 0.5, half to each signal, and they still all miss.
- C: the coverage table gained a column "who uses it (pinned consumers)". Qwen4 goes to archpub, rethinking-work, guidelines, dmgr (no samples) and symphron (not yet wired in); ASR 0.6B, alignment and TTS go to filmkit; the text embedding row notes that Hindsight actually uses e5-small; the reranking row notes that Hindsight uses mmarco; 5 rows in the table say "none", meaning that no project pins them.
- C: `AGENTS.md` gained a rule: after changing documents, run `prettier --check --prose-wrap preserve docs`, which must pass before a commit. The repository has no pre-commit configuration, so the committer runs this check.
- Commits: `b1b8c6c` (the script and the first-round numbers in two documents), `cbe1b0e` (the consumer column, the reason for not measuring potion, the format gate), `01ff017` (the recheck and the rewritten conclusion).

### Conclusion

On both corpora **behaviour-description queries are dragged down by reranking**, in the same direction: this repository 0.829 → 0.571, teamai-cli 0.583 → 0.400. **On symbol queries the default setting only ties pure BM25** (0.488 against 0.488, 0.900 against 0.908); what reranking does is recover the loss caused by the dense signal (with reranking off only 0.279 and 0.250 remain), not beat literal search. The first round wrote "reranking lifts the symbol questions from 0.279 to 0.488", which reads as reranking being better than BM25; after the recheck it was rewritten as above, and the coverage document and the deployment practice were updated to match. The operating advice is unchanged: pass `rerank=False` when searching by behaviour description, and use `rg` to search code in Chinese.

### Root causes and corrections

1. **Parsing by chunk yields fragments.** The first version looked for docstrings in the AST of the index chunks and found only 12 questions: most chunks start in the middle of a function body, and `ast.parse` throws a syntax error straight away. Changed to parse by file and map each definition line to its chunk; the bank grew to 70 questions. A measurement script's sample size depends on how it takes its samples; checking that the sample size is sane matters more than looking at the metric.
2. **The probes matched definitions by string, written as `class E5(`.** A class definition has no parentheses, so only 9 of the 10 resolved; with the full string it was 10/10. A count mismatch is an assertion failure; `len(hits)==1` should not skip it silently.
3. **Refactoring the sampling logic dropped another kind of sample.** Rewriting the question bank for TypeScript dropped Python's module docstrings, and this repository's bank fell from 70 questions to 45; it was found only by comparing sample sizes on the spot, and after they were restored the runs were comparable. This has the same origin as item 1: whenever sampling changes, check the sample size in the same batch.
4. **An "effect" must name the query type and also the control group.** Reporting only behaviour questions makes reranking look harmful; reporting only symbol questions makes it look beneficial; and the "gain" on symbol questions was relative to reranking off, while relative to pure BM25 it is a tie. Adding symbol questions and switching to a second corpus each corrected half of this. "Which is better" on a single corpus cannot be written down as a property of the tool.
5. **Chinese not working is not a model defect but a fact of the toolchain.** The tokenizer does not split Chinese, and this is written in five lines of `tokens.py`; reading that line first would have made guessing with 10 probes unnecessary. Written into the deployment practice as "use `rg` to search code in Chinese".
6. **The state "not measured" must either be measured away or state why it cannot be measured.** blink-code moved from "installed but not measured" to the measured table; potion stays unmeasured, with the reason written: changing the default means changing semble's configuration, and the current default ties BM25 on symbol queries, so it is not bad.

### Unproved

- Each corpus ran only once; the questions are taken from the first paragraph of doc comments, from the same source as the text searched, which may overstate semantic ability.
- teamai-cli's bank was cut by hash to 120 per type, not the full set; that repository may contain generated type files, which were not excluded.
- Only 10 Chinese probes, handwritten, and only in this repository; the second corpus has no Chinese probes. "Chinese does not work" has a certain cause in the tokenizer, but whether the ranking on the vector side is really random was not rechecked.
- In symbol questions, when a function of the same name (such as `main`) appears in several files, the target is the chunk holding that definition in the AST; questions where the chunk boundary and the definition line do not line up are skipped, and how many were skipped was not counted.
- potion-code-16M-v2 was not measured; the reason for not measuring it is configuration cost against gain, not a measurement showing it is worse.
- Only code corpora were measured; documentation and configuration corpora were not.

### Next steps

Nothing required.
