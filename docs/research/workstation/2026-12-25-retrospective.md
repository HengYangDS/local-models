---
subject: local-models:research:workstation:2026-12-25-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-25: local-models

This page covers the period since the [retrospective of 2026-12-24](2026-12-24-retrospective.md), from about 12:15 on 12-24 to the end of 12-25. Times are local (UTC+8). Paths under `build/` are on this host and not in Git.

## Goal and result

The owner's theme, set on 2026-12-16, is local-model best practice for two targets: this Mac, whose 128 GiB is shared with other work, and a single card with 96 GB of video memory. In the period the owner asked for a one-page HTML reference for the quant-finance department on one RTX 6000 Pro (96 GB): open-weight models only, three memory tiers, no Mac. The page went through several rewrites and its licences were read on 12-25. The owner also said 「继续等」 (19:15 on 12-25) and 「做现在能做的」 (20:38 on 12-25).

Two Changes landed on `dev` in the period: `daily-retrospective-1224` (13:23 on 12-24) and `record-nemotron-result`, the dated record of the 64 to 96 GB tier package's scored smoke answers of 12-24 and its three long-context attempts. A long-context attempt on 12-25 loaded and was stopped on memory pressure 3 s into the first prompt; a second waiting script with 12,000 MiB more headroom was put in place at 15:56. Dory 2.0-4B was tried and the installed llama-server does not know its architecture. No result for the 96 GB card exists on this host; the 96 GB figures of the HTML page are estimates.

## Facts and evidence

- **Two Changes landed on `dev` in the period.** `daily-retrospective-1224` reached `dev` at
  13:23 on 12-24 (commit `d86328b`). `record-nemotron-result`: commits `e9ac17e` (20:55, the
  research page), `065ee1d` (21:07) and `42d9300` (21:08, the ticked tasks), `5db8ceb` (21:08,
  the archive); the HEAD reflog of `/Users/yheng/projects/local-models` shows `5db8ceb` at 22:05
  and 22:08. The page is
  `docs/research/text-generation/2026-12-24-nemotron-scored-answers.md`, and it amends the
  text-generation reference page, both research indexes and the changelog.
- **The first proof of `record-nemotron-result` failed on the behavior gate, not on the change.**
  `build/runtime/work/proof-20261225-nemotron.log` reads: queued 21:09:11, admitted 21:37:32,
  released 21:42:35 exit 1. Its `.out` shows the gate `behavior` failed 2 of 384 tests, both
  `test_answer_score` tests (`test_answer_score_skips_the_vision_case_without_an_image`,
  `test_answer_score_starts_nothing_after_an_ollama_model_that_stays_resident`), with
  `ollama not reachable: <urlopen error [Errno 49] Can't assign requested address>`; 378 passed
  and 4 skipped in 59.41 s. The second ticket, `proof-20261225-nemotron-2.log`, queued 21:47:00,
  admitted 22:03:01 and released 22:04:25 exit 0, at the same head with no code change.
- **The 12-25 long-context attempt stopped on memory pressure.** The report
  `build/evidence/text-generation/llama-longctx-nemotron-3.5-super-vl-120b-a12b-q4-0-20261225-074706.json`
  (started 07:47:06 UTC, 15:47:06 local) records a 27.1 s load at a 131,072-token context, a
  163,840-token window, `kill_reason` `pressure`, a 19.2 MiB swap peak, and HTTP 503 for all six
  cases. The ticket log `tickets-20261224/nm-long-context-3.log` reads admitted 15:47:06,
  released 15:47:39 exit 1. This is the risk the 12-24 page carried: the package does not fit
  beside other work.
- **The waiting script's log** (`build/runtime/work/nemotron-wait/waiter.log`) begins on 12-24 at
  20:24:45 (available 59,085, queue 15, swap 1,870) and 21:08:30, then 12-25 at 14:00:13; at
  15:47:04 it took a window at 82,697 MiB available, queued `nm-long-context-3`, finished it at
  15:47:39 and resumed Hindsight; at 15:56:29 it was replaced by waiter v2, and at 19:14:21 v2
  started as a launchd one-shot. v2 (`run.sh`) needs 78,607 MiB for reasoning and 90,607 MiB
  (78,607 plus 12,000 MiB, about 11.7 GiB, for KV and prefill) for long context; when a window opens it unloads four
  Hindsight launchd services and restarts them afterwards.
- **Dory 2.0-4B did not load.** The ticket `tickets-20261224/dory-load.log` was queued 12-24
  15:22:00, admitted 15:46:16, released 15:46:36 exit 0; `dory-load.out` records
  `unknown model architecture: 'dory2'` for
  `build/runtime/models/text/dory2-4b-bf16/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16.gguf`.
- **The quant-finance HTML reference page** was written and rewritten on 12-24 and 12-25; the
  12-25 copy is `build/artifacts/quant-rtx-6000-pro_2026-12-25.html` (223.4 KiB). Its licence
  readings are `/tmp/hf-licenses.txt`; both are local files and neither is in Git.
- **The 12-24 retrospective landed after its own 12:15 page:** commits `a2dbe60` (12:27),
  `a2858c1` (13:14), `743e717` (13:15) and `d86328b` (13:18); the HEAD reflog shows 13:23 and 13:24.

## Root causes and corrections

1. **The 12-25 long-context window had no headroom for prefill.** The memory guard let the
   package load at 82,697 MiB available, 4,090 MiB above its 78,607 MiB threshold; the server
   loaded in 27.1 s and the watchdog stopped it 3 s into `edge-00`. Correction: waiter v2 at
   15:56 requires 90,607 MiB for a long-context window and unloads Hindsight's services when a
   candidate window opens; the log records the resume after each window. Applied in
   `build/runtime/work/nemotron-wait/run.sh` (not in Git).
2. **The first proof failed because the local machine could not assign a port.** Both failing
   tests open a local fake Ollama server, and both got `Errno 49`; the second proof passed at
   the same head. It was read at the time as ephemeral-port exhaustion from many TIME_WAIT
   sockets of a local sync service; no log records that cause. Correction: none in the repository; read the failure and requeue
   after the port condition clears — the requeue waited 16 minutes for admission and ran in
   1 minute 24 seconds.
3. **Dory 2.0-4B was tried without a runtime that supports it.** llama-server 1.2.0 (build 13368)
   reports `unknown model architecture: 'dory2'`; support is an upstream pull request and no
   build with it exists on the host. Correction: not attempted again; it needs a llama.cpp build
   that knows `dory2`.
4. **This retrospective was written on 12-26, not at the first boundary after midnight.** The
   waiting script ran through the night and the 12-26 window brought the reasoning and
   long-context results; the page follows them. Correction: this page; the 12-26 work gets its
   own page.

## What worked

- The independent reader of `record-nemotron-result` found six claims to correct before landing:
  the KV-cache figure for the 163,840-token window (1.0 GiB for 131,072 tokens, not 1.25), two
  places that wrote an inference as evidence, two Resident rows missing from the table, the
  reference page's `68.9 and 70.5` that is a range, the proposal's count of long-context
  attempts, and a Not-run line without a reading. All were answered on the page before archive.
- The requeued proof passed at the same head; the failing gate was a host condition, not the
  change.

## Decisions taken under delegation

- `record-nemotron-result` records the scored answers and the three attempts without a long-context
  result, and names the reasoning-level evaluation as not run. Revert the commits to undo.
- Waiter v2 (`build/runtime/work/nemotron-wait/run.sh`) unloads four Hindsight launchd services
  while a window is open and restarts them afterwards, with a 12-hour bound; it runs as a
  launchd one-shot so it outlives the app session. It lives under ignored `build/`; bootout ends
  it, and Hindsight restarts on its own.
- The quant-finance HTML page was rewritten to three memory tiers and separate model groups, and
  delivered to the owner. The 12-25 copy is `build/artifacts/quant-rtx-6000-pro_2026-12-25.html`;
  a later copy `quant-rtx-6000-pro.html` exists, and the sources are in `/tmp`.

## Risks (by consequence)

1. **The long-context result for Nemotron was unproven at the end of the period (high for that
   measurement).** The 12-25 attempt loaded and was stopped on pressure; whether 90,607 MiB was
   enough was not known then. On 12-26 a window at 93,152 MiB ran both evaluations; the result is
   in [the 12-26 record](../text-generation/2026-12-26-nemotron-reasoning-and-long-context.md).
2. **Dory 2.0-4B is untested until llama.cpp supports `dory2` (medium).** The file is on disk;
   nothing loads it.
3. **The HTML page's memory numbers are estimates (high for the 96 GB target).** No RTX 6000 Pro
   is on this host, and no figure was measured on one.
4. **Four model licences on the HTML page are undeclared** (finbert-tone, FinancialBERT,
   ESG-BERT, Decision Transformer; Decision Transformer is not in `/tmp/hf-licenses.txt`): the
   page says so; external use would need the authors' permission.
5. **The evaluation environments under `build/evidence/` are still large (low).** No consumer has
   released them.

## Waiting on the owner

- Whether the two CI guests may be stopped from the queueing of a Nemotron run to its end. Open
  since 12-19; not pressed in this period.
- Whether 15 minutes is still the right `keep_alive` after the judge sidecar was retired (carried
  from 12-24).
- Whether a llama.cpp build with Dory 2.0 support should be made for the 4B model.

## Unproved

- Whether 90,607 MiB available was enough at the end of the period; the 12-26 window took
  93,152 MiB and ran both evaluations.
- Whether Dory 2.0-4B runs on this host once llama.cpp knows `dory2`.
- Any figure for the RTX 6000 Pro from a measurement; all are estimates from parameter counts.
- Whether the quant-finance HTML page covers every model kind the department needs (found
  incomplete by the owner on 12-26).

## Next steps

1. On 12-26 the waiter opened a window at 03:39, ran `llama-reasoning` and `llama-long-context`
   on `nemotron-3.5-super-vl-120b-a12b-q4-0`, and recorded the results; that work is in the
   [12-26 record](../text-generation/2026-12-26-nemotron-reasoning-and-long-context.md).
2. On the owner's word, build a llama.cpp with Dory 2.0 support and try the 4B model.
3. The 12-26 work goes in its own retrospective.
