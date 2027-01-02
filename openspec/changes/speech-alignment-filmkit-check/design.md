## Context

On 2026-12-23 `local-models eval speech-alignment real-positional` aligned the 346.1 s Chinese
and 304.7 s English joined recordings whole and in chunks of ten sentences and saved every
item (`build/evidence/align/real/align_real2-112333.out`). The whole Chinese alignment collapsed
from sentence 51 on (start pinned at 277.44 s). filmkit's narration flow judges the pause between
adjacent words against its limits and checks that the items cover the text; the question was
whether that validation accepts the collapsed output.

## Goals / Non-Goals

**Goals:** run filmkit's own code on the saved items and the real recordings; record what it
refused and what it did not.

**Non-Goals:** changing filmkit or the aligner; finding the cause of the English refusals.

## Decisions

- **Narration text carries a sentence-end mark after each sentence.** filmkit's narration text
  has its sentence punctuation and a boundary with a pause mark is exempt from the pause limit.
  The raw joined corpus text has no marks between sentences; it is run as a control.
- **The check script stays in local evidence.** It needs filmkit's venv and reads its source;
  `build/evidence/align/filmkit-check-20270102.py` and `.out` hold the script and its output.

## Risks / Trade-offs

The run used local-models' items and added the sentence-end marks itself, not filmkit's own
narration path; one filmkit commit was used.
