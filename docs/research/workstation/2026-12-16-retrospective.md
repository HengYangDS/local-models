---
subject: local-models:research:workstation:2026-12-16-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-16: local-models

This page is the daily retrospective of 2026-12-16, kept as a dated record. It is translated from the Chinese original, which is in git history at `docs/retro/2026-12-16.md`. File and page names are those of that day; where a page has since moved, its link points to the page that now holds its content, and moved scripts are named by their current path. "The judge layer record" below is the symphron judge initiative of that day, now [the judge sidecar](../instruction-extraction/2026-12-14-judge-sidecar.md) and [the proposal contract and replays](../instruction-extraction/2026-12-14-proposal-contract-and-replays.md).

It covers the period after the 12-15 retrospective (from 12-15 11:10 `e2bf951` to 12-16 15:20). The work of both days was on the symphron judge layer: on the afternoon of 12-15 the sidecar was wired into real use and its cold start solved; on 12-16, by the owner's choice, the sidecar's model was switched from qwen4 to qwen3.8, which Hindsight keeps resident, and replayed on samples the owner had reviewed.

## Goal and result

What the owner wants is for the judge layer to produce cards in real use, not only to score on offline samples. After the connection on 12-15, 25 real proposals produced only 2 cards and 23 abstentions, mainly because the sidecar gave way when another model was on the GPU. On 12-16 the owner chose 「换模型回放」 ("switch the model and replay"); all three gates (false confirmation 0, harmful misrecord 0, nine in ten within 8 seconds) passed on the 225 labelled samples, and the sidecar has been switched. Replaying the 100 real messages the owner had reviewed: of the 46 accepted cards, 45 came out, 40 at the same level, all within 8 seconds. The acceptance on the first 100 real proposals, beyond the offline threshold, has not started.

## Facts and evidence

- **12-15 cold start**: within its 8-second deadline the sidecar could not load qwen4 (cold load about 15.6 seconds), and `keep_alive 30m` alone does not help, because the keep time takes effect only after loading finishes. The owner chose 「闲时预热」 ("warm up when idle"): load in the background when no model is loaded and the readings of host rule 9 pass, and give way when another model is loaded. The host queue keeper ruled that day that the per-item judging and the warm-up take no ticket; the wording of rule 2 was put on the 12-19 agenda. Commits `5e74dd8` to `cceaf36`.
- **12-16 model switch**: two tickets replayed the 225. The second batch, aligned with Hindsight's options: level agreement 0.516 (qwen4: 0.565), false confirmation 0, harmful misrecord (split labels) 0, p50 2.94 seconds, p90 6.44 seconds, 99.6% within 8 seconds. The sidecar changed to `qwen3.8:27b-q4_K_M`, commit `5203a1e`.
- **Runner reloads**: Ollama reloads the whole runner when a request's options differ from those of the loaded runner. Two mismatches were found, one after the other: `draft_num_predict` (measured at 11:02: 25.87 seconds without it, 1.88 seconds with it) and the `num_batch 512` hard-coded in Hindsight's code (two `runner options changed` at 13:45 and 13:49). The sidecar keeps this set of options in one place, `RUNNER_OPTIONS`; four alternating calls caused zero reloads. Commits `383bc67`, `616f4fd`.
- **The nightly task unloads the model**: at the end of each piece of work (giving way included), Hindsight's nightly task ran `ollama stop` on its own model; today it unloaded qwen3.8 3 times, and the one at 13:48 made my replay ticket fail (17 seconds after admission, exit code 1, all three items abstained). At 14:17 the owner said 「交给它改」 ("let it [that session] make the change"), and the agentic-workstation-notes session landed `902a415`: it no longer unloads Hindsight's own resident model, except under memory pressure. The replay script now waits for the model before each item, commit `5c83cca`.
- **The 100-message replay**: the third ticket was admitted at 14:06:57 and released at 14:10:48, exit code 0; the wait for the model never triggered. The results are written into the judge layer record, commit `5d41dc0`.
- **A quotation taken as the person's own words**: a new decision card in the replay came from a "quoted reply"; qwen3.8 read the agent's plan inside the quotation as the owner's decision. The sidecar now splits quotations into the context and judges only the person's own words; the 225 evaluation prompts are byte-identical before and after the change. Commit `d80b9c9`.
- Host tickets: 5 today, with START/DONE all reported to the keeper; one DONE first gave the wrong cause of a failure (said it was the batch size) and was corrected after the keeper asked.
- **Real proposals by outcome (read at 17:15 from the two records' `proposals.jsonl`)**: after the model switch at 11:22 there were 16 real proposals in all — 8 judged (5 not recorded, 3 task cards), 3 hit the 8-second deadline, and 5 abstained because the model was not loaded, loading it in the background. Of all 42: 10 / 12 / 20. So today's main loss was the model not being there (its 30-minute keep expired, or the nightly task gave way), not queueing.
- **`at` is not the judging time**: `at` in `proposals.jsonl` is the `now` at which the Stop hook starts (`now = now or _now()` in `hook.py`, then passed to `propose`), so `at − time` is the time from the person speaking to the end of this turn. For a while I took it as the judging latency and computed "all 16 over 8 seconds", corrected only after reading the caller's source; whether judging succeeded can only be counted by `abstain_reason`.

## Root causes and corrections

- **Once a model is shared, other callers' lifecycles are mine**: the reason for switching to qwen3.8 was sharing residency with Hindsight, but I aligned only the request options and did not check who would unload it. The nightly task's unloading and Ollama's keep expiry both leave the sidecar unable to judge until the next warm-up finishes. Correction: the nightly task side was changed by `902a415`; in this repository the judge layer record states the lifecycles the sidecar depends on (Hindsight's `keep_alive`, the nightly task's unloading rule). From now on, before changing any shared resource, list all of its callers and unloaders first.
- **Read the other side's log before reporting a cause**: when the replay failed, the nearest evidence at hand was a reload in the Ollama log, and I reported that as the cause; the nightly task's own log made it clear at a glance. This came out only when the keeper asked. Correction: before writing a cause in a DONE, read every caller's log for that moment; with evidence from only one side, write "possibly".
- **The option alignment was found item by item**: `draft_num_predict` and `num_batch` were found on two separate occasions, and the second cost a wasted ticket. The root cause was that I compared against Hindsight's configuration, while Ollama compares the actual requests; `num_batch` is written in Hindsight's code, not its configuration. Correction: whether the options are aligned is judged by the llama-server start parameters in the Ollama log; the comment on `RUNNER_OPTIONS` records this.
- **The offline samples contain no quoted replies**: none of the 225 has a quotation, while about 3% of real messages do. The offline score says nothing about this kind. Correction: when the samples are next extended, stratify by message shape (quoted replies, button answers, short replies) and take some of each, rather than sampling only by record and set.
- **Inferring a field's meaning from results is guessing**: taking `at` in `proposals.jsonl` as the end of judging produced the alarming and wrong conclusion "all over 8 seconds"; one line of `hook.py` shows it is the start of the hook. This repository's conventions already say "for a conclusion about a third-party tool's behaviour, read its own source once before writing"; this time I did not follow it. From now on, any latency figure first states which moment minus which moment it is, and points to the code where the values are taken.

## Risks (by consequence)

1. The sidecar shares one runner with Hindsight; when a long Hindsight call (20–60 seconds) is ahead in line, a single judgement still goes over 8 seconds and abstains; in today's real use 3 timed out between 13:46 and 13:50 (medium).
2. The model switch lowered level agreement by 5 points (0.565→0.516); the owner set no gate on this dimension, but the work of changing levels when reviewing cards will grow accordingly (medium).
3. `902a415` took effect in a real giving-way at 15:37 (`unloaded none`, the model still loaded); at the same moment the sidecar still timed out behind a 52-second memory write by Hindsight, which falls under risk 1.

## Waiting on the owner

- Whether to accept the first 4 of the 5 new cards (「继续跑规划剩下的节点」 ("continue running the remaining nodes of the plan"), 「归档」 ("archive"), 「20:25 那张票出结果了吗」 ("has the 20:25 ticket produced a result"), 「你目前在干嘛？真正的全局规划是什么」 ("what are you doing right now? what is the real overall plan"), plus the quoted-reply card already judged a misjudgement).

## Unproved

- The card rate of real proposals after the model switch: from the switch (11:22) to 17:15, 16 in all — 3 task cards, 5 not recorded, 3 expired, 5 with the model not loaded; the sample is still small and mixes keep expiry with nightly giving-way, so no stable ratio can be computed.
- The card rate of quoted replies in the real hook: offline, the first pass of 28 got only 10 at the right level; in the real hook, messages with quotations have not yet accumulated to a countable number.
- The scores on the 225 after the prompt change: there are 0 quotation blocks in the 225, so the new rule cannot fire, but the prompt text changed, and whether behaviour drifted was not measured.

## Next steps

1. Acceptance on symphron's first 100 real proposals: wait until enough real proposals accumulate.
2. After the prompt change, remeasure the 225 to bring the baseline back in line with the prompt in use.
3. The share of queueing within the sidecar's 8 seconds cannot be separated: to separate it, the sidecar must record the duration of each of its own requests (the Ollama log has no request bodies, so its requests cannot be told apart).

## Deep retrospective: rereading by theme (written 21:2x–22:0x)

At 20:31 the owner asked for 「综合全上下文，做完整深度复盘」 ("taking the whole context together, do a complete deep retrospective"), and at 21:04 corrected the theme: 「本会话的主题是本地模型最佳实践，包括调研，各场景最佳实践和落地实现」 ("the theme of this session is local model best practice, including research, best practice for each scenario, and implementation"). The text above covers only the symphron work; this section rereads the work since 12-09 by the theme's three layers. The first half was written partway by the 「本地模型调研」 ("local model survey") session and, at 21:20, by the owner's word, handed to the 「本地模型」 ("local models") session to finish; the handoff note exists only in a temporary directory on this host, and only its conclusions are kept here.

### Where each of the three layers stands

| Layer                      | What was achieved                                                                                                                                                                                                                                                                                             | Gap                                                                                                                                                                                                                                                                   |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Research                   | From 12-09 to 12-12, seven categories surveyed: text, vision, audio, music, video, retrieval, OCR; `coverage.md` (now [the capability reference](../../reference/capabilities/README.md)) records 14 categories measured, 6 groups installed but not measured, 9 categories not installed, each with a reason | No new market survey since 12-12; local-ai-evals (frozen on 11-14) holds another set of conclusions on roles and candidates, which disagrees with this repository in several places (Nemotron ASR, Fara, GLM-OCR, Jina reranking, Qwen TTS) and has not been compared |
| Practice for each scenario | `coverage.md` (task → model → evidence), `running.md` (now [Running on this host](../../guides/running-on-this-host.md): starting, hard constraints, measurement methods, licences), `consumers.md` (now [the consumers reference](../../reference/consumers.md): what the 15 governed projects need)         | Hands-on practice for this host is half in this repository and half in the notes repository's `local-models.md` and `models.md`; the rules for sharing a resident model were written into `running.md` only today; this host's consumer register missed opencode      |
| Implementation             | filmkit pins ASR, alignment and TTS; symphron's judge sidecar went into production on 12-15 and switched to qwen3.8 on 12-16; rethinking-work uses image generation                                                                                                                                           | Stage two of the plan (archpub's author side) has not started; 12-15 and 12-16 went almost entirely to symphron, most of it on symphron's own repository Changes and lanes; dmgr and web-ingestion have no samples                                                    |

My judgement is that leaning towards the single symphron task was very likely the right trade-off (it is the plan's main driver, and the only judge layer wired into production); the cost is that the research and scenario-practice layers did not advance, which neither of the previous two retrospectives wrote down. This is an inference; the owner has made no such assessment.

### The states reported at the time, reread now (read 21:2x–21:5x)

- "Kept for 30 minutes, unloaded once idle past that" (the judge layer record, and the bullet "Real proposals by outcome" above, line 18 of the original): **wrong**. In Ollama 0.40.22 every request carrying `keep_alive` overwrites the keep time of the shared runner (`server/sched.go:551-552`); in the read-only records of 21:33–21:44, the runner's original 30 minutes (left by the sidecar's call at 21:04) was changed to 5 minutes by one Hindsight consolidation, and the model was unloaded 21 minutes early. Corrected in the judge layer record and in the sidecar's comment. "Its 30-minute keep expired" above should read "expired after another caller shortened it".
- "Quoted replies 10/28, 12/28": **does not represent production**. Both passes were fed 77–171 record entries, while production and the 225-item baseline both use an empty record. Rerun with an empty record (one ticket, 21:31–21:33): without the rule 14/28, with the rule 15/28, false confirmation and harmful misrecord both 0; the rule stays. Corrected.
- "This host's model consumers": **missed opencode**. Its configuration points to `qwen3.8:27b-mlx`; this variant has been loaded 8 times since 12-14, very likely all triggered by it. Added to `coverage.md`.
- "`queue-ticket.py` accepts an `ethos` on PATH": correct, but the agent's shell does not have it by default, and on 12-16 it was refused twice for this reason (the refusal on 12-13 had a different cause: at that time it also required the repository to pin ETHOS with mise). `running.md` now says how to add it.
- "START/DONE go to the host admission keeper": after the owner chose 「全接，三家停手」 ("take it all over; the three others stop") on 12-15, they should go to the agentic-workstation-notes session; during the day on 12-16 they still went to the old entry point, and no record was lost. `running.md` now says so.
- Remote and working tree: `main` at `72af5f2`, the same as the remote (read 21:09); the changes after that are committed together with this section.

### Root causes, compared with earlier retrospectives

1. **Looking at results first, reading the caller's source afterwards.** 12-12's "headers and footers dropped", and 12-16's "`at` is the end of judging" and "kept for 30 minutes": all three inferred the mechanism from the symptom and were corrected only after reading the other side's source or configuration. `AGENTS.md` already says "for a conclusion about a third-party tool's behaviour, read its own source or configuration once before writing"; this time it was not followed, rather than a rule being missing. The correction is in practice: whenever I write "because some component does X", the same paragraph gives the line numbers in its source or configuration; without line numbers, write "my judgement is that … possibly". No new rule.
2. **For a shared resource, only my own side was checked.** When switching to qwen3.8 I aligned only the request options without listing all callers and unloaders; as a result the options took two attempts to align, and the nightly unloading and the keep-time overwrite were both found after the fact. The correction is the new item 4 in section two of `running.md`, "sharing a resident model": keep time, runner options and parallel slots are considered across all callers together, and callers and unloaders are listed before any change.
3. **The evaluation input did not match the production input, and they were not compared before the run.** The quoted-reply batch was fed the record while production is not; the sixth batch of 12-14 had the same kind of problem (it was also fed extra record entries). Correction: before a run, compare the evaluation input with the input the production caller builds, field by field, and write the differences at the head of the record; this goes into the "sample requirements" section of the judge layer record, not into a separate rule.
4. **This repository's boundary was not set.** The conclusions and hands-on practice for local models were split across three repositories (this one, two documents in the notes repository, and the frozen local-ai-evals); the consumer register missed opencode, and the verification lists are in two places. The owner has decided (12-16): at 21:35, 「本地模型相关主题，我希望吸纳入一个仓库内，即本仓库」 ("I want the local-model topics absorbed into one repository, namely this one"); at 21:42, local-ai-evals is absorbed and then deleted, and this repository must also support hands-on practice on this host; at 21:48, this repository is first governed by ETHOS, and the absorption is the first Change after that; at 21:5x, he asked for an expert committee to produce a terminal-state proposal.

### Risks (by consequence)

1. The sidecar's keep time is overwritten by Hindsight's 5 minutes and 60 seconds, and among real proposals "model not loaded" is still the largest loss (6 of 24 after the model switch). Fixing it means changing Hindsight's configuration or the way the sidecar is connected, which the owner must decide (high).
2. Absorbing and deleting local-ai-evals touches three repositories, and the deletion cannot be undone without loss (medium; the committee's proposal gives a way to preserve it).
3. The research has not been refreshed since 12-12, and new models may already have changed some choices (low to medium; once the terminal structure is set, resurvey category by category by capability).

### Waiting on the owner

- How to resolve the keep-time conflict: it means changing Hindsight's configuration or the way the sidecar is connected; the options will come to the owner together with the committee's proposal.
- The terminal-state proposal: the four-seat committee started at 21:5x; its result will go to the owner to decide.

### Unproved

- What share of "model not loaded" the shortened keep time causes: tonight only one complete occurrence was captured, with no count over occurrences.
- Which side is right on the several conclusions where local-ai-evals and this repository disagree: not compared item by item.
