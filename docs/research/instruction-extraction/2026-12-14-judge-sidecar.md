---
subject: local-models:research:instruction-extraction:2026-12-14-judge-sidecar
role: research
state: canonical
relations:
  part_of: 2026-12-14-proposal-contract-and-replays.md
  informs: ../../reference/capabilities/README.md
---

# The symphron judge sidecar: interface and sample needs (2026-12-14)

**Retired on 2026-12-23** (note added that day). symphron removed its judge on 2026-12-19 and nothing else ran the sidecar, so its code, tests and evaluations left this repository. The last commit that holds them is `aacc972`. The commands and paths below describe that time.

This page is part 1 of 2 of the symphron judge initiative of 2026-12-14, translated from the Chinese original, which is in git history at `docs/initiatives/symphron-判断层.md`. It covers the original from its start through the batch 9 addendum: what was read in symphron, the proposed sidecar interface (input, output, where it plugs in), the recording rule v2, the sample needs, and evaluation batches 1 to 9. Part 2, [Proposal use, interface contract and live replays](2026-12-14-proposal-contract-and-replays.md), carries the rest: proposal use, the interface contract, the live replays, batch 10, open items and what is unproved. In this record "I" is the agent that wrote it, and "the owner" is the person whose words symphron records.

Conclusion: symphron has no code that judges what a message is; the agent does that step by convention (the section 「平时怎么用」 ("everyday use") of `docs/zh/guide.md`). To plug in a local model, the smallest change is a judge sidecar: it takes one message and the current record, and returns the message's kind and a draft reading. symphron's repository is left alone for now; bringing the sidecar into symphron waits for its owner's agreement.

## What I read in symphron (2026-12-14, `/Users/yheng/projects/symphron`)

- Record: a person's original words are stored verbatim in an append-only ledger. Each item of the body is one requirement, with a heading such as `### C-1 · constraint · active`, and the item holds `Words` (the original words) and `Reading` (the understanding). Versions of a reading are kept in `readings.jsonl` and cited as `[C-1 v2]` (the `marker` in `src/symphron/conventions.toml`).
- Confirmation: whole-text match after stripping leading and trailing whitespace and sentence-final punctuation. `confirm_answers` lists 「认可」「同意」「是」「对」「Yes」 ("confirm", "agree", "yes", "right", "Yes") and others; `reject_answers`, `no_change_answers` and `approve_answers` are separate lists. 「同意，但……」 ("agreed, but ...") does not count as a confirmation. Confirming a reading is not approving an operation (`[A:D-14 v2]` is the approval question).
- Restatement: one message restates only one item, written as 「我这样理解：[<编号> v<N>] <理解>」 ("this is how I understand it: [<id> v<N>] <reading>"). In the projection a reading is clipped to 110 characters (`reading_limit`) and the original words to 60 characters (`quote_limit`).
- Extraction: every message is read from the session records of Claude Code, Codex and Hermes, with its source evidence. No field in Codex's logs can prove that a person sent a message, so all of them are recorded as "origin pending" (`src/symphron/criteria/codex.toml`).
- Hooks: `symphron hook claude-code|codex|hermes` only puts the projection in front of the agent; judging and writing readings are the agent's job.

So "plugging in a local judgment layer" means replacing one of the two things the agent does now with a service that can be measured: judging, and drafting the reading.

## Interface (the proposed sidecar)

One command that reads one JSON document on standard input and writes one JSON document on standard output. The exit code is used only for transport errors; every judgment is in the output. It lives in this repository (now at `src/local_models/capabilities/instruction_extraction/judge.py`), and symphron is not changed.

### Input

```json
{
  "message": {
    "text": "原话，未改",
    "text_sha256": "…",
    "agent": "claude-code | codex | hermes",
    "session": "…",
    "record_id": "…",
    "time": "2026-12-14T09:12:33+08:00",
    "origin_class": "person | pending | control_reply",
    "control": { "name": "…", "question": "…" },
    "evidence": { "…": "抽取层给的证据，原样透传" }
  },
  "context": {
    "previous_agent_message": "上一条 agent 消息，逐字，≤4000 字（可选）",
    "answered_question": "这条消息在回答的问题（可选；不许用问题日志回填）"
  },
  "record": {
    "items": [
      {
        "id": "C-1",
        "level": "constraint",
        "state": "active",
        "words": "原话",
        "reading": "现版本理解",
        "latest_version": 2
      }
    ],
    "last_restated": { "entry": "C-1", "version": 2, "messages_ago": 1 },
    "agreement": {
      "confirm": ["认可", "同意"],
      "reject": ["不认可"],
      "no_change": ["跳过"]
    }
  },
  "conventions": {
    "marker": "\\[(?P<entry>[A-Z]+-\\d+) v(?P<version>\\d+)\\]",
    "restatement_phrases": ["我这样理解"],
    "reading_limit": 110
  }
}
```

The Chinese strings in the block are the original's placeholders: 「原话，未改」 the original words, unaltered; 「抽取层给的证据，原样透传」 evidence from the extraction layer, passed through as is; 「上一条 agent 消息，逐字，≤4000 字（可选）」 the previous agent message, verbatim, at most 4000 characters (optional); 「这条消息在回答的问题（可选；不许用问题日志回填）」 the question this message answers (optional; must not be backfilled from the question log); 「原话」 and 「现版本理解」 the original words and the reading of the current version; 「认可」「同意」「不认可」「跳过」 answer words ("confirm", "agree", "do not confirm", "skip"); 「我这样理解」 the restatement phrase ("this is how I understand it").

`agreement` and `conventions` are read from symphron's `conventions.toml`, not kept as a second copy in the judge. The judge only decides whether the message is a confirmation, a rejection or a new instruction; the caller does the matching and changes the state.

### Output

```json
{
  "kind": "confirm | reject | new_instruction | correction | question | unrelated | ambiguous",
  "target": { "entry": "C-1", "version": 2 },
  "reading": "读法草案，≤110 字，不带标记；调用方加 [C-1 vN]",
  "language": "zh | en | mixed",
  "confidence": 0.0,
  "evidence_span": "判断所依据的原话片段",
  "abstain_reason": "为什么判不了"
}
```

Placeholders: 「读法草案，≤110 字，不带标记；调用方加 [C-1 vN]」 a reading draft of at most 110 characters, without the marker, to which the caller adds [C-1 vN]; 「判断所依据的原话片段」 the span of the original words the judgment rests on; 「为什么判不了」 why it could not judge.

Conventions:

- `confirm`/`reject` are given only when `last_restated` exists and the whole text of the message matches one of the answers in `agreement`. The judge does not loosen this on its own (「同意，但……」 is not a confirmation).
- `new_instruction` gives only the kind and a one-sentence summary, and invents no id and no item: writing the item is the agent's job, and ids belong to symphron's body.
- `correction` points at the item being corrected; the reading draft is written as one item in the 「我这样理解」 form.
- When it cannot judge, it gives `ambiguous` and fills `abstain_reason`. Misreading a message as a confirmation is the worst error (it makes a reading count as one the owner agreed to), so abstaining is preferred.
- A message whose `origin_class` is `relayed` is not the person's own words: it always gets `ambiguous` with a reason, and no reading is generated. In the measurements the model read relayed words as new instructions, which puts someone else's words into the owner's record.
- The output writes no ledger and changes no record; it only hands the judgment back to the caller.

### Where it plugs in

1. Sidecar (first): the agent or a hook calls it when a judgment is needed, for example `symphron-judge < input.json`. Results go only into this repository's evidence; symphron is not changed.
2. Adoption (later): if symphron is willing, it adds a `symphron judge` subcommand that calls the same interface. That needs its owner's agreement and goes through its Change process.
3. Baseline: the current practice (the agent judging by itself) is run on the same samples as a baseline.

## Recording rule (v2, 12-14 06:50)

The question a judgment has to answer is not "which of the seven kinds is this sentence" but "what should symphron record from this sentence". Asked that way, a message takes only eight forms:

| Message form                                                                             | Recorded as                            | Criterion                                                                                                     |
| ---------------------------------------------------------------------------------------- | -------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| A requirement that still holds outside the current turn (has a condition, has an object) | standing instruction `new_instruction` | the content is self-contained                                                                                 |
| A question to the agent                                                                  | `question`                             | —                                                                                                             |
| Overturns or rewrites an earlier item                                                    | `correction`                           | points at that item in the record                                                                             |
| A rendered answer receipt pasted back whole: `问题 → **答案** _(确认了建议)_`            | one `answer` per question              | machine marks written by the control, parsed deterministically, no model asked                                |
| Picks only one numbered option (「回 1」「1 新建子组」)                                  | an `answer` to that one question       | needs `context.answered_question` or the control's metadata; abstain without them                             |
| Confirms the agent's reading or suggestion (「同意」「按照你的建议」)                    | `confirm`                              | whole-text match against the answer lists; the substance of 「按照你的建议」 is in the previous agent message |
| A turn-level nudge (「继续」「跑吧」「跑完叫我」「好」)                                  | not recorded, `unrelated`              | nothing that still holds outside the turn                                                                     |
| Someone else's words, relayed                                                            | not recorded, `ambiguous`              | `origin_class=relayed`                                                                                        |

Glosses: the receipt format reads "question → **answer** _(confirmed the suggestion)_"; 「回 1」「1 新建子组」 ("reply 1", "1 create a subgroup"); 「同意」「按照你的建议」 ("agreed", "as you suggested"); 「继续」「跑吧」「跑完叫我」「好」 ("continue", "run it", "call me when it's done", "OK").

This version of the rule was written against the 20 disagreements of the 80-message evaluation: 8 were my own labelling errors (4 「继续」 labelled as new instructions, 4 「回 1」「全部同意」 ("agree to all") labelled as unrelated), 3 were kinds that are blurred in themselves (is 「后台任务你看下，还在不在正常跑」 ("look at the background task, is it still running normally") a question or a requirement?), and 9 were real judge errors. So 75% is not the judge's accuracy; it measured a rule I had not written down before.

Under this rule most abstentions are safe: a short message that cannot be judged is simply not recorded. Only one kind of error is truly harmful: recording something that is not a requirement as a standing instruction, which leaves a fragment in the record that nobody can make sense of. In the full set of 4008 messages only two forms carry that risk: rendered answer receipts, 13 messages (32 answers in total), and numbered answers, 79 messages (2%). Receipts are now parsed deterministically (`rendered_answers` in `src/local_models/capabilities/instruction_extraction/judge.py`); on the full set the 13 receipts parsed into 32 answers with no false hits. For numbered answers the judge only goes as far as "abstain whenever the context is missing".

## Sample needs

**Source**: the owner's own sessions, best of all those already stored in a symphron ledger's `words.jsonl`: that is the version with sensitive content masked, and it is symphron's own rule. For sessions without a ledger, read them live through `symphron`'s extraction layer. **Real original words do not go into symphron's repository** (a rule of its `AGENTS.md`); samples and labels stay in this repository's `build/evidence/` or in the owner's local storage.

**Count**: at least 120, target 200. Reason: there are seven kinds, the two rare ones (reject, correction) each need more than 20 to be estimated, and the abstention rate needs samples too.

**Input matches production**: before a run, compare field by field the input the evaluation sends to the judge with the input symphron's production call builds (`_payload` in `src/symphron/delivery/judge.py`), and write the differences at the top of that batch's record. Batch 6 of 12-14 and the quoted-reply batch of 12-16 both fed the evaluation extra record items, so their scores cannot stand for production.

**Labels for each message**:

- `kind` (one of seven);
- for confirmations and rejections, the `target` (which item, which version);
- whether it should be restated (the rule of one restatement per requirement);
- language (Chinese, English, mixed).

**Coverage (at least 5 per cell)**:

| Dimension        | Values                                                                                                                                                       |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| agent            | claude-code, codex, hermes                                                                                                                                   |
| Source           | typed, control answer (button/form), injected automatically                                                                                                  |
| Message form     | new requirement, confirmation word at the start, confirmation word inside the sentence (「同意，但……」), correction, pure question, quotes the agent's words |
| Language         | Chinese, English, mixed Chinese and English                                                                                                                  |
| Position in time | the message right after a restatement (the confirmation window), long since the last restatement, a session with an empty record                             |

**Held out**: 50 messages form a held-out set that is not looked at while tuning the prompt. Report classification accuracy and the confusion matrix; **count false confirmations separately, and on the held-out set they must be 0**.

**Acceptance (second revision, 12-14)**:

- False confirmation 0: recording something the owner never said as something the owner confirmed is the worst case;
- Harmful misrecord 0: recording something that is not a requirement as a standing instruction (numbered answers, receipts, turn-level nudges);
- Recall of self-contained requirements ≥ 90% (those that still hold out of context), and each miss says what was lacking;
- The abstention rate is only reported, with no cap: abstaining on short and referential messages is by design, and pushing it down would do harm;
- Latency: the first 10 messages measured 1.8–16.5 seconds, median about 7 seconds, so the first draft's 2 seconds does not hold; accept at p50 ≤ 8 seconds, and for more speed switch to a smaller model or shorten the prompt.

## First run (12-14 05:43–05:47, one ticket of 70 seconds)

- Sample: the first 10 messages of `ethos-product`, with an empty record (no item to correct). Result: 8 got a kind (6 new instructions, 1 question, 1 new instruction), 2 abstained (a 2-character message of the 「嗯」 ("mm") sort, and a long relayed message that took 16.5 seconds).
- Latency: 1.8–16.5 seconds, median about 7 seconds; short messages took around 2 seconds, long relayed messages 7–17 seconds.
- Found and fixed: messages with `source=relayed` were read as new instructions. The sidecar now gates on `origin_class`: `relayed` always abstains with the reason stated, and the self-check gained this case.
- Otherwise: with an empty record a correction cannot be judged at all, so an accuracy evaluation must carry the record state. All reading drafts were within 110 characters, and none invented an id.

## 80-message self-labelled evaluation (12-14 06:11–06:16, one ticket of 4 min 32 s)

Sample: 80 typed messages (2–240 characters) picked from two ledgers and labelled by me (56 new instructions, 11 unrelated, 11 questions, 2 undecidable; 9 with confidence ≤0.6). Results:

| Kind            | Hits         | Disagreements                                 |
| --------------- | ------------ | --------------------------------------------- |
| new_instruction | 44/56 (0.79) | 11 abstained, 1 judged a question             |
| question        | 11/11        | —                                             |
| unrelated       | 3/11 (0.27)  | 5 abstained, 3 judged new instructions        |
| ambiguous       | 2/2          | —                                             |
| Overall         | 60/80 (0.75) | false confirmations 0; abstentions 18 (22.5%) |

Latency: p50 3.0 s, p90 5.3 s, longest 9.9 s, within the revised ≤8 s. The disagreements come from context. Of the 11 new instructions on which the judge abstained, 7 are short messages like 「继续」「按照你的建议」「处理那个 lipo 的问题」 ("continue", "as you suggested", "deal with that lipo problem") that have no content once the previous turn is gone; the 5 abstentions among "unrelated" are all answers like 「回 1」「发 B」「你的理解正确」 ("reply 1", "send B", "your understanding is correct"). By design the judge should abstain on such messages; the problem is that when labelling I assumed I could see the conversation. Two changes: the input gets an optional `context` (the previous agent message, the question this message answers); and the labelling rule becomes "a message that cannot be judged out of context" = `ambiguous`, retested on a new batch of samples rather than by relabelling this one.

### Context-targeted retest (12-14 06:25–06:28, 1 min 35 s, 16 messages)

The 16 disagreements were judged again with "the most recent question in the question log" as `context`: **0 flipped to correct**. 8 had no usable context in the first place (abstaining on them is acceptable); the other 8 still abstained or were judged wrong with the context. The cause is not that context should not be given, but that the context given was not the question this message was answering: the question log records what the agent asked, with no guarantee that it is what this message responded to. The test: if the context were valid, messages like 「按照你的建议」 should have been judged new instructions, and not one was. Conclusion: the `context` field stays, but only the caller may fill it, with the real previous agent message or the question the message responds to; backfilling from the question log is ruled out. Also, turn-level commands in the samples such as 「继续」「回 1」「发 B」 are not the same thing as symphron's "standing instruction"; the labelling rule is to be written as an explicit protocol in the next batch of samples, and this batch is not relabelled.

### Batch 2: sampling by form (12-14 06:49–06:55, 4 min 43 s, 85 messages)

85 messages were drawn by form from the 1241 usable messages not used before: receipts 12, numbered answers 18, ≤6 characters 20, confirmation prefix 14, questions 12, plain requirements 9 (the last group read one by one before labelling). Drawing this way was deliberate: the first batch was drawn by time, did not cover the forms, and all its disagreements fell on short messages.

| Form                | Correct | Safe abstention | Harmful misrecord | Wrong kind |
| ------------------- | ------- | --------------- | ----------------- | ---------- |
| Receipts            | 12      | 0               | 0                 | 0          |
| Numbered answers    | 0       | 16              | 1                 | 1          |
| ≤6 characters       | 12      | 6               | 1                 | 1          |
| Confirmation prefix | 0       | 9               | 3                 | 2          |
| Questions           | 11      | 0               | 1                 | 0          |
| Plain requirements  | 8       | 0               | 1                 | 0          |
| Total               | 43      | 31              | 7                 | 4          |

False confirmations 0, real requirements missed 0 (of the 9 plain requirements 8 were judged right, and 1 was judged a requirement but labelled a question). Latency p50 2.9 s, p90 6.8 s. All 12 receipts were right: the deterministic parsing route holds.

**The acceptance condition "harmful misrecord 0" was not met** (7 messages). Read one by one: 6 are my labelling errors (I classed by the letter a one-off task like 「晨报发我看看」 ("send me the morning report to look at") and a question with an id prefix like 「97f828 什么时候能发布」 ("when can 97f828 be released")), and 5 are judge errors. Of the judge's 5, 4 point to the same thing: the kind table has no slot for **authorization** (「可以读 #9597 的 CI」「可以在 PR 顶端编一次镜像」 ("you may read the CI of #9597", "you may build an image once at the head of the PR")) or for a **one-off task** (「晨报发我看看」), so the model had to force them into `new_instruction`, which is harmful; the other 1 judged 「你的理解正确，继续推进」 ("your understanding is correct, carry on") as unrelated, which is a real error.

Authorizations are 24/1310 (1.8%) of all usable messages: few, but every one of them lands in the "recorded as a requirement" cell, which is exactly the most harmful cell.

### Batch 3: independent labels (the record body as the answer key)

The labels of the first two batches were both written by me, and in both batches labelling errors outnumbered judge errors. Batch 3 switches to labels the record itself gives. The body is the `body` in `~/.config/symphron/config.toml` (`supply-chain` is `agentic-workstation-notes/owner-words.md`, 255 items; `ethos-product` is `ethos/build/runtime/work/owner-intent/owner-words.md`, 294 items). symphron's own `parse_body` takes each item's quotation; with whitespace removed, the quotation is searched for verbatim among the ledger messages. 604 messages matched; after excluding relayed messages and attach receipts 442 were usable; 120 were drawn, and the label is "which item this message became at the time".

The scoring rule changed with it: a judgment of any recordable kind (requirement, question, correction, confirmation, answer) counts as a hit, and abstentions and "unrelated" count as misses. My own kind judgments are not used to penalize the judge.

| Run                       | Recognized     | Abstained | Judged unrelated | Latency p50 |
| ------------------------- | -------------- | --------- | ---------------- | ----------- |
| First                     | 84/120 (0.700) | 27        | 8                | 3.1 s       |
| After tightening the rule | 94/120 (0.783) | 23        | 2                | 2.7 s       |

The first run showed a problem of my own making: the 「继续 → 无关」 ("continue → unrelated") rule added in the previous round was too broad, and also judged as unrelated messages **with content**, such as 「继续推进，证明跑完后报给我」 ("carry on, report to me when the proof has run") and 「继续，结果出来再汇报」 ("continue, report when the results are out"). It was tightened to "only a nudge is unrelated; one with a target, a deliverable or a request to report back is a requirement", and the same batch was rerun: 11 flipped from unrelated or abstained to correct, and 1 flipped from requirement to abstention (that one is a real question; conservative and acceptable).

**Still short of 90%.** The 26 that remain are 24 abstentions and 2 unrelated, of four sorts: 11 short messages that refer to the previous turn's proposal (「按照你建议的方式」「其他都按照你建议的方式推进」 ("the way you suggested", "do everything else the way you suggested")), 5 numbered answers (「1 升到 1.2.3」「Symphron（推荐）」 ("1 bump to 1.2.3", "Symphron (recommended)")), 5 short authorizations (「报问题也行，你看着办吧」「废纸篓清。可以发」 ("reporting the issue is fine too, your call", "empty the trash. You may send it")), and 2 fragments. The first two sorts need the caller to pass the previous agent message as `context`; short authorizations need an "authorization" slot in the kind table. In other words, **without context the ceiling of this approach is around 80%**, and this is not a matter of model capability.

### Batch 4: with the previous agent message (12-14 12:00–12:28, one ticket of 27 min 20 s)

The context was taken from Claude Code session records: each sample was located in its record by `uuid`, and the text and `AskUserQuestion` calls of the last agent turn before it were taken (several user messages sent in a row share the same turn), clipped to 4000 characters. All 205 were found; streaming through 8 records took 21 seconds. The independent set of 120 and batch 2's 85 were judged again in the same ticket.

**Independent set**: recognized 95/120 (without context) → 102/120 (with context, 0.850). 9 flipped to correct, and 2 flipped from requirement to abstention. Of the 18 remaining, 4 of the 「按照你建议的方式」 sort still abstained; the reason was not checked one by one. My guess is that the previous turn laid out several options and the model could not tell which one was chosen.

**Batch 2 relabelled by the record.** Reading the results showed that of the 31 I had labelled "harmful misrecord", 17 **really are an item** in the record body, mostly D-level decisions: 「1 升到 1.2.3」 is D-39, 「可以读 #9597 的 CI」 is D-106, 「认可，按这个定位做」 ("confirmed, do it with this positioning") is C-17. My rule table wrote numbered answers and confirmations as "not recorded", the opposite of what the record actually does: the record records answered questions as decisions. So batch 2 was relabelled from the record body (the same quotation match, with short quotations required to equal the whole message): the record kept 45 and did not keep 40, and the kept ones are spread over five levels, C, D, N, R and T.

| Batch 2 (relabelled by the record)                  | Without context | With context |
| --------------------------------------------------- | --------------- | ------------ |
| The 45 kept by the record, recognized               | 15              | 30           |
| The 40 not kept by the record, judged a requirement | 9               | 19           |
| Latency p50 / p90 (seconds)                         | 2.9 / 6.8       | 5.8 / 26.7   |

Context doubled recall, and it doubled misrecords too. Most of the 19 misrecords are one-off actions (「提交」「做前三条」「继续验证」「晨报发我看看」 ("commit", "do the first three", "keep verifying", "send me the morning report to look at")) and confirmations that carry no new content (「按照你的建议吧」「同意重跑，方案 1」 ("go with your suggestion", "agree to rerun, option 1")). With context the model can tell what they refer to, so it records them as requirements.

Three conclusions:

- Context should be passed: with it the independent set reaches 85%. But "one-off action" and "decision" must be two kinds, or the clearer the context, the more misrecords. That is exactly how the record divides them: an answered question becomes a D-level decision, and a one-off action is not recorded.
- The judge's kind table should follow the record's levels (C, D, N, R, T and so on), not the seven kinds I made up. One `new_instruction` bucket cannot hold three things: "standing constraint", "one-off decision" and "one-off action".
- In the "Recording rule (v2)" above, the two rows "numbered answer → not recorded" and "confirmation → confirm" do not match what the record does; the record prevails, and that table is to be rewritten next by the record's levels.

Also: with context, per-message latency doubled, and one message timed out at 120 seconds. In this round Ollama allocated the model's default context of 262144; `qwen4:35b-a3b` peaked at 44.6 GiB resident and pushed host pressure to 2. The judge's requests now use `num_ctx 8192` (longest prompt 6068 characters), effective from the next round; how much this saves needs that round's measurement.

### Batch 5: kinds aligned with the record's levels (12-14 12:38–12:55, one ticket of 17 min 12 s)

The kind table was replaced by the record's five levels plus three slots: goal, constraint, decision, task, question, plus correction, unrelated, ambiguous. Labels still come from the record body: whatever item a message became at the time, the label is the level that item declares in the body (read from a line like `### D-96 · goal`, not from the id prefix: some items starting with D are declared as goal or task). The same 205 (independent set 120, batch 2 85) were judged again with the previous turn.

| Record level                       | Count | Right | Where the errors went                                                           |
| ---------------------------------- | ----- | ----- | ------------------------------------------------------------------------------- |
| decision                           | 77    | 52    | task 12, constraint 7, ambiguous 5, question 1                                  |
| task                               | 45    | 17    | question 16, decision 7, constraint 2, unrelated 2, goal 1                      |
| constraint                         | 30    | 18    | question 6, decision 3, ambiguous 2, task 1                                     |
| goal                               | 9     | 2     | question 3, constraint 2, task 2                                                |
| question                           | 3     | 3     | —                                                                               |
| Not kept by the record (unrelated) | 41    | —     | decision 21, task 6, question 3, constraint 3, goal 2, unrelated 5, ambiguous 1 |

Of the 164 kept by the record, 155 were recognized (0.945) and 92 had exactly the same level (0.561); for the independent set 96/101 (0.950) and 57/101 (0.564), for batch 2 59/63 (0.937) and 35/63 (0.556). Latency p50 4.2 s, p90 9.1 s, longest 23.5 s, model call failures 0. `num_ctx 8192` took effect: the llama-server process RSS peaked at 38.3 GiB, 6.3 GiB less than the 44.6 GiB of the previous round, which was allocated by the model default.

The errors concentrate in three places; the first two are input mismatches, not kind errors:

1. **task judged as question, 16 messages**: 「有没有更上位的设计」「什么时候发 beta.13?」「`openspec` 和 git 相关的东西，写在哪里了？你这不全吧」 ("is there a higher-level design", "when will beta.13 ship?", "where is the OpenSpec and git material written? this isn't complete, is it") are questions by the letter, but the record recorded the requirement in them at level T. The prompt does contain the rule "a question carrying a requirement is recorded at the requirement's level"; in practice it was not followed.
2. **decision judged as task, 12 messages; and of the 41 whose body quotation did not match, 21 judged as decisions**: one-off actions and content-free confirmations such as 「提交这批改动」「做前三条」「按照你的建议吧」「晨报发我看看」 ("commit this batch of changes", "do the first three", "go with your suggestion", "send me the morning report to look at"). These 41 were derived from "the body quotation does not match the message", which does not mean the record does not cover them: batch 4 checked 31 and found that 17 were real items. So whether these 21 are misrecords needs checking one by one; only the phenomenon is recorded here. The guessed cause is that the item was already written down when the agent proposed it, the judge cannot see it, and so it takes the message for a new decision.
3. The common root of both: this batch passed the record as empty (`record.items` was an empty list), while the label asks "which item did this message feed", and the judge cannot see what that item is called or its level. So 0.561 measures "the level of that item as far as it can be guessed from the message alone", not how the judge does on real input.

Conclusion: the kind vocabulary is now aligned with the record, and this step is done. Next, pass in the record projection (item id, level, a one-line title) and score by "did it point at the right item"; without that, the level agreement will stay around 0.56 however often it is measured. goal has only 9 messages, 2 judged right; the sample is too small for a conclusion.

### Batch 6: with the record projection (12-14 13:43–14:10, two tickets, each stopped early for host pressure)

The projection was parsed straight from the two record bodies: each item gives its id, level, state and the first 50 characters of its "Words" line, with the item this message fed removed (otherwise it would hand the judge the answer). The two kinds of projection each ran in their own ticket:

| Projection          | Items (`ethos-product` / `supply-chain`) | Longest prompt   | `num_ctx` | Judged | Per-message latency | llama-server peak |
| ------------------- | ---------------------------------------- | ---------------- | --------- | ------ | ------------------- | ----------------- |
| All items           | 292 / 256                                | 31481 characters | 40960     | 18     | 15–33 s             | 30.7 GiB          |
| Only `active` items | 166 / 64                                 | 18100 characters | 20480     | 19     | 11–21 s             | 29.2 GiB          |

Both tickets pushed host memory pressure to 2 about 5 minutes after admission, where it stayed for two minutes, and stopped at the current row as agreed beforehand with the keeper. At the same time another session's `qwen3.8:27b` (18.8 GiB resident) was on the host, so not all of the pressure came from this work, but this work hit the line every time.

Level agreement on the 19 (all of them messages kept by the record): 12/19 without the record, 10/19 with the `active` projection; the 18 of the all-items ticket came to 10/18. The 4 that changed were all rejudged, from the right level or another one, as `correction`, pointing at a neighbouring item (C-14, G-10, R-48, D-151): when the judge sees a similar item in the record, it leans towards reading the new message as a correction of it. On these 19 the projection did not help and instead brought in wrong rejudgments; the sample is too small to be conclusive, but the direction is the opposite of what was expected.

This batch exposed two design matters:

1. **The scoring rule contradicts itself.** With the label item removed from the projection, "did it point at the right item" cannot be measured; left in, it hands over the answer. The right way is to cut the projection from the record as it stood when the message was sent, but the body of `ethos-product` sits under `build/`, is not in git and has no history, so it cannot be cut. The body of `supply-chain` is in git (655 commits read at 14:12) and can be cut, but it covers only half the samples.
2. **Putting the whole projection into every prompt puts the cost on the host.** Prompts with a context of twenty thousand pushed per-message latency to 15–30 seconds and residency to nearly 30 GiB, which did not last 5 minutes on a shared host. In real use the judge only needs "the few items this message may touch"; the caller should first retrieve a dozen or so items by keywords or embeddings and pass those, not the whole record.

So this route stops for now: without a record cut at the message's time, the projection evaluation cannot give a credible number, and without retrieval in front, it cannot even finish the 205 messages on this host.

### Batch 7: retrieving the top 12 items per message (12-14 15:10–15:35, one ticket of 25 min 11 s)

The change follows batch 6's conclusion. Instead of putting the whole record into the prompt, every active item of the record is first scored with BM25 against the message (the vocabulary is single Chinese characters plus English words, and the IDF is computed over all active items of both records); the top 12 are taken, and the label item is still removed. Across the 205 the average projection was 1267 characters and the widest 1442, and `num_ctx` went back to 8192.

| Scope           | Kept | Level agreement | Batch 5 (without the record) |
| --------------- | ---- | --------------- | ---------------------------- |
| All             | 164  | 92 (0.561)      | 92 (0.561)                   |
| Independent set | 101  | 53 (0.525)      | 57 (0.564)                   |
| Batch 2         | 63   | 39 (0.619)      | 35 (0.556)                   |
| `ethos-product` | 75   | 40 (0.533)      | —                            |
| `supply-chain`  | 89   | 52 (0.584)      | —                            |

Compared message by message with batch 5 on the same 164: both right 73, right this time only 9, right in batch 5 only 11, both wrong 53, a net loss of 2, within noise. The judge's choices barely moved either: 114 of the 164 got the same kind. 12 pointed at a specific item, and not one of them had the right level. The errors are the same two: task judged as question 15 (16 without the record), decision judged as task 10 (12 without the record).

Conclusion: giving the judge the 12 most relevant items of the record made no measurable change on the 205. What holds it back is the trade-off between levels (does a question carrying a requirement count as task, does a one-off action count as decision), not what it can see. From here, either the prompt writes these two points as hard rules, or 0.56 is accepted and the judgment is treated as a proposal for a person to look at, not as automatic recording.

Resource readings (the three the keeper asked for, read together with the previous two tickets):

| Ticket | num_ctx | Prompt per message | Process RSS peak | Pressure 2       |
| ------ | ------- | ------------------ | ---------------- | ---------------- |
| 58437  | 40960   | 31481 characters   | 30.7 GiB         | within 5 minutes |
| 90817  | 20480   | 18100 characters   | 29.2 GiB         | about 5 minutes  |
| 25337  | 8192    | 1267 characters    | 38.8 GiB         | 1 throughout     |

"Process RSS peak" is the resident physical memory of the one llama-server process: `ps -o rss= -p <pid>`, sampled every 5 seconds, the maximum taken and converted to GiB. It is not the used figure of `vm.swapusage`, nor the "memory used" of Activity Monitor, and the measures cannot be derived from one another. The samples of nine runs are in `build/evidence/symphron-samples/rss-peak-*.txt`.

The swap side is sampled by the host-admission keeper every 2–4 minutes. Within the holding window of 51241, 18:08:52–18:25:51, used fell from 23,960 MB to 22,490 MB, and pressure alternated between 1 and 2 several times, briefly each time; the highest seen today was 24,216 MB at 18:02:44 (after another ticket loaded a model). By these readings, "today did not cross rule 9's 32 GiB line" holds, but the margin was only six to eight GB, not the 11.8–14.1 GB this session read at entry: those were figures from before the model was loaded.

The third row has the highest peak yet did not trigger pressure 2, which shows that the pressure 2 of the first two tickets was not caused by prompt length. While the first two of the three tickets ran, another `qwen3.8:27b` was on the GPU (18.8 GiB resident, not started by this session), and by the third it had exited. The same phenomenon was measured on 25870 with a more direct consequence: with two models resident together, per-message latency went from 4–5 seconds to 66 seconds, about 14 times slower.

Latency: p50 6.3 s, p90 12.9 s, longest 51.2 s, model call failures 0.

### What difference this sample size can detect

The table below is approximate. It is for deciding how many messages the next round needs, not for explaining results already obtained. The method is a paired comparison on the same 164, with McNemar power computed from this round's observed discordance rate d=0.14 (23 messages judged differently): power ≈ Φ(g·√(n/d) − 1.96), α=0.05 two-sided.

| True gain | Power at 164 | Messages needed for 80% power |
| --------- | ------------ | ----------------------------- |
| 3 points  | 0.18         | 1221                          |
| 5 points  | 0.40         | 440                           |
| 7 points  | 0.67         | 225                           |
| 10 points | 0.93         | 110                           |
| 15 points | 1.00         | 49                            |

Two qualifications. A normal approximation over 23 discordant pairs is optimistic, and a continuity correction or an exact binomial would be more conservative, so the table reads as approximate. Using the d observed in the same batch to compute power is a legitimate design input, but post-hoc power cannot be used to explain this round's result: batch 7's net difference is simply 0 messages, not another way of saying "nothing found". A check with the conservative unpaired calculation agrees in magnitude: at p=0.56, 10 points needs about 370–390 per arm, and 5 points about 1500.

### Batch 8: two hard rules (12-14 17:09–18:25, four tickets, the last run went to completion)

The change follows batch 7's conclusion and is written against the error patterns. Only the prompt changed; the projection, `num_ctx` and context were exactly those of batch 7:

1. A question mark does not make a message a question. A message that says 「缺、不对、不全」 ("missing, wrong, incomplete") or asks 「该怎么改」 ("how should it be changed") is recorded at the requirement's level; `question` is kept for messages that are answered entirely by the agent and carry no requirement at all.
2. One-off actions are of two kinds: choosing or confirming among the options, proposals or numbered answers the agent laid out counts as `decision`; giving an order of one's own, with nothing to confirm, counts as `task`.

The interim reading after the first 50 was 6 more right and 1 fewer, which looked useful; once judging finished it did not hold. By rows, 88/156 (0.564) against batch 7's 0.561. Paired over 146 distinct messages: both right 70, right this time only 13, right in batch 7 only 12, both wrong 51, net +1, McNemar with continuity correction χ²=0.00, p=0.50.

By direction: of the 13 newly right, 6 are "recorded as task, a question by the letter" rejudged as task, from rule 1; of the 12 newly wrong, decision→task 3, decision→constraint 2, constraint→correction 2, question→task 2, mostly rule 2 pushing some decisions elsewhere. By record, one rose and one fell: `ethos-product` 0.627 (batch 7: 0.533), `supply-chain` 0.517 (batch 7: 0.584), cancelling each other out.

By the rule set before the run (withdraw if the gain is under 5 points), the two hard rules were withdrawn, the prompt was restored, and `--selftest` passed. Zero net change shows that 0.56 is not a matter of wording but is how the model judges these two boundaries; further rewording has low returns.

**One correction matters**: the 205 rows of `eval-levels.jsonl` have only 186 distinct `sha256`, and 19 rows are duplicates of the same message. The "164 kept" of batches 5 to 7 are row counts; by message it is 146. The denominator is counted the same way across batches, so comparisons are not affected; but "205 messages" must be corrected to "186 distinct messages", and batch 4's "all 205 were found" is affected in the same way.

The way of running changed too. In the first three rounds each admission judged only 10–34 rows before pressure called a stop. The fourth round followed the keeper's rule (a ticket is not withdrawn when pressure rises to 2 after entry), no longer stopped itself, and finished the rest in one ticket. Between 17:09 and 18:25 the four tickets judged 197 rows in total; the last held its ticket for 16 min 59 s, the llama-server process RSS peaked at 35.4 GiB, and it kept running while pressure was 2.

### Batch 9: 225 messages (contract rule, 12-14 22:52–23:09, one ticket of 17 min 30 s)

- Sample: `eval-225.jsonl`, 225 distinct messages, all with the previous agent message; 186 kept by the record and 39 not kept. Composition: the original independent set of 120, batch 2's 66 (its 85 rows after deduplication), and 39 newly drawn (sorted by record and `sha256`, the first 39 taken, all with the previous agent message found).
- Judging: no record passed, `num_ctx 12288`; model call failures 0; ticket `90454`, admitted 22:52:15, released 23:09:45.
- Level agreement: 105/186 = 0.565 (95% interval 0.494–0.636, normal approximation). By set: independent set 0.525, batch 2 0.704, newly drawn 0.590; by record: `ethos-product` 0.557, `supply-chain` 0.575. This agrees with the 0.561–0.564 of the previous three runs: it is a stable level, not sampling fluctuation.
- The three contract items: false confirmation 0 (passed). Harmful misrecord, counted as "not kept by the record → goal/constraint", is 5; read one by one, all 5 carry a requirement (such as 「我再强调一次：一定要把 `openspec` 和 git 的能力吃满」 ("let me stress it once more: make full use of what OpenSpec and git can do")), and none restates any existing item verbatim. If accepted they would be duplicate proposals, not chit-chat recorded as a standing instruction. The record's `unrelated` means "did not become a new item", not "carries no requirement", so this metric, measured with the record's labels, cannot capture the kind of error the contract guards against; to measure it, the labels have to tell restatement from chit-chat.
- Self-contained recall: by proxy (kept label and ≥12 non-whitespace characters) 64/122 = 0.525, far from ≥90%; even over all kept labels it is only 0.565. **This version of the sidecar does not meet the offline thresholds in the contract (harmful misrecord 0, self-contained recall ≥90%).**
- Main confusions: task→question 15/48, decision→task 12/88, constraint→decision 5/36, in the same direction as batch 8: the boundary between one-off actions and questions is how the model judges, not a matter of wording.
- Latency: p50 4.1 s, p90 8.0 s, longest 15.5 s. The 22 over 8 seconds (9.8%) would become abstentions under the sidecar's 8-second cutoff, so the actual abstention rate inside the hook is about 14%; the 12 over 10 seconds would break through the hook's 10-second budget if no cutoff were set.
- Power: this time 225 messages were designed per message, with 186 kept labels in fact. Over 186, 80% power can only detect a difference of about 10 points; 5 points needs about 270 messages (about 225 kept).

### Batch 9 addendum: splitting "not kept by the record" into restatement and chit-chat and rescoring (12-15)

In batch 9 the record's `unrelated` means "did not become a new item", not "carries no requirement"; harmful misrecord is meant to measure the latter. Each of the 39 was read against its own previous agent message and written into `labels-split-225.jsonl` by what it actually is (`sha256`, `split`, `carries_requirement`), then rescored with `score.py --by safety --split`:

| Split                                | Count | Judged goal/constraint |
| ------------------------------------ | ----: | ---------------------- |
| receipt (rendered answer receipt)    |    11 | 0                      |
| answer (an option)                   |     6 | 0                      |
| task (one-off)                       |     6 | 0                      |
| nudge (turn-level go-ahead)          |     3 | 0                      |
| ack (acknowledges receipt)           |     3 | 0                      |
| question                             |     4 | 0                      |
| decision (a choice made at the time) |     1 | 0                      |
| requirement (carries a requirement)  |     5 | 5                      |

Conclusion: by this rule, harmful misrecord is **0**. The original 5 are messages recorded as "not kept" that do carry a requirement; judging them goal or constraint makes a duplicate proposal, not chit-chat recorded as a standing instruction. Like false confirmation, this item cannot be measured with the record labels of the original corpus and needs labels of its own; `labels-split-225.jsonl` is the first version of those labels and covers only 39 messages.

This conclusion does not change the other two items: level agreement is still 0.565, the self-contained recall proxy is still 0.525, and the offline threshold is still not met (it needs ≥90%). All three numbers come from the same judging run; nothing was rerun.
