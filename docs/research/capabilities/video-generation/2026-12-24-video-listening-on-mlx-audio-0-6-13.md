---
subject: local-models:research:video-generation:2026-12-24-video-listening-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/video-generation.md
---

# Video listening on mlx-audio 0.6.13 (2026-12-24)

The listening check reads the sound track of a generated video with Qwen3-ASR-1.7B on mlx-audio and
looks for the line it was asked to say. The clip in which a speaker says "Good morning, everyone." was read again on 0.6.13 in the two
stored videos of the LTX-2.3 and LTX-2.5 generations (`speaker.mp4` and `v25-speaker.mp4`). **Each
heard the line word for word, as before**, with the same loudness reading, 0.0734 and 0.1558.

## How it was run

`local-models eval video-generation listen` on a copy of each manifest, admitted at 10:33:10 and
10:33:33 (UTC+8); each run took a few seconds and was alone in its host ticket. mlx-audio 0.6.13.
The videos are stored files made on 2026-12-11.

## Evidence

- `build/evidence/remeasure-20261223/video/listen-051133.json` and `listen-095535.json`, beside the
  copied manifests; the ticket logs are in `build/evidence/remeasure-20261223/tickets/`.
- Compared with `build/evidence/video/out/listen-051133.json` and `listen-095535.json`.

## Unproved

Two clips of one sentence. The generation of the videos was not repeated.
