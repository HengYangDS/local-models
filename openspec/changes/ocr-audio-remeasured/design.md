## Context

The three English tasks of audio understanding and GLM-OCR on nine versions of one page keep every
answer, so two runs can be compared one by one. The pipeline keeps its regions, boxes and text.

## Goals / Non-Goals

**Goals:** say for each published number whether it holds on the new release, and on what evidence.

**Non-Goals:** the `degraded` evaluation, whose model runs in Ollama and not in mlx-vlm; the Chinese
sound and emotion questions and the option-order control, which were not run again.

## Decisions

- **The pipeline runs on two pages.** The book page has a stored output of 2026-12-13 made with the
  same options, so it can be compared region by region. The sample page is the one behind the
  published 12 seconds; its output was not kept, and only the count of its regions was written down.
- **No speed is compared.** Other sessions' work ran on the host, and the evidence rules compare speed
  only inside one ticket.

## Risks / Trade-offs

- Equal answers on these inputs do not show that every input gives equal answers.
