## Context

Ticket 34281 ran `local-models eval document-ocr glm --page
build/runtime/work/glmocr/book-p2.png` on 2027-01-02, admitted at 12:44:09 and released at
12:44:29 (UTC+8). The page is the one the pipeline read on 2026-12-23 (`book-p2.png`: two columns
above, four below). It has no truth file, so the reply is not scored: the page compares two
readings and states what neither proves.

## Goals / Non-Goals

**Goals:** put the run, its result file and the ticket in the record; state where the two
readings agree and differ.

**Non-Goals:** scoring either reading; reading more pages or prompts; changing any script.

## Decisions

- **The comparison states observations, not accuracy.** The reference page's Limits says
  whether the case was measured and what remains unproved, not which reading is correct.
- **The one word where the readings differ is checked against the page image.** On the image the
  legend reads 类别标记和名字, so the pipeline's 一类 is its misreading; the rest of the text
  common to both is taken as read.

## Risks / Trade-offs

One page answers for one page only, and the reply's completeness is judged from its text and
`finish_reason` `stop`.
