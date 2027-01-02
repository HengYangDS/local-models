---
subject: local-models:research:speech-alignment:filmkit-validation-on-the-collapsed-alignment
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-alignment.md
---

# filmkit's validation on the collapsed long-recording alignment (2027-01-02)

The [2026-12-09 research page](forced-alignment.md) said, from reading filmkit's code, that filmkit's validation would
pass a collapsed alignment: it checks that the aligned items cover the narration text and that
every thought ends on an item boundary (`item_joins` in `narration/spoken_units.py`), and it
judges each pause between adjacent words against its limit; no check tests that start times
increase. On 2027-01-02 that validation was run on the real-recording alignments saved on
2026-12-23 (`build/evidence/align/real/align_real2-112333.out`), which hold every aligned item of
the whole and chunked runs on the 346.1 s Chinese and 304.7 s English recordings. filmkit was at
commit `8fc274a8`.

## Results

The narration text has a sentence-end mark after each sentence (`。` in Chinese, `.` in
English), as filmkit's narration text does; a boundary that carries a pause mark is exempt from
the pause limit (`flow.limit`). The default `Flow` limits are 0.2 s where the script switches
and 0.4 s elsewhere.

| Recording and alignment | Items | Boundaries | Zero pause | Max pause | Refused | For listening | Repeated item starts | Repeated sentence starts |
| ----------------------- | ----- | ---------- | ---------- | --------- | ------- | ------------- | -------------------- | ------------------------ |
| Chinese, whole          | 865   | 864        | 732        | 0.79 s    | 0       | 4             | 174                  | 10                       |
| Chinese, chunked        | 865   | 864        | 709        | 0.86 s    | 0       | 0             | 0                    | 0                        |
| English, whole          | 678   | 677        | 382        | 1.60 s    | 33      | 46            | 200                  | 7                        |
| English, chunked        | 678   | 677        | 354        | 1.64 s    | 21      | 29            | 46                   | 0                        |

- **Chinese: the collapsed whole alignment is accepted.** On the whole alignment 10 of the 60
  sentence starts repeat the start before, from sentence 51 on (row 50, onset 284.62 s, pinned
  at 277.44 s; 174 items repeat the start of the item before). The validation refused no pause:
  0 refused, 4 unmarked pauses of 0.15 to 0.4 s listed for listening. The chunked alignment,
  which has no repeated start, is accepted too.
- **English: refusals are pauses, not a collapse check.** Both alignments are refused at
  unmarked pauses: 33 times whole and 21 times chunked; 7 boundaries are refused in both, 26
  only in the whole and 14 only in the chunked. The first refusal of each is `real-en.3`
  between HE and TELLS, 1.22 s whole and 1.16 s chunked. The whole alignment has 7 repeated
  sentence starts from sentence 31 on (row 30, onset 244.83 s, pinned first at 240.88 s) and
  200 repeated item starts, and the validation has no check that names them; the chunked
  alignment has no repeated sentence start and 21 refusals of its own.
- **Control: the same text without the sentence-end marks.** The raw corpus text has no mark
  between sentences, so the 0.6 s gap between clips exceeds the pause limit: 46 refused in the
  Chinese whole alignment and 59 chunked, 47 and 53 in English. In Chinese these refusals sit at
  the joins between sentences and disappear once the marks are there (46 and 59 to 0); in
  English 33 and 21 remain. The refusals read the pause at every unmarked boundary and nothing
  else.

## How it was run

- `~/projects/filmkit/.venv/bin/python -I filmkit-check-20270102.py` from
  `build/evidence/align/`, with `FILMKIT_ROOT` at filmkit's `examples/sample-film`.
- Items are the `aligned_items` saved by `local-models eval speech-alignment real-positional` on
  2026-12-23; the recordings are `build/evidence/align/real/real-zh.wav` and `real-en.wav`, read
  with filmkit's `Recording.read`. The sentences are the corpora's own: 60 from AISHELL-1 speaker
  S0002 and 40 from the LibriSpeech dummy set, joined as the alignment run joined them.
- The validation is `filmkit.narration.flow.boundaries(narrated, code)` and `flow.judge(code,
found, Flow())`, with one thought per sentence.
- The control repeats the run with the raw joined text, no mark between sentences.

## Evidence

- `build/evidence/align/filmkit-check-20270102.py` and `filmkit-check-20270102.out`.
- `build/evidence/align/real/align_real2-112333.out`, `real-zh.wav`, `real-en.wav`, the
  transcripts `aishell_transcript_v0.8.txt` and `manifest.json`.

## Unproved

- filmkit's own narration path was not run: the items come from local-models' 2026-12-23 run and
  the check script added the sentence-end marks and the thought groups. A different punctuation
  or grouping in a film's text could put a boundary elsewhere.
- One filmkit commit (`8fc274a8`) was used; no other version was run.
- The English refusals were not traced to a cause; they appear in both alignments.
