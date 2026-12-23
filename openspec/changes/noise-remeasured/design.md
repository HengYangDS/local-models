## Context

The evaluation mixes 100 sentences with four kinds of noise at four levels, 1,700 files with the
clean ones, and reads each with two models.

## Goals / Non-Goals

**Goals:** say whether the published figures under noise hold on 0.6.13, and on what evidence.

**Non-Goals:** the pass that leaves the language to the model; other noise, rooms or speakers.

## Decisions

- **The files are compared before the text.** The run makes its mixes again from fixed seeds. Their
  hashes were taken before the run, so equal files show that a difference in the text can only come
  from the software or the model.

## Risks / Trade-offs

- No speed is compared: other sessions' work ran on the host.
