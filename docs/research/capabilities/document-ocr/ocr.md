---
subject: local-models:research:document-ocr:ocr
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/document-ocr.md
---

# Document parsing (OCR) with Qwen4, clean and degraded captures (2026-12-09)

This page holds the document-OCR measurements of the 2026-12-09 measurement record, with notes added on 12-13 and 12-17. It is translated from section 7 of that record, the document-parsing (OCR) subsection and its capture-degradation part. The Chinese original is in git history at docs/records/2026-12-09-测量记录.md.

## Document parsing (OCR)

One 1240×1600 page of a Chinese document (a title, three paragraphs of body text, a table of three rows and three columns, one formula) converted to Markdown.

| Metric                       | Result         |
| ---------------------------- | -------------- |
| Time                         | 7.3 s          |
| Input / output tokens        | 2,009 / 171    |
| Character-by-character match | 137/137 = 100% |

The reference counts only the letters and digits in the body text, table and formula, 137 in all; the title and figure caption are not in the reference, and Markdown markup is not counted. Title, paragraphs, table (a correct Markdown table) and formula were all correct, with no missing characters and nothing invented.

### Capture degradation

The resolution and sharpness of the page above are close to a scan. Documents photographed with a phone are not like that, so the same page, the same model and the same prompt (temperature 0, num_predict 900) were run once for each of nine capture conditions, changing only the image. Scoring is by coverage: extra characters the model writes are not counted; only characters of the reference that it misreads or misses cost points.

**Re-measured on 2026-12-17** (note added on 12-17): both models' degradation runs were repeated after the P0 script fixes, with the pinned mlx-vlm 0.8.5 (`build/evidence/ocr-degraded-182316.out` for Qwen4, `build/evidence/ocr-glm-191627.out` for GLM-OCR); the 2026-12-09 outputs stay in `build/evidence/ocr-degraded-044817.out` and `build/evidence/ocr-glm-044832.out` as history. `ocr_degraded.py` now writes the text it scores and builds the perspective image from the corrected corners; `ocr_glm.py` takes the same degradation images from it. The table gives the 2026-12-17 numbers; where a number differs from 2026-12-09, the older value is given in the notes.

| Condition                                        | Character match | Missing | Time  |
| ------------------------------------------------ | --------------- | ------- | ----- |
| Clean page (control)                             | 100%            | 0       | 8.4 s |
| Whole page rotated 3°                            | 99.3%           | 1       | 3.8 s |
| Whole page rotated 7°                            | 99.3%           | 1       | 3.7 s |
| Perspective (one side far, one corner pulled in) | 100%            | 0       | 3.6 s |
| Uneven lighting (top left darker)                | 100%            | 0       | 3.8 s |
| Gaussian blur σ=1.2                              | 100%            | 0       | 4.0 s |
| Gaussian blur σ=2.5                              | 98.5%           | 2       | 4.4 s |
| Shrunk to 700 pixels wide, then enlarged         | 100%            | 0       | 4.3 s |
| Blur + shadow + shrink + JPEG quality 60         | 99.3%           | 1       | 4.5 s |

GLM-OCR on the same nine images (`ocr-glm-191627.out`): 100% on the clean page and on seven of the eight degradations, and 97.1% with four characters missing at blur σ=2.5 (「锚」 read as 「铺」 twice, 「境」 as 「填」, 「排」 as 「核」); 1.1–1.3 s a page (1.2–1.4 s on 2026-12-09).

- **The only real misreading was at the strongest blur**: at σ=2.5 the model read 「版本锚定」 ("version anchoring") in the table as 「版本锁定」 ("version locking"), one character off. Under the other eight conditions the body text, the three-row table and the formula were correct character for character apart from the formula notation described next.
- **The other "missing characters" are not misreadings**: under rotation by 3° and 7°, blur σ=2.5 and the last condition the model wrote the multiplication sign of the formula as LaTeX `\times`, which reads literally as t-i-m-e-s, so it does not match the `x` in the reference; under the clean page, perspective, shadow, blur σ=1.2 and the shrink it wrote a literal `x` and lost nothing. The content is right; only the notation differs. Leaving this item out, only σ=2.5 lost a character among the nine conditions (136/137).
- **The perspective row uses the corrected transform** (note added on 12-13): the perspective images in the first two runs on 12-10 were wrong. That version of the code mirrored the page left to right; Qwen4 got −0.066 and 0.277, and the output showed words written backwards (「容内查核」 is 「核查内容」, "check the content", reversed; 「公式 1.3」, "formula 1.3", is 「3.1」 reversed). After the fix, a separate rerun at 20:35 gave the 99.3% in the 2026-12-09 table. Reproduced in one ticket on 12-13: with the same page mirrored left to right, both runs read only 0.168 correctly, mirror plus perspective 0.255, the current perspective 0.993, the clean page 1.0 (`build/evidence/persp-cause-064712.out`). On the mirrored page Qwen4 does not say it cannot read it; it invents a fluent passage of Chinese, which matters more than the wrong characters. On 2026-12-17 the script's own corner order gave the perspective image without the mirror, and Qwen4 read it at 100%.
- **Rotation, shadow and shrinking to 700 pixels wide lost nothing** beyond the multiplication sign under rotation. A 7° rotation matches the normal tilt of a hand-held shot; the shrink condition compressed the page to 0.56 of its original width and enlarged it back to the original size, leaving the glyphs with only just over half of their pixels, and it still read every character correctly.

Time per page was 3.6–8.4 s on 2026-12-17 (4.4–10.3 s on 2026-12-09; single requests in series; reruns with the same settings vary by this much too, and the 7.3 s in the first table is one sample of the same kind), that is, 7–17 pages per minute.

Not tested: handwriting, seals, creases, two-column layout, tables spanning pages, moiré from photographing a screen. This page is plain text plus one table, with no illustrations.
