---
subject: local-models:research:workstation:2026-12-24-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-24: local-models

This page covers the period since the [retrospective of 2026-12-23](2026-12-23-retrospective.md),
from about 17:00 on 12-23 to about 12:15 on 12-24. Times are local (UTC+8). Paths under `build/` are
on this host and not in Git.

## Goal and result

The owner's theme, set on 2026-12-16, is local-model best practice for two targets: this Mac, whose
128 GiB is shared with other work, and a single card with 96 GB of video memory. On 12-23 the
catalog was corrected to the runtimes this host actually runs, and the numbers published for those
capabilities were still measured on older releases. On 12-24 at 09:57 the owner said
「除了 nemotron，先做所有其他能做的」 ("do every other thing that can be done, except nemotron").

Nine Changes landed on `dev` in the period. One corrected the catalog to the host, one recorded the
12-23 page, one retired the judge sidecar that nothing runs, and six repeated measurements on the
upgraded runtimes: reranking; speech recognition, synthesis and alignment; GLM-OCR and the English
audio tasks; recognition under noise; the Chinese sound questions; and four runs on emotion, music
transcription and video listening. Every declared speech and audio evaluation that loads a model has
now been measured on mlx-audio 0.6.13. Two checks of 2026-12-09 that are not declared evaluations,
automatic language detection and five synthesized sentences under white noise, and the model-free
`onsets` keep figures from 0.6.12 or earlier. **One comparison did not hold: the Chinese sound
questions named 6 of 72 backgrounds behind speech on 0.6.13 against 10 on 0.6.12, and the speech
was made anew, so the cause is unknown.** Nemotron was not attempted; it waits for the owner's
decision on the CI guests.

## Facts and evidence

- **Nine Changes landed on `dev`.** Their archive commits run from `cd1e9e4` to `83f72ba`;
  `cd1e9e4` was committed at 16:43 on 12-23, before this page's period starts, and reached `dev`
  at 18:15 when its second proof passed (reflog). The times are the `QUEUED`, `ADMITTED` and
  `RELEASED` lines of `build/runtime/work/proof-2026122*-*.log`.

  | Change                     | Proof queued | Admitted | Released | What it did                                                               |
  | -------------------------- | ------------ | -------- | -------- | ------------------------------------------------------------------------- |
  | `catalog-follows-host`     | 12-23 18:12  | 18:13    | 18:15    | Catalog declares mlx-audio 0.6.13, mlx-vlm 0.8.6, hindsight-embed 1.4.0   |
  | `daily-retrospective-1223` | 18:18        | 18:19    | 18:21    | The 12-23 page and the `doctor` habit in `AGENTS.md`                      |
  | `remeasure-reranking`      | 18:30        | 18:30    | 18:32    | Both reranking sets measured again; the reference page corrected          |
  | `retire-judge`             | 19:12        | 19:19    | 19:20    | The judge sidecar and its eight evaluations removed                       |
  | `speech-remeasured`        | 19:40        | 19:51    | 19:53    | Recognition, synthesis and alignment on mlx-audio 0.6.13                  |
  | `ocr-audio-remeasured`     | 21:09        | 21:35    | 21:36    | GLM-OCR on mlx-vlm 0.8.6; the English audio tasks on 0.6.13               |
  | `noise-remeasured`         | 12-24 00:55  | 01:13    | 01:15    | Recognition under noise on 0.6.13                                         |
  | `chinese-sound-remeasured` | 02:34        | 03:14    | 03:16    | The Chinese sound questions on 0.6.13                                     |
  | `rest-remeasured`          | 12:00        | 12:01    | 12:02    | Emotion control and Chinese emotion, music transcription, video listening |

  The first proof of `catalog-follows-host`, queued at 16:44:07 on 12-23, is recorded as
  `ADMITTED` at 17:13:54 and has no release line
  (`proof-20261223-catalog-follows-host.log`); the second proof passed.

- **`local-models doctor` on 12-24** printed `host matches the catalog` at 12:27; the reading is
  from this session and is not saved in a file.
- **The measurements, each read by an independent reader before landing:**
  - **Reranking:** both sets gave the same scores as before, and the evidence was kept this time
    (`build/evidence/reranking/recall-hard-20261223-2.out`, `recall-clean-20261223.out`). On the
    202-passage set reranking moved six right answers to first place that the embedding had not,
    from 7 to 13 of 20, and lost none; the top five stayed at 19 of 20, because the 0.6B embedding
    alone already puts 95% there. The reference page had credited reranking with that 95%; it now
    says the gain is at the first place only. The reranker's licence is CC-BY-NC-4.0. The Change
    also declared hindsight-embed 1.4.1 and semble 0.9.2 in the catalog.
  - **Speech recognition, clean:** the text is the same for all 1,309 recordings on 0.6.13 as on
    0.6.12 (`build/evidence/speech-20261223/compare.out`). **Synthesis:** the round trip was run on
    new speech; five Chinese sentences came back at a 2.63% character error rate, the one
    difference a written form, the same as in the first run of 12-09
    (`build/evidence/tts/run-20261223-105731/`, `run-20261223-110852/`). **Alignment:** the start
    of all 100 sentences of the real recordings is the same as in the first run
    (`build/evidence/align/real/align_real-111413.out`); the 90th percentiles differ because the
    script changed in commit `06c8b69` on 12-18, not the aligner.
  - **GLM-OCR:** one page in nine versions gave the same text as on 12-17
    (`build/evidence/ocr-glm-113912.out`). The pipeline gave the same 28 regions, the raw output
    byte for byte, and the Markdown after `reorder` byte for byte
    (`build/evidence/glmocr-20261223/`). Its own output is not reordered, so seven regions stand
    in a different order until `reorder` is run. The English audio tasks gave the same answers on
    all 585 clips (`build/evidence/audio/audio_understanding-115021.out`).
  - **Recognition under noise:** the 1,700 files are the same byte for byte and the 17 cells of
    the table are equal (`build/evidence/speech-20261223/compare_noise.out`). In babble at 0 dB
    the models write parts of the noise down, their text is 1.67 times the reference, and the
    rate passes 100% (116.19% and 133.32%; `text_length.out` beside it). The generation times of
    that run are single observations and do not show the release is slower.
  - **Chinese sound questions:** all 320 recorded clips got the same answers, 51.9% right
    (`build/evidence/audio/audio_zh_sound-180731.out`). The 75 mixes were made anew from a newly
    sampled voice; the model named 6 of 72 backgrounds against 10 before, five mixes lost the
    right name and one gained it. The old mixes were overwritten by this run; only their hashes
    were kept (`build/evidence/audio/tickets-20261223/zh-mixes-before.sha256`).
  - **The four runs of 12-24:** emotion control, 48 clips in three ways, gave every answer as on
    12-17, and only 13 of 48 agree when the options are reversed; the Chinese emotion set, 48
    clips in five ways, gave every answer as on 12-10, and 41 of 48 agree with the order reversed
    (`build/evidence/audio/`). Music transcription gave the same 20 transcripts and rating as the
    12-17 re-scoring, median lyric error 6.1% in Chinese and 4.3% in English
    (`build/evidence/remeasure-20261223/music/`). Video listening heard "Good morning, everyone."
    word for word in both stored clips, with loudness 0.0734 and 0.1558
    (`build/evidence/remeasure-20261223/video/`).
- **`retire-judge`** removed the judge sidecar, its tests and the eight `instruction-extraction`
  evaluations, and removed the six `judge-sidecar` requirements. `catalog/capabilities.toml` keeps
  `instruction-extraction` with status `omitted`, because nothing runs it: symphron removed its
  judge on 12-19. With its last model the judge agreed with the labels on a message's level 96
  times in 186. The commit before the removal, `f2b046d`, still holds the code; the Change named
  `aacc972`.
- **`catalog-follows-host`** declares the runtimes found on 12-23 and no longer lists symphron as
  a consumer. The test it added for the sidecar's model and `keep_alive` was removed with the
  sidecar by `retire-judge`.
- **The queue set the pace.** Proofs waited 29 s to 40 min for admission: `retire-judge` 7 min,
  `speech-remeasured` 11 min, `ocr-audio-remeasured` 25.5 min, `noise-remeasured` 18 min,
  `chinese-sound-remeasured` 40 min. Measurement tickets of 12-24, from their logs under
  `build/evidence/audio/tickets-20261223/` (emotion-control, emotion-zh, sound-zh) and
  `build/evidence/remeasure-20261223/tickets/` (transcribe, listen, listen2): sound-zh queued
  01:48:56, admitted 02:04:31, released 02:07:31; emotion-control 09:58:04, 10:20:25, 10:21:26;
  emotion-zh 10:21:40, 10:26:00, 10:27:35; transcribe 10:28:17, 10:29:52, 10:31:23; listen
  10:32:16, 10:33:10, 10:33:13; listen2 queued and admitted 10:33:33, released 10:33:35. Between
  03:16 and 09:58 nothing was queued.
- **The `mise run check` tickets on 12-24** waited 19 to 26 minutes: noise queued 00:27:23,
  admitted 00:53:50, released 00:54:37; chinese-sound 02:13:54, 02:32:40, 02:33:47; rest 11:03:34,
  11:26:05, 11:26:52 (`build/runtime/work/check-ticket-20261224-*.log`). On 12-23 the same command
  measured 43 to 51 seconds real, 9 to 15 seconds of CPU and 0.20 to 0.29 cores in its 13 runs
  (`build/runtime/work/check-20261223-*.time`).
- **The first proof of `rest-remeasured` was withdrawn.** Queued at 11:27:48; at 11:30:13 the log
  reads `WITHDRAWN: this script was stopped and stopped its runner, exit 130`
  (`proof-20261224-rest.log`). The proof was queued again at 12:00:44 and admitted at 12:01:29.
- **Earlier pages' risks, read again on 12-24 at about 12:30:**
  - **Nemotron does not fit beside the CI guests (12-23 risk 1):** unchanged; not attempted in
    the period.
  - **Numbers for the upgraded runtimes from older releases (12-23 risk 2):** closed for all
    three runtimes the risk named. Speech and audio were measured on mlx-audio 0.6.13, with the
    two 12-09 checks and `onsets` named above still from 0.6.12 or earlier; GLM-OCR was measured
    on mlx-vlm 0.8.6; reranking on hindsight-embed 1.4.1, which the catalog now declares in place
    of 1.4.0. The Chinese sound figures were measured again, but their change cannot be put down
    to the release (risk 2 below).
  - **The sidecar has no consumer (12-23 risk 3):** closed by `retire-judge`.
  - **`/apply-template` is proved on a fake server only (12-20 risk 5):** still open; it needs the
    first Nemotron reasoning run.
  - **The owner's items listed on 12-17:** the four unchanged ones are unchanged.
  - **The evaluation environments under `build/evidence/` (12-17 risk 5):** still there; the
    directory is 17 GB (read at 12:20 on 12-24).
  - **The `keep_alive` conflict (12-17 risk 3):** closed on 12-20; `retire-judge` removes its
    reason further, because nothing runs the sidecar's judged proposals. Whether 15 minutes is
    still right is with the owner.

## Root causes and corrections

1. **Each page's first draft claimed more than its evidence showed, and the independent reader
   caught it every time.** Reranking was credited with a top-five figure the embedding alone had;
   the judge retirement note said 225 labelled messages where the record kept 186 of them (225 are
   distinct); the alignment page would have put a 90th-percentile change on the aligner where
   the script had changed; the OCR page had the pipeline's regions in an order its own output does
   not yet have; the runtime comment said every evaluation was measured again where two 12-09
   checks were not. This is the third day the reviews catch a claim, and the rule already asks for
   the review; what was missing was the second look before writing the claim. Correction: the
   answer commits corrected each claim before landing, and the runtime comment is corrected in
   this Change. No new rule.
2. **`mise run check` was given a host ticket although it is light.** The measured runs on 12-23
   were 43 to 51 seconds at 0.20 to 0.29 cores; on 12-24 three checks waited 19 to 26 minutes
   each for admission, behind measurement tickets. That is about an hour of the period spent
   waiting for a 48-second command. Correction: practice; run the check directly as on 12-23, and
   take a ticket only when a measured run shows it over two cores. The readings are in the `.time`
   files named above.
3. **The retrospective came at midday, not at the first safe boundary after midnight.** The day
   changed while the noise run was in progress; the archive commits are at 00:55 (`40d6b86`),
   02:33 (`869d3be`) and 11:27 (`83f72ba`), with their proofs released at 01:15, 03:16 and 12:02,
   and the rest runs were done in the morning. The page followed at about 12:15. Correction: none
   in a file; the day's measurements went first by the owner's word of 09:57.
4. **One Change per measurement group, so each group had its own review and proof.** The six
   measurements were landed as five Changes besides reranking's, each reviewed and proved on its
   own; the three Changes of 12-24 also had check tickets, while the checks of `speech-remeasured`
   and `ocr-audio-remeasured` ran directly (`check-20261223-speech.log`,
   `check-20261223-ocr-audio.log`). Each landed and was read on its own, at the cost of more queue
   entries. No correction: the grouping follows the pages, and a group's failure did not hold the
   others.

## What worked

- Every independent reading led to at least one correction of a research page's claim before
  landing. One correction came after landing: the runtime comment that the answer to the four-run
  record's reading wrote at 11:03, which `rest-remeasured` landed at 11:27 and which this Change
  corrects.
- Every proof passed at its archive head; the proof that did not finish its log was queued again
  and passed.
- The withdrawal of the stopped `rest-remeasured` proof was recorded by the helper itself, and the
  re-queued proof was admitted in 45 seconds.
- The catalog now matches the host, as `doctor` confirmed.

## Decisions taken under delegation

- `catalog-follows-host` declares the runtimes the host runs and drops symphron from the consumers;
  its proof landed at 18:15, following the decision recorded on 12-23. Revert the commit to undo.
- The measurements were grouped into `speech-remeasured`, `ocr-audio-remeasured`,
  `noise-remeasured`, `chinese-sound-remeasured` and `rest-remeasured`, one Change per group, under
  the owner's word of 09:57. Revert the commits to undo; the research pages stay as dated records.
- `retire-judge` followed the owner's word 「退役」 ("retire") on 12-23 and is breaking. The code is in
  commit `f2b046d`; restoring it is a new Change.
- The `mlx-audio` comment in `catalog/runtimes.toml` is corrected in this Change. Revert the commit
  to undo.

## Risks (by consequence)

1. **Nemotron very likely does not fit beside the CI guests (high for that measurement).**
   Unchanged from 12-23; no attempt in the period.
2. **The Chinese sound comparison cannot be put down to the release (medium for that figure).**
   The speech is made anew with no seed in each run, and the old mixes were overwritten. A
   comparison of the two releases needs one fixed set of mixes read by both.
3. **The automatic language check, the five synthesized sentences under white noise and `onsets`
   are not measured on 0.6.13 (low).** The first two are checks of 12-09, not declared
   evaluations; their published figures are from 0.6.12 or earlier, and `onsets` loads no model.
4. **Nothing has been measured for the 96 GB card (high for that target).** This host has none.
5. **The evaluation environments under `build/evidence/` are still 17 GB (low).** No consumer
   has released them.

## Waiting on the owner

- Whether the two CI guests may be stopped from the queueing of the Nemotron run to its end. Open
  since 12-19; not pressed.
- Whether 15 minutes is still the right `keep_alive` now that the sidecar that was its reason is
  retired.

## Unproved

- Whether the Chinese sound change comes from the release or from the new speech.
- Whether stopping the guests returns all of the memory that `footprint` counts for them.
- How much of the available memory a load wired by Metal can take, open since 12-20.
- Nothing has been measured for the 96 GB card, because this host has none.

## Next steps

1. Nemotron on the owner's word, with the guests stopped for the window; read the memory before
   queueing.
2. If a release comparison of the Chinese sound questions is wanted, read one fixed set of mixes
   with both releases.
