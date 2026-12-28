---
subject: local-models:research:image-generation:2026-10-12-qwen-image-candidate
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/image-generation.md
---

# Qwen-Image-2.1: an unmeasured candidate (2026-10-12)

This page records the image-generation candidate the shortlist named on 2026-10-08, as it
stood on 2026-10-12. It was never installed or measured. The record was absorbed from
`~/projects/local-ai-evals` on 2026-12-17.

- Candidate: `Qwen/Qwen-Image-2.1`, revision `d26bb61231c349cf6b7896fa83353113880e1ba3`,
  under Qwen's research and non-commercial terms.
- Runtime: the complete pipeline would have needed `mflux` 0.21.0 and was not installed.
- Disposition: awaiting a complete encoder, transformer and VAE pipeline. There is no
  measurement, no generated image and no evidence directory for this candidate.

The host's chosen image models, `flux2-klein-4b-q4` and `z-image-turbo-q4`, were measured
separately on 2026-12-09; see the
[reference page](../../../reference/capabilities/image-generation.md).
