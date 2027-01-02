## 1. Add the option

- [x] 1.1 Add `--page PATH` to `ocr_glm.py`, with the refusals and the page result; done when the default nine-variant run is unchanged in code and a page run writes its text with no score.
- [x] 1.2 Add tests for the option, its refusals and a page run reading no truth file; done when they pass.

## 2. Measure and record

- [ ] 2.1 Run GLM-OCR alone on `book-p2.png` in a host ticket, compare its text and order with the pipeline's output; done when the result is in the evidence directory.
- [ ] 2.2 Write the research page and update the reference page's Limits, the research README and the CHANGELOG; done when they state what the run showed and what it left unproved.
- [ ] 2.3 Have the change read by a reader who has not seen it; done when each finding is answered.
- [ ] 2.4 Run `mise run check`; done when it exits 0.
