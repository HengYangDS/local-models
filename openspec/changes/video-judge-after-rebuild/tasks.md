## 1. Measure

- [x] 1.1 Run `local-models eval video-generation judge` on the three 2026-12-29 single-clip reports and the four 2026-12-30 reports, each in a host ticket; done when each `judge-*.json` exists and its ticket log is under `build/evidence/video/`.
- [x] 1.2 Build the four-frame tiles of the seven clips and look at them; done when each tile is a `review-*.png` under `build/evidence/video/out/` and the look is recorded in the research page.

## 2. Record

- [x] 2.1 Write the answers, the visual check, the ticket table and the evidence files into `docs/research/capabilities/video-generation/ltx-after-rebuild.md`; done when every figure matches the judge reports and ticket logs.
- [x] 2.2 Update `docs/reference/capabilities/video-generation.md` and `CHANGELOG.md`; done when both state the judge run and the remaining limits.
- [x] 2.3 Have the change read by a reader who has not seen it; done when each finding is answered.

## 3. Checks

- [x] 3.1 Run `mise run check`; done when it exits 0.
