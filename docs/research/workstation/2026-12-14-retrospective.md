---
subject: local-models:research:workstation:2026-12-14-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-14: local-models

This page is the daily retrospective of 2026-12-14, kept as a dated record. It is translated from the Chinese original, which is in git history at `docs/retro/2026-12-14.md`. File and page names are those of that day; where a page has since moved, its link points to the page that now holds its content, and moved scripts are named by their current path.

## Goal and result

The first thing today was to answer 「后续真正的全局规划是什么、是不是陷在局部」 ("what is the real overall plan from here, and are we stuck in a local part"). The answer: yes, we were stuck. All of yesterday, and yesterday's plan, concentrated on one component with no consumer: GLM-OCR and the layout pipeline. Accordingly the record was split in two: `OCR管线收尾计划-2026-12-13.md` (the OCR pipeline closeout plan, now [docs/plans/2026-12-13-ocr-pipeline-closeout.md](../../plans/2026-12-13-ocr-pipeline-closeout.md): renamed, sealed, no more features) and `本地模型全局规划-2026-12-14.md` (the local models overall plan, now [docs/plans/2026-12-14-local-models-roadmap.md](../../plans/2026-12-14-local-models-roadmap.md): project level, with the symphron judge layer as the main driver).

## Facts and evidence

- Four of the six items in 12-13's `本地模型下一步规划-2026-12-13.md` (local models next-step plan) were OCR closeout; it was renamed with `git mv` to `OCR管线收尾计划-2026-12-13.md`, and its title and the two references to it in the retrospective were updated to match.
- The new plan is ordered by real consumers: the symphron judge layer, archpub's author side, consolidating the retrieval layer, adding samples per project, OCR closeout, record hygiene.
- Basis: `纳管项目的模型能力-2026-12-10.md` (now [the consumers page](../../reference/consumers.md); the 2026-12-10 version is in Git history) itself judged that "the two to do first are worth the most": symphron and archpub; the coverage document has 14 categories measured, 4 groups installed but not measured and 9 categories with nothing; the consumer column for OCR and the layout pipeline says "nothing pinned, called on demand".

## Root causes and corrections

- **The plan was written around the component in front of me, not around what the repository is for.** Every step yesterday was asked for by someone; the problem was taking a component's closeout as the project plan, which let the record say on my behalf something that never happened. Correction: the plan is split in two, each marking its scope; from now on, a "plan" first answers whom it serves and what its acceptance is, and a component's to-do list is not called a project plan.

## Unproved

- symphron's real message shapes, sample sizes and interface boundaries.
- Whether the validation standard for archpub's author side can cover structural errors.

## Afternoon: the first step of the symphron judge layer

- Read symphron's repository (`/Users/yheng/projects/symphron`): it has no judging code; the judging is done by the agent following `docs/zh/guide.md`; the marker `[C-1 v2]`, the table of confirming answers and the 110-character limit on a reading are all in `conventions.toml`. The interface and sample requirements were written up as `symphron判断接口与样本需求-2026-12-14.md` (symphron judge interface and sample requirements; now [the judge sidecar](../instruction-extraction/2026-12-14-judge-sidecar.md) and [the proposal contract and replays](../instruction-extraction/2026-12-14-proposal-contract-and-replays.md)).
- Wrote two tools: `bench/symphron/symphron_samples.py` (now `src/local_models/capabilities/instruction_extraction/symphron_samples.py`; exports samples from the ledgers: after deduplication `ethos-product` 2645 and `supply-chain` 1363, with 24 and 188 control answers) and `bench/symphron/symphron_judge.py` (now `src/local_models/capabilities/instruction_extraction/judge.py`; the sidecar: confirmation matches whole entries against the answer table, the model judges only five categories and drafts a reading; validation rejects invented item numbers, corrections without a target, overlong readings and a confirm reported by the model itself).
- First live measurement (ticket queued `21:43:31Z`, admitted `21:46:27Z`, released `21:47:37Z`, 70 seconds, exit 0): 10 real messages, 8 got a category and 2 abstained; 1.8–16.5 seconds each, median about 7 seconds; the draft target of 2 seconds does not hold, changed to p50 ≤ 8 seconds.
- Found and corrected: relayed messages with `source=relayed` were read as new instructions; the sidecar now gates on `origin_class`, and `relayed` always abstains. Also noted: with an empty record, judging a correction is impossible, so an accuracy evaluation must carry the record state.
- 80 self-labelled items (ticket queued `22:10:58Z`, released `22:15:55Z`, 4 min 32 s): overall 75%, questions 11/11, new instructions 44/56, unrelated 3/11, abstention 22.5%, false confirmation 0; p50 3.0 seconds, p90 5.3 seconds. The disagreements cluster in short messages that cannot be judged without their context: the sidecar was right to abstain, and my labels assumed the conversation's context. The interface gained an optional `context`; the labelling rule became "cannot be judged without context = ambiguous", to be remeasured on new samples.
- Context-targeted remeasurement (ticket queued `22:25:27Z`, released `22:27:52Z`, 1 min 35 s): the 16 disagreements rejudged with "the latest question in the question log"; 0 turned right. Conclusion: the context source is wrong — the question log does not guarantee it is the question this message answered; `context` can only be the real previous turn, passed by the caller. Also: turn-level directions (「继续」 "continue", 「回 1」 "reply 1") are not the same kind as standing instructions; the labelling protocol writes this down explicitly from the next batch.
- Reread the 20 disagreements among the 80 one by one and split them into three kinds: 8 were my labelling errors (4 「继续」 ("continue") labelled as new instructions, 4 「回 1」 ("reply 1") and 「全部同意」 ("agree to all") labelled as unrelated), 3 were cases where the category itself is ambiguous, and 9 were real judge errors. So 75% is not the judge's accuracy; it measured a rule of mine that I had never written down. The rule is now an explicit table (the "recording rule" in `symphron判断接口与样本需求-2026-12-14.md`).
- Shape statistics over all 4008: 2023 relayed messages (50.5%, `origin_class=relayed`), 13 with a whole rendered answer receipt pasted back (32 answers in total), 55 `<!-- attach -->` receipts, 79 numbered answers, 568 messages of ≤6 characters. Only 1241 can be judged (after deduplication, removing relayed and removing attach).
- There is only one kind of harmful misrecord: recording as a standing instruction something that is not an instruction. Receipts are now parsed deterministically (`rendered_answers`: across the full set, 13 receipts parsed into 32 answers, zero misfires, no model call); numbered answers without context always abstain. The acceptance changed accordingly to "false confirmation 0, harmful misrecord 0, recall of self-contained instructions ≥90%", with the abstention rate only reported and not capped — the earlier "abstention rate ≤10%" was wrong.
- A pre-check stopped one run: `judge_batch.py` read `row["control"]`, a key the second batch's file does not have; the queue's default pre-check (running the command once with `--check` added) exited 3 on the spot, and nothing was queued. The script gained a `--check` that validates only the input; it was run locally until it passed, then queued.
- Second batch, sampled by shape (ticket queued `22:49:52Z`, admitted `22:50:47Z`, released `22:55:30Z`, 4 min 43 s, exit 0): of 85, 43 correct, 31 safe abstentions, 7 harmful misrecords, 4 wrong category; false confirmation 0, missed real instructions 0; p50 2.9 seconds. All 12 receipts right; the deterministic parsing holds. **The acceptance "harmful misrecord 0" was not met**: of the 7, 6 were my labelling errors (one-off tasks, and questions with a numbered prefix put in the wrong class by their literal form), and 5 were judge errors, 4 of which point to two shapes missing from the category table — authorisation (「可以读 #9597 的 CI」, "you may read the CI of #9597") and one-off tasks (「晨报发我看看」, "send me the morning report"), which the model could only force into `new_instruction`. The authorisation shape is 24/1310 (1.8%) of usable messages.
- Across two batches the bottleneck has always been the labelling, not the judge: the disagreements of this batch came out as "6 labelling errors + 5 judge errors", and the pattern of the two batches was almost the same. The next batch should not be labelled by me again — the body of symphron's records carries each entry's original words, an independent ground truth. But the body is not in `~/.config/symphron/records/<名字>/` (`<名字>` is the name) on this host (`declared.json` holds only the body's sha256 and adoption time), so first find where symphron reads the body from.
- Found the body: in the `body` field of `~/.config/symphron/config.toml`, two `owner-words.md` files with 255 and 294 items. Using symphron's own `parse_body` to take each item's quotation and matching it verbatim (whitespace removed) in the ledgers: 604 matched, 442 usable; 120 drawn as an independent label set.
- Remeasured twice on the independent labels (tickets `23:04:55Z` and `00:13:39Z`, 6–7 minutes each, exit 0): the first recognised 84/120 (70.0%); the rule "continue → unrelated" turned out too broad, also classing "continue + content" as unrelated; after tightening, the same batch got 94/120 (78.3%), 11 turned right and 1 turned into an abstention. Still short of 90%: of the remaining 26, 11 need the previous agent message, 5 are numbered answers, 5 are short authorisations and 2 are fragments. **Conclusion: without context, this path tops out around 80%**, regardless of model capability.
- With context (ticket queued `03:57:44Z`, admitted `04:00:40Z`, released `04:28:00Z`, 27 min 20 s, exit 0; I had estimated 12–18 minutes, too short): took from the session transcripts the last agent turn before each sample. Independent set 95→102/120 (85%). After relabelling the second batch against the record bodies, 17 of the 31 I had labelled "harmful" are real entries in the records (mostly D-level decisions), and my rule table contradicts the records in two rows, "numbered answer" and "confirmation". Relabelled against the records: of the 45 kept, recognised went 15→30; of the 40 not kept, judged as instructions went 9→19 — context doubled both recall and misrecords, and the misrecords were mostly one-off actions. Correction: the judge's categories align with the records' levels, with "decision" and "one-off action" separated; the rule table is rewritten from the records.
- Host: this round Ollama loaded with the default 262144 context, `qwen4:35b-a3b` peaked at 44.6 GiB, and a `qwen3.8:27b` that was not mine sat idle at 18.1 GiB; pressure reached 2 and blocked another session's release ticket. The keeper asked; after checking the blob, I unloaded the idle one, and the judge's requests changed to `num_ctx 8192`. **Root cause**: I looked only at the model file size (22 GB) and did not read the actual resident memory at run time; the correction landed in `NUM_CTX` of `bench/symphron/symphron_judge.py` (now `src/local_models/capabilities/instruction_extraction/judge.py`), and a rule was added to this repository's `AGENTS.md`.

## Next steps

- Labelling: pick at least 120 from the two sample sets (including control answers, mixed Chinese and English, and confirming words in mid-sentence), with categories and target items confirmed by the owner; hold out 50 unseen.
- Evaluation with record state: judging corrections needs an item to point to, so the evaluation set must restore the record state at the time.
- Measure, on the same samples, a baseline of the agent judging by itself, then compare with the sidecar.

## Evening: the judge settles on proposal use, and a full refactor of the repository

### Three rounds of changes to the judge, and the decision

- Projection of the whole record (205 rows): level agreement 0.561.
- Passing only the top 12 items from BM25 retrieval (205 rows): 0.561, the same as the whole record.
- Two hard rules written into the prompt (197 rows): 0.564; net paired +1, χ²=0.00, p=0.50; withdrawn under the condition written down before the run, "withdraw if under 5 points", and the prompt restored.
- The 205 rows hold only 186 distinct messages (19 duplicated rows); "164 kept" is 146 by message.
- Power: at d=0.14, gains of 3/5/7/10/15 points need 1221/440/225/110/49 items respectively for 80% (normal approximation, optimistic; the keeper recomputed and confirmed). The design of 205 items cannot discriminate anything below 5 points, so it is no surprise that three rounds stopped at the same level.
- Decision: the judge is a proposal sidecar — it does not write the ledger, it outputs proposals, and only a person's acceptance records them; by default no record is passed. The full proposal list has 172 cards (the version without the record has another 7 that cannot be judged and 7 not recorded). The judge's value no longer depends on its accuracy crossing a line.

### Full refactor of the repository (`b269f6e`, 78 files, pushed)

These items describe the layout of that day; the scripts have since moved under `src/local_models/capabilities/`.

- `bench/` was split into seven directories by capability; `paths.py`, `fixtures.py`, `smoke.py` and `peak_rss.py` stay at the root.
- One source for fixtures: eight constants (PASSAGES, QUERIES, DISTRACT, INTENT_ITEMS, INTENT_CRITERIA, URGENT_ITEMS, URGENT_CRITERIA, FILLER) extracted from four original files and compared item by item for equality with ast; seven places that read another script's source at run time changed to `from fixtures import …`.
- Merges and moves: `rerank_eval --hard` absorbs `retr_hard_rerank`; `score.py --by level|items` merges the two scoring rules; `judge_items`, `project_items` and `proposals` moved into `bench/symphron/`; `peak_rss.py` promoted to a general sampler.
- Retired: 16 superseded scripts (text 4, vision 2, audio 7, video 2, ocr 1) and `bench.py` at the root deleted (replaced by `smoke.py`); 14 nearly identical glmocr run scripts in `build/`, with their wrapper, collapsed into `bench/ocr/run_glm.sh` (since replaced by the module `document_ocr/pipeline.py`).
- Fixes: 8 audio scripts now go through `paths.tool_cache()`; 4 Ollama calls gained `num_ctx`; the import order of `ocr_glm` fixed.
- Documents: `coverage` is the only current-state page; `records`, `initiatives`, `planning` and `retro` each have their place; AGENTS keeps only rules, the OCR cases moved into the OCR document and the ticket commands into `running.md`; the root README points to `docs/README.md`.
- Verification: `score.py` reproduces 0.561 under both rules; the proposal list is byte-identical (172 cards, 7 that cannot be judged, 7 not recorded); `project_items --check` 205 rows; `judge_items --check` widest 1442 characters, budget 20480; ticket `58445` end to end `qwen4_urgent3` 29/30 (one error, 「尽快，明天之前也行」 ("as soon as possible, before tomorrow is fine too") → today or immediately), ticket `17206` end to end `rerank_eval` clean set 20/20 (p50 30 ms, p95 973 ms, load 0.6 s); compilation, the two self-checks and Prettier all passed.
- The end-to-end run of reranking took three tries to get right: the default `python3` has no `mlx`; mlx-vlm's Python has no `mlx_lm`; on this host only hindsight-embed's uv tool Python has both. The script header and `running.md` (now [Running on this host](../../guides/running-on-this-host.md)) say so.

### Root causes

- **Changes came first and the sample size was computed afterwards.** All three rounds tried effects below 5 points, while the 205-row design reaches a bare 80% power only around 5 points; the changes and the power were out of step.
- **The rule comes before the evaluation** (the morning's root cause) was confirmed: with the withdrawal condition written before the run, the hard-rule round was withdrawn cleanly, with no explaining after the fact.
- **Structural debt was not collapsed when the first copy appeared.** The run scripts should have been parameterised from the second copy on; the seven source reads were a convenient stopgap, and the right way was a fixture module.
- **Run-time dependencies were not written into the scripts.** Reranking needs `mlx` and `mlx_lm`; before, this existed only in working memory, and it took two failures in a row to bring it out.

### Process friction (handled)

- `git add -A` was refused by a hook; changed to adding files by name.
- `ethos` is not on the non-interactive PATH, so one ticket was refused; it succeeded with the full path in mise's install directory.
- One START was late (signed after the run had been released); it was recorded honestly as late, not passed off as the line of that moment.

### Risks (by consequence)

1. The judge keeps iterating on its prompt while it has no consumer (high, waste).
2. End-to-end coverage of the new tree is only urgency and reranking; the `judge_items` batch and `run_glm.sh` were not run end to end (medium).
3. The one-off scripts deleted from `build/` are not in git and cannot be recovered (medium; outputs, logs and evidence are all kept).
4. Fixture discipline when new evaluations are added (low: change only `fixtures.py`).

### Unproved

- The judge's ceiling with the real previous message (85% is a proxy measurement).
- Retrieval and hard rules may help particular samples (not disproved, just not significant).
- `run_glm.sh` and `judge_items.py` end to end in the new tree; `rerank_eval --hard` was not run (only the clean set).

## Next steps after the retrospective (replacing the earlier "Next steps" above)

1. **symphron (main driver)**: write the context contract into the interface document — the caller passes the real previous message; evaluation labels use the record bodies; the sample size for a 5-point effect is ≥225 items (normal approximation, better more than fewer), with the withdrawal condition written before the run. The acceptance stays "harmful misrecord 0, false confirmation 0, recall of self-contained instructions ≥90%", with intervals reported.
2. **End to end, complete the gaps**: reranking has run (20/20); the judging has run 225 items under the contract (level agreement 0.565, false confirmation 0, self-contained recall proxy 0.525, offline threshold not met); what remains is one page through `run_glm.sh`.
3. **archpub (second consumer)**: add structural validation to `model.json` generation, with a small-sample journey.
4. **Retrieval layer**: add a number from this host for Hindsight's e5-small, or record it clearly as unmeasured; record that semble uses `rg` for Chinese; a commercially usable replacement for rerank.
5. **Maintenance**: before committing, run `py_compile`, the two selftests and Prettier; no new CI or framework.
