# local-models

本机本地模型的评测与落地仓库：评测脚本、按能力沉淀的结论，以及自管权重的逐文件校验记录。它回答一个问题——
**每个任务用哪个本地模型、证据够不够、由谁在跑。**

## 结构

- `bench/`：评测脚本，按能力分目录（`symphron/`、`ocr/`、`audio/`、`music/`、`video/`、`vision/`、`text/`）。
  路径只有 `bench/paths.py` 一处出处，评测夹具只有 `bench/fixtures.py` 一处出处。
- `docs/`：给人读的结论。每一处的职责与读法见 `docs/README.md`；先读它，再读具体文档。
- `build/`：权重与产物，被 `.gitignore` 排除。`evidence/` 是每次评测的输出，`runtime/` 放权重与中间文件；
  要留存的结论进 `docs/`，这里只留原始证据。

## 跑之前

- 重活按 ETHOS 的一张票跑，入场与运行中的内存线、排票命令与兜底见 `docs/running.md`。
- `video_eval.py` 与 `music_eval.py` 自带看门狗：运行中 swap 到 32 GiB 或压力到 2 就终止并记 `kill_reason`。
  32 GiB 是入场线，不是运行安全线。
- 同一组数字只有在同一张票里背靠背跑出来才可比；跨批次比较作废。
- 权重用 `hf download <仓库> --revision <commit> --local-dir <目录>` 钉版本；下载后登记进 `docs/models.md`。

## 入口

按任务查 `docs/coverage.md`（当前状态）与 `docs/running.md`（怎么跑）；脚本的用法写在各文件头的 docstring 里，
输出落在 `build/evidence/<任务>/`。

## 来历

2026-12-12 从 `~/qwen4-bench` 迁入。迁移前后 52 个脚本与文档的 sha256 全部一致；旧目录已清空。权重没有入库，
位置与哈希见 `docs/models.md`。
