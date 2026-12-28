---
subject: local-models:research:visual-understanding:2026-12-09-video-understanding
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/visual-understanding.md
---

# Video understanding: sampled frames and native video input (2026-12-09)

This page holds the video-understanding measurements of the 2026-12-09 measurement record. It is translated from the first two subsections of that record's section 7 (supplementary measurements of vision and retrieval): understanding from sampled frames, and native video input through llama.cpp. The Chinese original is in git history at docs/records/2026-12-09-测量记录.md.

## Video understanding from sampled frames

Ollama's API accepts images but not video, so this item tests "understanding after frame sampling", not native video input. Two self-made test videos:

| Test      | Video content                               | Frames given to the model       | Correct answer | Model answer                                                                     |
| --------- | ------------------------------------------- | ------------------------------- | -------------- | -------------------------------------------------------------------------------- |
| Direction | 6 s, a red square moving from left to right | two frames, at 0.5 s and 5.5 s  | to the right   | to the right, and it pointed out that the first frame is left and the last right |
| Order     | 12 s, digits appearing one after another    | three frames, at 2 s, 6 s, 10 s | 3→1→2          | 3→1→2                                                                            |

Both were right, and on the direction question the model also gave the positions in the first and last frames as its basis, which shows it really compared the two frames rather than guessing. But the frame sampling happens on the client, so the model cannot see the motion between frames and can only describe "the relation between these two frames". Native input was tested separately; see below.

## Native video input (llama.cpp takes the video directly)

Ollama's `/api/chat` accepts only images, but llama.cpp 1.1.1 understands the `video_url` content type and samples frames itself at `--video-fps`. A separate llama-server was started with the Qwen4 GGUF and mmproj that Ollama had already downloaded, and the same videos were fed in whole:

| Test            | Correct answer | Model answer                                                                                                                                                                                                                                                                                                            | prompt tokens | Time   |
| --------------- | -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | ------ |
| Direction (6 s) | to the right   | 「向右。依据：红色方块的水平位置随时间逐帧增大，从画面左侧逐步移动到右侧，而垂直位置基本不变」 ("To the right. Basis: the red square's horizontal position increases frame by frame over time, moving step by step from the left of the picture to the right, while its vertical position stays essentially unchanged") | 5,385         | 8.5 s  |
| Order (12 s)    | 3→1→2          | 3→1→2                                                                                                                                                                                                                                                                                                                   | 10,711        | 14.2 s |

Server start parameters:

```sh
llama-server -m <qwen4 的 gguf blob> --mmproj <mmproj blob> \
  -c 32768 -np 1 --port 18080 --no-webui -fa auto \
  --video-fps 1 --media-path /Users/yheng/projects/local-models/build/evidence/vid
```

The request body gives `{"type": "video_url", "video_url": {"url": "file://a.mp4"}}`. `file://` is accepted only when `--media-path` names that directory; otherwise the server returns 400.

Three observations:

- The temporal basis is real. The answer to the direction question said 「水平位置随时间逐帧增大、垂直不变」 ("the horizontal position increases frame by frame over time, the vertical stays unchanged"), which the frame-sampling path cannot give: frame sampling can only compare two still images.
- The token count is set by the number of frames. At 1 fps a 12-second video needs 10,711 tokens; the 8K context of the first attempt hit `exceed_context_size_error` straight away. Estimated at 1 fps, a 32K context holds about 38 seconds of video.
- The audio track was not tested. These two videos have no audio track of their own, and I did not verify whether this llama.cpp path can carry audio.
