## Context

The 2026-12-25 and 2026-12-26 retrospectives name Dory 2.0-4B as untested until a llama.cpp build
knows `dory2`. The branch `nemotron-academia` of `shan18/llama.cpp` (pull request #32766, with
its dependency #32765) adds it. The build and the run are local evidence under `build/`; the
model is not in `catalog/models.toml`.

## Goals / Non-Goals

**Goals:** record what was built, how the model loaded, the three smoke answers with their
timings and limits, and the ticket times.

**Non-Goals:** adding the model to the catalog; scoring the answers with the rubric; a second
run or a long-context run; a CUDA build for the 96 GB card.

## Decisions

- **The page is one run, three unscored prompts.** It follows the `llama-smoke` prompts at an
  8,192-token context so the numbers sit beside the 2026-12-18 smoke table, and it names the
  cap that stopped the math and code answers.
- **The build string is explained, not hidden.** The binary reports commit `92b3f66`, which is
  the enclosing local-models commit, because llama.cpp's `cmake/build-info.cmake` reads git from
  the enclosing repository; the source is the branch tarball at head `957aeb2e51`.

## Risks / Trade-offs

- The pull request is a draft; the branch can move and the build is not reproducible from a
  commit hash in Git. The page says so.
- One run at one context; no figure for the 96 GB card.
