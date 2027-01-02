## 1. Add the option and fixture

- [x] 1.1 Add the FLEURS reference fixture (`clone-reference.json` and `.wav`) and check its digest; done when the fixture test passes.
- [x] 1.2 Add `--clone` to `audio_eval.py` and declare `clone-round-trip`; done when the default run is unchanged and the clone run passes the reference clip.
- [x] 1.3 Add tests for the default and clone calls; done when they pass.

## 2. Measure and record

- [ ] 2.1 Run `local-models eval speech-synthesis clone-round-trip` in a host ticket; done when it exits 0.
- [ ] 2.2 Write the research page, the reference page's numbers, README and `CHANGELOG.md`; done when each cites the ticket.
- [ ] 2.3 Have the change read by a reader who has not seen it; done when each finding is answered.
- [ ] 2.4 Run `mise run check`; done when it exits 0.
