# 覆盖：任务 → 模型 → 证据

这一页是**当前状态**的唯一结论页。它只回答三件事：本机每类任务用哪个模型、用什么数字支撑、由谁在跑。详细测量与陷阱在 `records/`，那两份是带日期的记录，不以现状为准；权重身份在 `models.md`；怎么跑在 `running.md`。模型或消费者变动时改这一页，不要改记录。

数字都出自同票背靠背的运行，`evidence/` 下的文件是出处；标「公开资料」的没有本机数字。

## 已覆盖并实测的 14 类

| 任务                        | 模型                                                     | 本机实测                                                                                  | 脚本（`bench/`）                                                                                                                             | 谁在用                                                                           |
| --------------------------- | -------------------------------------------------------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| 文本、Agent、工具、长上下文 | `qwen4:35b-a3b-q4_K_M`                                   | 意图 40 题、急切度 29/30、p50 56 ms；1M 上下文捞针                                        | `text/qwen4_intent.py`、`text/longctx_probe.py` · `evidence/longctx/`                                                                        | archpub、rethinking-work、guidelines、dmgr（无样本）、symphron（12-15 接上侧车） |
| 图像、视频理解              | 同一个 Qwen4（视觉投影 0.9 GB）                          | 方向/顺序题全对；12 秒视频 1 fps 约 10.7K token                                           | 无独立脚本（一次探针，见记录） · `evidence/vid/`                                                                                             | 同左                                                                             |
| 中文 ASR（独立转写）        | Qwen3-ASR-1.7B（MLX）                                    | 1308 段 CER 6.33%（数字归一 5.41%）；RTF 0.03                                             | `audio/asr_zh.py` · `evidence/asr-zh/`                                                                                                       | 无钉住                                                                           |
| 中文 ASR（影片构建）        | Qwen3-ASR-0.6B                                           | CER 6.78%（5.84%）                                                                        | 同上，模型参数                                                                                                                               | filmkit，三部影片按它的 pin                                                      |
| 字幕对齐                    | Qwen3-ForcedAligner-0.6B                                 | 起点误差 ≤90 ms；稳态 170 倍速                                                            | `audio/align_real2.py`、`audio/align_onsets.py` · `evidence/align/`                                                                          | filmkit                                                                          |
| TTS 与克隆                  | Qwen3-TTS-1.7B（MLX）                                    | RTF 0.49–0.52；3 秒克隆；回转 CER 2.63%                                                   | `audio/audio_eval.py` · `evidence/tts/`                                                                                                      | filmkit；rethinking-work 朗读版                                                  |
| 音频理解（环境声、情绪）    | Qwen2-Audio-7B-Instruct 4-bit                            | 环境声 53.7%（基线 6.25%）；情绪英文 54.2%，中文不可用                                    | `audio/audio_understanding.py`、`audio/audio_emotion_control.py`、`audio/audio_emotion_zh.py`、`audio/audio_zh_sound.py` · `evidence/audio/` | 无                                                                               |
| 音乐生成                    | ACE-Step 1.5（turbo + 1.7B LM）                          | 2.6–4 分钟歌 20–35 s，RTF 0.14；歌词错字率中 6.1% / 英 4.3%                               | `music/music_eval.py` · `evidence/music/`                                                                                                    | 无（影片明确无音乐）                                                             |
| 文本 embedding              | `qwen3-embedding:8b`（质量）/ `0.6b`（延迟），查询带指令 | 146 题 T2Reranking 加 20 题近义：hit@1 0.630 / 0.569；e5-small 0.610                      | `text/embed_hard.py` · `evidence/embed-hard-*.out`                                                                                           | dmgr（无样本，未测）；Hindsight 用 e5-small                                      |
| 多模态 embedding            | EmbeddingGemma 2 4-bit（2.16 GB）                        | 图→文 85.2%；202 段干扰下文→文 35%；音频 21.8%/15.6%                                      | `text/mmembed_eval.py` · `evidence/mmembed/`                                                                                                 | 无                                                                               |
| 重排                        | jina-reranker-v3.5-mlx（1.1 GB）                         | recall@1 100%，p50 25 ms；难题集 65%→95%                                                  | `text/rerank_eval.py` · `evidence/loose/`                                                                                                    | 无；Hindsight 用 mmarco-mMiniLMv2-L12-H384-v1                                    |
| 代码检索                    | semble 0.7.4 的 `blink-code-16M-int8` + BM25             | 本仓库 486 块：行为题 hit@1 0.571（关重排 0.829），符号题 0.488（关重排 0.279）           | `vision/blink_eval.py` · `evidence/blink-*.out`                                                                                              | semble 的 MCP server                                                             |
| OCR / 文档                  | 转写 GLM-OCR（2.66 GB）；要结构用 Qwen4 视觉             | 九种退化：GLM-OCR 八项 100%、模糊 σ=2.5 漏 4 字，每页 1.2–1.4 s；SDK 管线一页端到端 12 秒 | `ocr/ocr_degraded.py`、`ocr/ocr_glm.py`、`ocr/run_glm.sh` · `evidence/ocr-degraded/`、`evidence/ocr-e2e/`                                    | 无钉住，按需调用                                                                 |
| 图像生成                    | FLUX.2-klein-4B q4 / Z-Image-Turbo q4                    | 4.7–5.1 s/张；14.3–15.3 s/张                                                              | `vision/imggen.py` · `evidence/img/`                                                                                                         | rethinking-work 封面与插图                                                       |
| 视频生成                    | LTX-2.5（70 GB）/ LTX-2.3（29.8+8.1 GB）                 | 4 秒 80–110 s；8 秒 102 s；16 秒 235 s；图生视频 80–82 s                                  | `video/video_eval.py` · `evidence/video/`                                                                                                    | 无（画面由代码画）                                                               |

三条容易读错的取舍：**ASR 两个版本并存是有意的**（独立转写 1.7B，影片构建按 filmkit 的 pin 用 0.6B）；**代码检索的默认只在符号查询上成立**，按行为描述查要关重排，中文查询改字面检索；**文本 embedding 两个默认各有代价**，8B 质量高但编码慢 4.6 倍。

## 装了没测的 6 组

| 模型                                                                              | 大小      | 是什么             | 值得测吗                              |
| --------------------------------------------------------------------------------- | --------- | ------------------ | ------------------------------------- |
| `microsoft/Fara1.5-4B`                                                            | 9.1 GB    | GUI Agent          | 暂不测：15 个项目里没有需要操作界面的 |
| `nvidia/nemotron-3.5-asr-streaming-0.6b`                                          | 2.37 GB   | 流式 ASR           | 暂不测：没有实时转写场景              |
| `minishlab/potion-code-16M-v2`                                                    | 33.5 MB   | 静态代码 embedding | 值得测：先看有没有场景                |
| 评测基线（bge-small、MiniLM、ms-marco、e5-small、faster-whisper、wav2vec2、snac） | 约 1.7 GB | 早期评测的对照物   | 不测也不删                            |

## 没有的 9 类

| 类型                 | 装不装                | 理由                                                                                                       |
| -------------------- | --------------------- | ---------------------------------------------------------------------------------------------------------- |
| 代码补全 / FIM       | 不装                  | 要模型的项目都不产出代码；写代码的是 agent                                                                 |
| 专用翻译             | 不装                  | Qwen4 整本进上下文已实测，质量更好且不多一份权重                                                           |
| VAD / 说话人分离     | 不装                  | 没有多说话人录音；ASR 自带分段                                                                             |
| 人声分离 / 降噪      | 不装                  | 旁白是合成音、源音频干净                                                                                   |
| 音效生成             | 不装                  | 三部影片按设计无音乐无音效（能力问题，不是模型问题）                                                       |
| 图像编辑 / 超分      | 不装                  | archpub 图版由代码生成；要修图时先调研                                                                     |
| 安全护栏             | 不装                  | 本机不对外提供服务；内容评审已有 Qwen4                                                                     |
| 草稿模型（投机解码） | 不装                  | MoE 激活 3B 已到 56 ms，收益有限                                                                           |
| 文档版面解析         | 已装 GLM-OCR SDK 管线 | 版面 CPU 0.6–0.9 秒/页、25 类、每块给坐标与类别；整条 26.8 秒/页；代价是每块一次请求，比整页直读慢约 20 倍 |

## 三个检索组件钉在哪

Hindsight：生成 `qwen3.8:27b-q4_K_M`（11-24 起由 API 的 launchd 配置覆盖 profile 里的 `qwen3.8:27b-mlx`，见 notes 仓库 `supply-chain.md`）、embedding `multilingual-e5-small`、重排 `mmarco-mMiniLMv2-L12-H384-v1`。semble 0.7.4：`minishlab/blink-code-16M-int8`，MCP server 启动即预加载。filmkit：构建链钉 Qwen3-ASR-0.6B。表里被钉住的模型，升级要动对应消费者，不在这张表里改。

## 其他在用的调用方

opencode 2.5.1（Homebrew，`opencode serve --service`）：`~/.config/opencode/opencode.json` 的 `model` 与 `small_model` 都是 `ollama/qwen3.8:27b-mlx`，12-16 之前这里没有登记它；Ollama 日志里 mlx 变体 12-14 起被装上 8 次，12-16 有 4 次（15:42、19:06、20:43、21:37），20:4x 两份 qwen3.8 曾同时常驻（mlx 18 GB、q4_K_M 15 GB）。mlx 变体的调用方很可能是它，依据是 20:4x 与 21:5x 两次用 `lsof` 看，连着 11434 的除 Ollama 自己外只有它，没有逐条请求的归属证据。

## 检索层现在怎么用

三条 12-14 规划里要收口的说法，结论如下；依据见 `records/2026-12-12-选型与陷阱.md`。

- **e5-small 在它自己的消费者上没测过。** 表里 0.610 是它在本文库 146 题上的数字，不是 Hindsight 检索上的数字；Hindsight 每天在跑，量它要拿它自己的语料与查询，没有这些之前记为未测。
- **embedding 两个默认不预设。** 0.6B 给延迟敏感的路由与去重，8B 给质量优先的消费者；出现第一个质量优先的消费者时按它的语料量一次再定，之前保持现在两处各自的用法。
- **semble 与重排各有一条用法边界。** 中文查询拿不到结果（BM25 不切中文），中文找法用 `rg`；jina-reranker-v3.5-mlx 是 cc-by-nc-4.0，商用或对外交付时换成 Apache 许可的 Qwen3-Reranker 或 bge-reranker。

## 未证实

embedding 的难题重测是单次运行，题库由英文检索集翻译而来；代码检索的数字出自两个语料各一次，题库与被检文本同源；GLM-OCR 只在「Text Recognition:」一种提示下测过；MinerU 2.5 只有公开资料。完整的限定见两份记录各自的「未证实」。
