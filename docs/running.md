# 在本机跑

这一页写跑之前必须知道的事：硬约束、测量方法、本机没有的、许可。选哪个模型见 `coverage.md`；脚本在 `bench/<能力>/`，每个脚本的用法在文件头 docstring 里。

## 一、每个能力怎么启动

| 能力                   | 入口                                                                                                                                                                                                                                                                                                                                                                                             |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 模型冒烟               | `bench/smoke.py`（四个题目，看连通、速度和常驻）                                                                                                                                                                                                                                                                                                                                                 |
| 文本、Agent、工具调用  | `ollama run qwen4:35b-a3b-q4_K_M`；长上下文用 llama.cpp                                                                                                                                                                                                                                                                                                                                          |
| 图像、视频理解         | Ollama chat 带 `images`；原生视频用 `llama-server --video-fps 1 --media-path <dir>`                                                                                                                                                                                                                                                                                                              |
| 中文 ASR               | `bench/audio/asr_zh.py`；解释器用 uv tool 的 mlx-audio                                                                                                                                                                                                                                                                                                                                           |
| 字幕对齐               | `bench/audio/align_real2.py`（真人）、`bench/audio/align_onsets.py`（合成）；`align_eval.py` 造夹具                                                                                                                                                                                                                                                                                              |
| TTS 与克隆             | mlx-audio 或 `bench/audio/audio_eval.py`                                                                                                                                                                                                                                                                                                                                                         |
| 音频理解               | `bench/audio/audio_understanding.py`；情绪与中文问句用同目录的 `audio_emotion_*`、`audio_zh_sound.py`                                                                                                                                                                                                                                                                                            |
| 音乐生成               | `bench/music/music_eval.py`（先设 `ACESTEP_MLX_VAE_CHUNK=512`，用 ACE-Step 自己的 venv）                                                                                                                                                                                                                                                                                                         |
| 文本 embedding         | `bench/text/embed_hard.py` 评测（Ollama 的 embedding 接口；请求体里的 `instruction` 字段会被忽略，指令要写进查询文本）                                                                                                                                                                                                                                                                           |
| 多模态 embedding       | `bench/text/mmembed_eval.py`（mlx-vlm）                                                                                                                                                                                                                                                                                                                                                          |
| 重排                   | `bench/text/rerank_eval.py`（干净 20 对）；`--hard` 在 202 段干扰语料上重排 top 20，报 recall@1/@5。解释器要同时有 `mlx` 与 `mlx_lm`（本机是 hindsight-embed 的 uv 工具 Python；默认 `python3` 没有 `mlx`，mlx-vlm 的没有 `mlx_lm`）                                                                                                                                                             |
| 代码检索               | `bench/vision/blink_eval.py`（`--root` 换语料）                                                                                                                                                                                                                                                                                                                                                  |
| OCR / 文档解析         | `bench/ocr/run_glm.sh`（mlx-vlm 服务 + `glmocr parse` + 重排，参数见脚本头）；`bench/ocr/ocr_degraded.py`（Ollama 降质档）                                                                                                                                                                                                                                                                       |
| 版面解析（坐标、表格） | `glmocr parse`（uv tool，Python 3.12），识别接本机 `python -m mlx_vlm.server`                                                                                                                                                                                                                                                                                                                    |
| 图像生成               | `bench/vision/imggen.py`（mflux）                                                                                                                                                                                                                                                                                                                                                                |
| 视频生成               | `bench/video/video_eval.py`（先设 `LTX2_VAE_DECODE_BUDGET_GB=16`）                                                                                                                                                                                                                                                                                                                               |
| symphron 判读          | `bench/symphron/symphron_judge.py`（stdin/stdout 各一份 JSON 的侧车）；批量：`judge_items.py`，投影：`project_items.py`，提案卡：`proposals.py`，打分：`score.py --by level\|items\|safety`（`--split` 按「有无要求」细分不保留的那些）；真实消息回放：`live_replay.py`（`SYMPHRON_SRC` 指向 symphron 源码，走 symphron 自己的提案代码），审阅页：`render_cards.py --html`（逐张审阅、自动计时） |

## 二、本机的五条硬约束

1. **内存双线看门狗。** 重活开跑前读 `sysctl vm.swapusage`（已用 < 32 GiB）与 `kern.memorystatus_vm_pressure_level`（须为 1）；运行中 swap 到 32 GiB **或压力到 2** 就停。32 GiB 只是入场线；本机在 swap 约 15 GB 时就可能到压力 2。两个脚本的看门狗已内置这两条。
2. **按总内存自选的默认值先压小。** ACE-Step 的 VAE 解码窗口按总内存自选 2048 帧（单首 34 GB）；LTX 的 VAE 预算默认取统一内存一半（64 GB）。先设 `ACESTEP_MLX_VAE_CHUNK=512`、`LTX2_VAE_DECODE_BUDGET_GB=16`，再跑。
3. **GPU 重活走主机票。** 首选 `queue-ticket.py`：本仓库没有 mise 配置、没有钉 ethos，它接受调用者 PATH 上的 `ethos`（12-13 实测 `--entry-check` 退出 0）。ethos 由 mise 装在 `~/.local/share/mise/installs/github-heng-yang-ds-ethos/<版本>/bin`，agent 的 shell 默认不在 PATH 上，要先加进去（目录取 `mise where github:heng-yang-ds/ethos` 的输出；12-16 两次因此被拒）。它要求 `ETHOS_ACTOR`，取 `CLAUDE_CODE_HOST_SESSION_ID`（带 `local_` 前缀的那个，不是 `CLAUDE_CODE_SESSION_ID`），日志记下队列文件与排队、入场、释放时刻。用法：

   ```bash
   PATH="$(mise where github:heng-yang-ds/ethos)/bin:$PATH" ETHOS_ACTOR="agent:claude:session:$CLAUDE_CODE_HOST_SESSION_ID" python3 -I ~/projects/agentic-workstation-notes/libexec/queue-ticket.py --root /Users/yheng/projects/local-models --wait <秒> --log <文件> [--precheck '<命令>'] -- <命令>
   ```

   兜底是 `ethos host run --wait 14400 --root /Users/yheng/projects/local-models -- <cmd>`（ethos 用安装目录里的全路径）。这条路 START 的排队时刻只从队列文件 `~/Library/Application Support/ethos/host-admission/v1/*.json` 的 `since` 读，不手写；`owner` 为空时在 START 里写会话 id。这个版本的 `ethos host run` 不打印排队、入场与释放（12-13 实测）：队列文件名第二段是它的 pid，`pgrep -P <pid>` 第一次返回非空就是入场，队列文件消失就是释放。不要用 `pgrep -f <脚本名>` 认子进程，它会匹配到包装进程自己的命令行。

   排队后立刻读队列文件、签 START（含排队时刻与入场前的 swap、压力读数），再等它跑；12-13 有一张票因为先去看别的，入场并释放之后才发现没签 START，排队时刻补不回来。START 与 DONE 发给 agentic-workstation-notes 会话（owner 12-15 选「全接，三家停手」后由它持有准入记录），DONE 写排队、入场、释放三个时刻、退出码和每条命令的实测耗时；预计耗时只能拿同样输入的前一次来估，输入变了要说明。每会话队列最多 2 票；同一仓库的判读、转写等 GPU 步骤可共享一张票（合计 30 分钟内）。

4. **共用常驻模型时，别人的设置就是你的设置。** 本机 Ollama 的一个运行器被几方共用（12-16 起侧车与 Hindsight 共用 `qwen3.8:27b-q4_K_M`），三件事要按全部调用方一起看，不能只看自己这一侧：
   - 保留时长：每个带 `keep_alive` 的请求都会覆盖运行器的保留时长，最后一个调用方说了算（Ollama 0.40.22 `server/sched.go:551-552`）。
   - 运行器选项：请求里的 `num_ctx`、`num_batch`、`draft_num_predict` 与已载运行器不同，Ollama 就整只重载（日志 `runner options changed`）。齐不齐以日志里 llama-server 的启动参数为准，不以对方的配置文件为准（`num_batch` 写在 Hindsight 的代码里）。
   - 并行位：`OLLAMA_NUM_PARALLEL=1` 时所有调用方排一个队，别人的长调用会让你的短调用超时。

   改共用资源之前，先列出它的全部调用方和卸载方（Ollama 日志、`lsof -i :11434`、各方配置），再动。

5. **墙钟不可跨批次比。** 同模型同参数的墙钟随磁盘缓存与并发波动可达一倍（LTX-2.3 的 4 秒段 49 s → 109 s，差别几乎全在权重加载）。选型比较只看**同一张票里背靠背跑的每步时间**；跨批次只报单次观测。

## 三、测量方法（可复用）

- **每段独立进程 + `/usr/bin/time -l`**，读 `peak memory footprint` 与 `maximum resident set size`；进程内再读 swap 与压力。
- **同票对照**：两代或两种设置的命令放进同一张票连续跑，消除系统状态差。
- **判读模型 + 目视核对**：本地 Qwen4 按题判「是/否」，同时拿另一条提示词的片段作对照（防见什么都说「是」）。判读会偏严：LTX-2.5 的 16/24 里有 7 个「否」经目视推翻，报告数字必须和目视结论一起读。
- **首帧 PSNR**：抽第 0 帧与起始图算 PSNR 与平均绝对差，判断图生视频有没有保持输入。
- **同种子复现**：同参数再跑一次，比 mp4 的 sha256；LTX 可复现，ACE-Step 不可复现。
- **SDK 管线接本机模型**：`glmocr parse --mode selfhosted --layout-device cpu --set pipeline.ocr_api.api_url http://127.0.0.1:8973/v1/chat/completions --set pipeline.ocr_api.model <GLM-OCR 快照绝对路径> --set pipeline.layout.model_dir PaddlePaddle/PP-DocLayoutV3_safetensors`；`model` 必须写快照路径，写 `glm-ocr` 会被 mlx-vlm server 当成仓库名去下载并回 400。`glmocr` 用 `uv tool install 'glmocr[layout]' --python 3.12` 装，版面权重走 HF 缓存。

## 四、本机没有的（别当成已验证）

以下只出现在调研里，没有下载或没有跑过：

- 文本/视觉：Qwen3.8-Flash-Next、Qwen3-VL-30B-A3B
- 语音：Fun-ASR-Nano、SenseVoiceSmall、VoxCPM2、Qwen2.5-Omni-7B（本机无 MLX 实现）、Gemma 4 12B Unified
- 音乐：Stable Audio 3 Small、ACE-Step XL 4B
- 检索：harrier-oss-v1-27b、KaLM-Embedding-Gemma3-12B、jina-embeddings-v5-omni-nano、Qwen3-Reranker-0.6B
- OCR：PaddleOCR-VL-1.8、dots.ocr、MinerU 2.5
- 图像：Qwen-Image
- 视频：Wan 2.2 TI2V-5B

## 五、许可速查

| 模型                                               | 许可                         | 商用                                           |
| -------------------------------------------------- | ---------------------------- | ---------------------------------------------- |
| Qwen 系列（4、3-ASR、3-TTS、2-Audio、3-Embedding） | Apache-2.0                   | 可以                                           |
| ACE-Step 1.5                                       | MIT                          | 可以                                           |
| FLUX.2-klein-4B、Z-Image-Turbo                     | Apache-2.0                   | 可以                                           |
| EmbeddingGemma 2                                   | Gemma 许可（需遵守使用条款） | 需读条款                                       |
| jina-reranker-v3.5-mlx                             | cc-by-nc-4.0                 | **不可以**                                     |
| LTX-2.3 / 2.5                                      | LTX-2 社区许可               | 年收入 1000 万美元以上须另购；其余条款未逐条读 |

## 六、按需待做

- 两阶段与蒸馏的画质对比：目前只有速度与内存，画质没有客观比较。
- 长于 16 秒的视频：16 秒峰值 31 GB，再长需要测内存与看门狗。
- 人物一致性（图生视频跨片段）：需要专门的评测集。
- Wan 2.2：暂不做。
