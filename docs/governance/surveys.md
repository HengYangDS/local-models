---
subject: local-models:governance:surveys
role: policy
state: canonical
relations:
  informs: ../research/README.md
---

# Survey method

How a candidate survey is made, so a page can be read after the fact. A candidate page or
scenario survey names the API read dates in its text and any page-specific limit; this page
holds the method every survey shares.

## Sources

- Parameter counts, licences, creation dates and download counts come from the Hugging Face
  API; library licences, stars and last push come from the GitHub API. A page names the day
  the APIs were read.
- A parameter count marked "n/r" is one the API did not report and the card does not give.
  A figure marked "~" or estimated from a base model is labelled where it appears.
- Library licences are the repository licence field. `NOASSERTION` means GitHub could not
  classify the licence file; the page says what the file itself declares.
- Download counts are a signal of use, not a measure of quality. Publisher benchmark results
  are not host evidence.

## Licences

- `undeclared` means the card has no licence field, so all rights stay with the author.
- `other` is a custom licence the card must be read for.
- A licence that allows commercial use (Apache-2.0, MIT, BSD-3-Clause, OpenMDW, CC-BY-4.0)
  is the only one an external deliverable may rely on; a conditional licence needs its full
  text read; a non-commercial or undeclared model stays in internal research until replaced.
- Gated repositories keep their terms; a gate is not a licence.

## Memory tiers

- Tier positions are estimates from the parameter count: BF16 about 2.2 GB per 1B parameters
  with 10 % overhead, FP8 or Q8 about 1.1, Q4 about 0.6. These are weights only; KV cache,
  activations and framework overhead come on top.
- A model is placed in the tier where the stated precision fits, as the candidate table's
  tier column says; "≤32" means at most 32 GB.
- A mixture-of-experts model takes memory by its total parameters and runs by its active
  parameters.
- Nothing is measured on an RTX 6000 Pro unless a page says so; a memory figure from a
  published file is labelled as such.

## What a page may claim

- A candidate is a model, library or project that matches the capability's effect; it is not
  qualified, installed or measured unless the page says which measurement ran on this host.
- A general model that can also do the job is named as such, not compared without a run.
- A model this host has not downloaded is listed with its source metadata only.
