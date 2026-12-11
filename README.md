# local-models

本机本地模型的评测与落地仓库：评测脚本、调研报告、落地实践，以及自管权重的逐文件校验记录。

## 目录

- `bench/`：评测脚本。路径统一从 `bench/paths.py` 取，不写死本机路径。
- `docs/`：给人读的结论。
  - `本地模型调研-2026-12-09.md`：各任务的实测数字，含 LTX-2.3 与 2.5 的同票对照。
  - `本地模型落地实践-2026-12-12.md`：按任务选型、启动方式、本机数字与限制。
  - `纳管项目的模型能力-2026-12-10.md`：本机已装模型与各项目可用能力的对应。
  - `models.md`：本仓库自管权重的逐文件 sha256 与核对方法。
  - `retro/`：每日复盘。
- `build/`：权重与产物，被 `.gitignore` 排除。
  - `evidence/`：每次评测的输出（JSON、视频、音频、日志）。
  - `runtime/models/`：mflux 图像模型等本地权重。
  - `runtime/work/`：一次性脚本与中间文件。

## 跑之前

- 重活（GPU 模型、全量评测、构建）按 ETHOS 的一张票跑，一个会话同时最多两张；排票前读 `sysctl vm.swapusage` 与 `kern.memorystatus_vm_pressure_level`，入场要求已用 swap 低于 32 GiB、压力为 1。
- `video_eval.py` 与 `music_eval.py` 自带看门狗：运行中 swap 到 32 GiB 或压力到 2 就终止并记 `kill_reason`。32 GiB 是入场线，不是运行安全线。
- 同一组数字只有在同一张票里背靠背跑出来才可比；跨批次比较作废。
- 权重用 `hf download <仓库> --revision <commit> --local-dir <目录>` 钉版本；下载后登记进 `docs/models.md`。

## 入口

先按任务查 `docs/本地模型落地实践-2026-12-12.md`。脚本的用法写在各文件头的 docstring 里；输出落在 `build/evidence/<任务>/`。

## 来历

2026-12-12 从 `~/qwen4-bench` 迁入。迁移前后 52 个脚本与文档的 sha256 全部一致；旧目录已清空。权重没有入库，位置与哈希见 `docs/models.md`。
