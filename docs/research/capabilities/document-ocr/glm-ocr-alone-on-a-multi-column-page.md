---
subject: local-models:research:document-ocr:glm-ocr-alone-on-a-multi-column-page
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/document-ocr.md
---

# GLM-OCR alone on a multi-column book page (2027-01-02)

The document-ocr reference page left multi-column pages untested with GLM-OCR alone. On 2027-01-02
GLM-OCR alone read, in one pass and host ticket 34281, the book page the pipeline had read on
2026-12-23. The page has no reference text, so nothing is scored; this page records what the two
readings returned and where they differ.

## The two readings

The page (`book-p2.png`, 3,334 x 1,875 pixels) has a title, a facts column, two diagrams of four
columns, four columns of text below, a page header and a page footer. GLM-OCR alone returned the
whole page as plain text in one reply of 17.3 s: 1,954 characters, 1,586 of them letters, digits
and CJK, ending with `finish_reason` `stop` under a cap of 2,048 tokens. The pipeline's output
of 2026-12-23 is Markdown from 28 regions: 21 text, 2 headings, 2 footnotes and 3 images, 1,713
characters.

|                              | GLM-OCR alone                       | Pipeline with layout (2026-12-23)                                    |
| ---------------------------- | ----------------------------------- | -------------------------------------------------------------------- |
| Time                         | 17.3 s                              | 26 s, server start included                                          |
| Output                       | plain text, one reply               | Markdown from 28 regions: 21 text, 2 headings, 2 footnotes, 3 images |
| Result                       | `build/evidence/ocr-glm-044411.out` | `build/evidence/glmocr-20261223/p2-reordered/book-p2.md`             |
| Page header, 编者 and footer | read                                | not in the output                                                    |
| Text inside the two diagrams | read                                | returned as images                                                   |
| Headings and arrows          | plain lines, `→`                    | `##`, LaTeX arrows                                                   |
| 类别标记和名字               | read as printed                     | read as 一类标记和名字                                               |

## Where the readings differ

- **Reading order below the two diagrams.** GLM-OCR alone takes the two captions (图版… and
  正文页…) one after the other, then the paragraphs row by row, so 部件的另外两种样子 comes
  before 未作答. The pipeline reads the left column first (未作答, 作品未作答), then the right
  (正文页, 部件的另外两种样子). Both run from the title to the 下一步 column; only GLM-OCR alone reads the footer.
- **The diagrams.** GLM-OCR alone transcribes the labels inside them: the three node names with
  their counts (智能体入口, 任务地图, 章程) and the legend. The pipeline returns the diagram
  areas as three images and keeps only the text around them. The four column names, printed in
  each of the two diagrams, appear once as diagram labels in the reply.
- **The margins.** GLM-OCR alone reads the page header and the footer. The pipeline's run did
  not pass the config that keeps headers and footers.
- **One word.** On the image the legend reads 类别标记和名字; GLM-OCR alone reads it so, the
  pipeline reads 一类标记和名字.

## How it was run

- `local-models eval document-ocr glm --page build/runtime/work/glmocr/book-p2.png` in host
  ticket 34281: queued 12:44:09, admitted 12:44:09, released 12:44:29 (UTC+8), exit 0.
- Prompt `"Text Recognition:"`, temperature 0.0, `max_tokens` 2,048 (the nine-variant run uses
  900); model `zai-org/GLM-OCR` at the revision the catalog pins, `2e85a628`, on mlx-vlm 0.8.6.
- The pipeline reading is the reordered output of the 2026-12-23 run: layout threshold 0.25, one
  server sequence, four workers.

## Evidence

- `build/evidence/ocr-glm-044411.out` and `ocr-glm-044411.rows.jsonl`; the ticket log is
  `build/evidence/ocr-glm/page-20270102.ticket.log` and
  `page-20270102.ticket.log.out`.
- `build/evidence/glmocr-20261223/p2-reordered/book-p2.md` and `book-p2.json`, the pipeline's
  reordered reading and its regions.
- The page image `build/runtime/work/glmocr/book-p2.png`.

## Unproved

- No reference text: other than 类别标记和名字, checked against the image, nothing shows which
  reading is right where the two differ in order or content.
- One page and one prompt: other layouts and prompts are untested.
- GLM-OCR alone gives no boxes or region classes, so its reading cannot be compared with the
  pipeline's layout region by region.
