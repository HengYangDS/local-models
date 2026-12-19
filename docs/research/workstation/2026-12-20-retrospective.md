---
subject: local-models:research:workstation:2026-12-20-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-20: local-models

This is the daily retrospective written on 2026-12-20. It covers the period since the
[retrospective of 2026-12-19](2026-12-19-retrospective.md), written in commits `f57a244` and
`37eb9ee` at 13:39 and 13:41 on 12-19, up to about 04:50 on 12-20. Times are local (UTC+8)
unless a quoted record says otherwise; commit times are author dates from `git log` on `dev`
except where a committer date is given. The commits `f57a244`, `37eb9ee`, `cd3545b` and
`594289d` were rebased onto the new `candidate/dev` at 16:53 on 12-19, so their committer dates
are 16:53 and their author dates are the ones shown.

## Goal and result

The owner's theme for this repository, set on 2026-12-16, is local-model best practice:
research, practice for each scenario, and implementation, for two deployment targets. The first
target is this Mac, whose 128 GiB of memory is shared with other work. The second is a single
card with 96 GB of video memory.

In this period the two Changes of 12-19, `nemotron-evaluations` and `daily-retrospectives`,
were checked, proved, landed and closed out on `dev`, which now stands at `594289d`, and their
lanes were retired. A lane and Change for the Nemotron record page,
`record-nemotron-measurements`, was opened at 18:05. The deeper measurement of the 64 to 96 GB
package (`nemotron-3.5-super-vl-120b-a12b-q4-0`) is still blocked: from 17:48 on 12-19 to 04:36
on 12-20 the available memory read between 30,665 and 51,583 MiB against the 78,607 MiB the
guard needs. Nothing has been measured for the 96 GB card, because this host has no such card.

## Facts and evidence

- **12-19 15:10 to 15:17, rule 9 and the queue helper.** At 15:10
  `queue-ticket.py --memory-check` exited 4 while `vm.swapusage` read total 0 and used 0 and
  `kern.memorystatus_vm_pressure_level` read 1. The helper took the rule-9 limit as the smaller
  of 32 GiB and 80 % of the swap total, which is 0 when the total is 0, so it refused every
  ticket. I reported it to the keeper, who owns the helper; commit `e97fd71` (15:17) in the
  notes repository, "rule 9: a swap total of zero passes the swap clause", changed
  `libexec/queue-ticket.py` and `libexec/test_queue_ticket.py`, `rules/AGENTS.md` (the swap
  clause now says a swap total of zero passes), and `hindsight-ext/hindsight-night.py` with its
  test. The same check exits 0 now (read at 04:36 on 12-20).
  The swap total of 0 followed a host boot: uptime read 3:02 at 18:01 on 12-19; I did not read
  what cleared the swap.
- **12-19 15:30 and 15:34, the two measured checks.** Host rule 3 asks for the first run of a
  suite to be measured and its reading sent to the keeper.
  - `mise run check` in the `nemotron-evaluations` lane (head `345fb47`) started at 15:30:23
    with the gate open (1-minute load 15.67, below the declared load limit of 18 less 2) and the
    memory check at exit 0: exit 0, 378 passed, 4 skipped in 47.65 s, coverage 95.52 %.
    `/usr/bin/time -l` read 51.45 s real, 8.77 s user and 2.95 s sys; over the wrapper's 55.5 s
    wall that is 11.72 s of CPU, 0.21 cores. The process tree's `ps` samples peaked at 142.7 %,
    with no two consecutive samples above 200 %.
  - `mise run check` in the `daily-retrospectives` lane started at 15:34:18 (load 15.52):
    exit 0; 42.27 s real over a 45.3 s wall, 0.24 cores; peak `ps` sample 95.9 %.
  - Logs: `build/runtime/work/light/check-nemotron.{log,time}` and
    `check-retro.{log,time}` hold the test results and the `/usr/bin/time -l` readings; the
    gate reading, wall time and `ps` samples are in `measure-light-check-nemotron.out` and
    `measure-light-check-retro.out` in the same directory, the output of
    `build/runtime/work/scripts/measure-light.py`.
- **12-19 15:38 to 17:43, proofs and landings.** Logs and results under
  `build/runtime/work/proof-20261219/`.
  - `nemotron-evaluations`: the first full proof ran at `3856cdf` (queued 15:38:51, admitted
    16:08:12, released 16:15:59, exit 0). The archive commit `92176e0` was made at 16:20 and
    the proof ran again at the archive head (queued 16:22:09, admitted 16:47:05, released
    16:51:08, exit 0). The landing into `candidate/dev` reported `candidate_validated` and the
    closeout into `dev` reported `accepted_validated` at `92176e0`.
  - `daily-retrospectives`: the proof at `5d58390` (queued 16:22:11, admitted 16:51:08,
    released 16:51:21) exited 1 with `candidate_base_stale`, because the landing above had
    moved `candidate/dev`. `ethos lane refresh-base --apply --authorize` rebased the lane onto
    it, the archive commit becoming `594289d` (16:21); the proof at the new head passed (queued
    16:54:27, admitted 17:42:39, released 17:43:58, exit 0), and the landing and closeout put
    `dev` at `594289d`.
- **12-19 17:57, the lanes retired.** The `retire landed` preview blocked with
  `retirement_content_review_required` for ignored residue; the residue (`.pytest_cache`,
  `.ruff_cache`, `.venv`, `build`, `__pycache__`) was moved to trash with `/usr/bin/trash`,
  the preview passed, and both lanes retired (`state retired`; `retire-20261219-*.json`).
  `git worktree list` then held main and candidate-dev, both at `594289d`.
- **12-19 18:05, the record Change opened.** On the owner's word 「做其他能做的啊，不是一定要等吧」
  ("do the other things that can be done; it need not be only waiting"), lane
  `work/20261219-nemotron-record` and Change `record-nemotron-measurements` were started; commit
  `95fcf7c` (18:05) holds `.openspec.yaml` (`skip_specs: true`), proposal, design and tasks
  1.1 to 2.2, unchecked. `openspec validate --strict` and Prettier passed.
- **12-19 17:48 to 12-20 04:36, waiting for headroom.** The guard in `llama_smoke.py` refuses
  a package whose files plus 8 GiB exceed the available memory (`vm_stat` free, file-backed and
  purgeable pages). For Nemotron that is 70,414.8 MiB of weights plus 8,192 MiB, 78,607 MiB.
  - Readings from 17:48 to 20:33 on 12-19 were taken by this session and are in its record,
    not in a saved file: 51,583 and 38,648 (17:48), 40,009 (17:50), 50,493 (18:04), 32,225
    (20:33). The later readings are in `build/runtime/work/headroom/`: 35,076 at the timeout
    of `waiter-2-timeout.out` (00:34:31), 30,665 at the timeout of `waiter-3-timeout.out`
    (04:35:52); 31,502 at 04:36 was read by this session.
  - The waiter is a loop of 480 iterations, each one available-memory reading and one
    `--memory-check`, then a 30 s sleep. The desktop app restarted at 19:14; the waiter was
    killed with no result (`waiter-1-killed.out` holds `[killed]`). I read its output file, the
    queue snapshot (three tickets, none of this session), the running processes (none of this
    session) and the `dev` and lane states, then started the waiter again at about 19:15; that
    start time is from this session's record, not from a file. It timed out at 00:34:31; the
    waiter started at 00:34 timed out at 04:35:52. The second waiter's span of about 4 h 2 min
    matches 480 iterations with their overhead; the first span, about 5 h 19 min, is longer
    than the loop alone, and I kept no record that accounts for the difference.
  - At 04:36, read by this session: swap total 1,024 MiB, used 0.25 MiB, pressure level 1,
    load average 13.33, AC power; `--memory-check` exit 0.

## The earlier pages' risks, read again

- 12-17 risk 3, the `keep_alive` conflict: still open. `local-models doctor` at about 04:45 on
  12-20 reports two differences: `runtimes.ollama: declared 0.40.22, found 0.40.24`, and the
  callers' `keep_alive` values `hindsight='15m'`, `'5m'` three times and `'60s'` against
  `symphron='30m'`. The Ollama version difference was not on the 12-19 page.
- 12-17 risk 4, `docs/reference/consumers.md` against the catalog: read again at about 05:36
  on 12-20; still open. The page says "Only four need a generative model at product run time":
  filmkit, architecture-publisher, symphron, and the writing group of rethinking-work and
  guidelines. `catalog/consumers.toml` declares six consumers: hindsight, symphron, opencode,
  filmkit, semble and rethinking-work. The catalog declares three (hindsight, opencode, semble)
  that the page does not name, and the page names one (architecture-publisher) that the catalog
  does not declare.
- 12-17 risk 5, the evaluation virtual environments under `build/evidence/`: still there,
  `mmembed`, `music/ACE-Step-1.5` and `video/ltx-2-mlx`; `build/evidence` is 17 GB (read about
  04:45 on 12-20).
- 12-19 risk 1, swap and rule 9: the swap clause no longer keeps a ticket out; the reading at
  04:36 is above.
- 12-19 risk 2, headroom: still blocks; the readings are above.
- 12-19 risk 3, `/apply-template` as the switch test: still proved on a fake server only; the
  first Nemotron reasoning run has not been made.

## Root causes and corrections

1. **A full proof run before the Change's archive commit.** `nemotron-evaluations` was proved
   at `3856cdf` (16:08 to 16:15) and landed before its archive commit `92176e0` (16:20) was
   made, so the proof ran again at 16:47 to 16:51. ETHOS's order is the archive commit first,
   then the proof at the archive head. Correction: practice; the Change lifecycle order is
   ETHOS product guidance and no tracked file of this repository owns it.
2. **A proof blocked by another lane's landing.** `daily-retrospectives` was proved while the
   `nemotron-evaluations` landing moved `candidate/dev`, and ETHOS refused it with
   `candidate_base_stale`. `refresh-base` and a second proof resolved it. This is the designed
   check; the practice it confirms is to refresh the base after another lane lands. No file
   changed.
3. **A waiter that did not outlive the desktop app.** The waiter was a background shell of
   this session; the restart at 19:14 killed it. The host rules let a command started as a
   launchd Interactive job outlive the app, but that rule is written for an `ethos host run`
   ticket; applying it to a memory waiter is my inference. None was started, because the owner
   has not asked for a persistent job. After a restart the check order is the output file, the
   queue snapshot, the processes and the repository state. No tracked file changed.
4. **`--memory-check` refused with a swap total of zero.** This is the helper defect of 12-19
   15:10, corrected by the keeper in `e97fd71` in the notes repository with its test. I
   reported it rather than working around rule 9, and rule 9's readings were not eased here.
   The 12-19 page recorded the swap reading but not this helper defect.

None of these four is recorded as a cause in the 12-17 or 12-19 pages; I searched both pages
for waiter, launchd, swap total, `candidate_base_stale`, archive commit and `memory-check`.

## What worked

- Both measured checks were accepted as light: 0.21 and 0.24 cores, peak `ps` samples under
  200 %, and the readings went to the keeper.
- The second `nemotron-evaluations` proof at the archive head, the `refresh-base` recovery and
  the second `daily-retrospectives` proof each passed on the first attempt, and both closeouts
  reported `accepted_validated`.
- The retire preview's refusal named the residue; moving it to trash and previewing again let
  both lanes retire at 17:57.
- Reporting the `--memory-check` defect to the keeper brought a fix in the notes repository
  seven minutes later (15:10 to 15:17).
- After the desktop restart the check order above avoided starting a duplicate waiter or a
  duplicate ticket.

## Decisions taken under delegation

- The two landed lanes were retired only after their ignored residue was moved to trash; the
  retire preview required it.
- The record Change `record-nemotron-measurements` was opened before its measurements exist.
  Its design records that the Nemotron scored answers are not a back-to-back comparison and
  that the Qwen4 figures are cited from the earlier batch.
- The 12-20 retrospective lane is named `work/20261219-retrospective-1220`: the name
  `retrospective` alone would have reused the retired branch `work/20261219-retrospective`,
  and ETHOS takes the lane prefix from the UTC date, which at 04:41 CST on 12-20 was still
  2026-12-19.
- The waiter was restarted after each stop with the same condition, 78,607 MiB available and
  `--memory-check` exit 0.

## Risks (by consequence)

1. **The headroom blocks the Nemotron measurement (high).** In about eleven hours of waiting
   the available memory stayed between 30,665 and 51,583 MiB, against 78,607 MiB. Unless other
   sessions release memory or the owner chooses a window, the three measurements wait.
2. **The waiter depends on the session staying alive (medium).** The loop is 480 iterations
   of two checks and a 30 s sleep and ends with a timeout message; the two timeouts above were
   00:34:31 and 04:35:52. A desktop restart kills it between its start and its timeout.
3. **The record Change waits in an open lane (medium).** `work/20261219-nemotron-record` is
   open with commit `95fcf7c`; it lands after the measurements. Its proposal and design said
   the three evaluations were run on 12-19; they were not, and the wording is corrected in
   that lane before it lands.
4. **`docs/reference/consumers.md` still disagrees with the catalog (low to medium).**
   Unchanged from 12-17; the disagreement is listed above.
5. **`/apply-template` as the switch test is proved on a fake server only (low).** Unchanged
   from 12-19.

## Waiting on the owner

- The `keep_alive` conflict, now reported together with the Ollama version difference.
- The window for the Nemotron measurement, if the headroom does not open by itself.
- The `dev` at `594289d` has not been published; the owner's last word on publishing was for
  `5970630` earlier on 12-19.

## Unproved

- Whether the Nemotron load at 12:20 on 12-19 caused all of the swap growth; as on 12-19, the
  swap files' times and the readings before and after point to it, and the kernel log neither
  confirms nor rules it out.
- How much of the available-memory figure a Metal-wired load can actually take; the guard's
  estimate has not been checked against a load.

## Next steps

1. When available memory reaches 78,607 MiB and `--memory-check` exits 0: queue `answer-score`
   on `llama:nemotron-3.5-super-vl-120b-a12b-q4-0` alone, then `llama-long-context`, then
   `llama-reasoning` with `--max-tokens 6144`, one ticket each, with START and DONE sent to the
   keeper.
2. Write the record page and the reference-page update in `record-nemotron-measurements`, have
   it read by an independent reader, run `mise run check`, archive, prove, land, close out and
   retire the lane.
3. Ask the owner on publishing `dev`.
4. Reconcile `docs/reference/consumers.md` with `catalog/consumers.toml` in a later Change.
