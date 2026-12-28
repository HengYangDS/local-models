---
subject: local-models:research:text-generation:2026-12-09-qwen4-measurements
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# Qwen4-35B-A3B measurements and long context (2026-12-09)

This page records the measurements of Qwen4-35B-A3B on this host on 2026-12-09: Chinese short answers, math, code and reading an image, then the long-context needle tests at up to about 1M tokens, single and multiple needles at different positions. It is translated from the Qwen4-35B-A3B and long-context subsections of the 2026-12-09 measurement record (the part of section 5 after the decision models); the Chinese original is in git history at `docs/records/2026-12-09-测量记录.md`. The model overview and the index of all measurements are in the [local model survey](../../workstation/2026-12-09-local-model-survey.md).

## Qwen4-35B-A3B measured

| Case                                | Load to first token       | Prompt           | Generation       | Speed      | Notes                                        |
| ----------------------------------- | ------------------------- | ---------------- | ---------------- | ---------- | -------------------------------------------- |
| Chinese short answer (thinking off) | 2.2 s (cold start 38.3 s) | 34 tok / 0.85 s  | 81 tok / 7.89 s  | 10.3 tok/s | The first call is slower                     |
| Math reasoning (thinking on)        | 0 s                       | 53 tok / 0.94 s  | 700 tok / 40.5 s | 17.3 tok/s | 3^7=2187, correct                            |
| Code                                | 0 s                       | 56 tok / 0.90 s  | 700 tok / 18.1 s | 38.7 tok/s | Function and edge-case handling correct      |
| Reading an image                    | 0 s                       | 467 tok / 0.88 s | 261 tok / 2.68 s | 97.4 tok/s | Title, the 4 bars and the values all correct |

Resident memory was 20.3 GiB (context 8192), far less than the 36 GB download: Ollama leaves the 20B n-gram embedding table on disk and reads it on demand. At the same time qwen3.8:27b was still resident at 14.8 GiB; the two models coexisted without pressure.

## Long context (needle in a haystack)

A unique code, ZQ-4821, was buried in the exact middle of a long Chinese text, and the model was asked what the code was; prefill speed and whether the answer was right were recorded.

| Actual prompt length | Prefill time | Prefill speed | Generation     | Code found |
| -------------------- | ------------ | ------------- | -------------- | ---------- |
| 4,701 tokens         | 2.5 s        | 1,889 tok/s   | 8 tok / 0.08 s | Yes        |
| 18,729 tokens        | 9.9 s        | 1,896 tok/s   | 8 tok / 0.09 s | Yes        |
| 74,919 tokens        | 44.0 s       | 1,703 tok/s   | 8 tok / 0.12 s | Yes        |
| 127,707 tokens       | 86.4 s       | 1,478 tok/s   | 8 tok / 0.12 s | Yes        |
| 244,405 tokens       | 185.7 s      | 1,316 tok/s   | 8 tok / 0.12 s | Yes        |
| 488,757 tokens       | 452.2 s      | 1,081 tok/s   | 8 tok / 0.13 s | Yes        |
| 977,545 tokens       | 975.2 s      | 1,002 tok/s   | 8 tok / 0.20 s | Yes        |

All six levels hit. Each doubling of length roughly doubles the prefill time, and speed fell from 1,889 to 1,002 tok/s (about -47%). Ollama reported 22.9 GiB resident at 512K context, 21.7 GiB at 128K and 20.3 GiB at 8K: hybrid linear attention keeps the KV small and the 20B n-gram table stays on disk, so the main cost of long context is time, not memory. The actual prompt of the 1M level was 977,545 tokens; prefill took 975 seconds (16 minutes 15 seconds), and generating 8 tokens took 0.2 seconds. The memory reading for this level is missing (the process had ended by the time it was queried); extrapolated from the slope of the earlier levels it is about 24–25 GiB, not measured. After the run the system had about 61 GB of free memory, and swap stayed at 10.5 GB without rising.

## Multiple needles and edge positions (128K context, about 122K tokens per run)

| Item                                       | Result                        | Prefill |
| ------------------------------------------ | ----------------------------- | ------- |
| Needle at 0% (start)                       | Hit                           | 78.5 s  |
| Needle at 10%                              | Hit                           | 81.2 s  |
| Needle at 50%                              | Hit                           | 82.4 s  |
| Needle at 90%                              | Hit                           | 77.7 s  |
| Needle at 99% (end)                        | Hit                           | 76.9 s  |
| 10 needles spread evenly, all to be listed | 10/10 found, nothing invented | 77.4 s  |

Five single needles, placed from the start to the end, were all answered correctly; asked for all 10 needles at once, the model got every code and their order right, and produced no code that was not in the text. Resident memory held steady at 21.8 GiB. This round shows that at the scale of 120K tokens, position does not affect recall and multiple needles do not degrade it.

## The same tests at 1M context (about 915K tokens per run)

| Item                                       | Result                        | Prefill  | Resident |
| ------------------------------------------ | ----------------------------- | -------- | -------- |
| Needle at 0% (start)                       | Hit                           | 940.7 s  | 24.6 GiB |
| Needle at 10%                              | Hit                           | 1061.2 s | 24.6 GiB |
| Needle at 50%                              | Hit                           | 1113.2 s | 24.6 GiB |
| Needle at 90%                              | Hit                           | 1049.5 s | 24.6 GiB |
| Needle at 99% (end)                        | Hit                           | 982.0 s  | 25.0 GiB |
| 10 needles spread evenly, all to be listed | 10/10 found, nothing invented | 1005.2 s | 25.0 GiB |

All six rounds hit; position and multiple needles hold at the 1M scale as well. Each round's prefill took 16–19 minutes, about 1 hour 43 minutes in all (queued at 11:35, released at 13:20). Resident memory rose from 21.8 GiB at 128K to 24.6–25.0 GiB, so the 1M KV takes roughly 3 GB more. The 10% round was about 2 minutes slower because qwen3.8:27b (14.8 GiB) was loaded again in the same period and the two competed for memory and bandwidth; it is not a problem of long context itself.
