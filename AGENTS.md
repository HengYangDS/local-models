# 本仓库的约定

共用的信、达、雅与执行规则在 `~/projects/agentic-workstation-notes/rules/AGENTS.md`，目录家族规则在
`~/projects/AGENTS.md`；这里只写本仓库自己的，规则与带日期的案例分开：案例进 `docs/`，这里留结论和做法。

## 目录与运行

- `build/` 是生成区，永不提交：权重、评测产物、中间文件。要长期保留的结论写进 `docs/`，原始输出留在
  `build/evidence/`，靠引用指向。
- `bench/` 按能力分目录：`symphron/`（判断器、投影、提案、打分）、`ocr/`、`audio/`（对齐、ASR、音频理解）、
  `music/`、`video/`、`vision/`（视觉理解、图片生成）、`text/`（嵌入、检索、长上下文、意图）。根上留
  `paths.py`（路径的唯一出处）、`fixtures.py`（评测夹具的唯一出处）、`smoke.py`（模型的冒烟入口）、
  `peak_rss.py`（采样 llama-server 的常驻内存）。
- 脚本以 `python -I bench/<group>/<name>.py` 运行。`-I` 把脚本目录与当前目录移出 `sys.path`，所以每个脚本
  顶部有两行 `sys.path.insert`：一行找 `bench/`（`from paths import …`、`from fixtures import …`），
  一行找自身目录（同目录的兄弟模块）。新增或移动脚本时把这两行带上，移动后跑
  `python3 -I -m py_compile bench/*.py bench/*/*.py`，并确认文档里没有旧路径。
- 夹具只有 `bench/fixtures.py` 一处。评测脚本 `from fixtures import …`，不解析别的脚本的源码取常量。
- 路径只从 `bench/paths.py` 取：`REPO`、`BENCH`、`BUILD`、`EVIDENCE`、`MODELS`、`evidence(name)`、
  `tool_cache(name)`。`tool_cache` 读的是 film 工具链自己的模型缓存，`ETHOS_TOOL_CACHE` 可覆盖；脚本里
  不写死本机绝对路径。
- 调 Ollama 的脚本在 `options` 里设 `num_ctx`，按最长提示定，不用模型默认值。报内存读运行时数字
  （`ps -o rss`、`ollama ps`），不拿模型文件大小代替。

## 证据与报告

- 报告里的每个数字都要能落到 `build/evidence/` 下的某个文件；同一组对照必须同票背靠背，跨批次数字不作比较。
- 评测脚本写出证据前先做边界断言：空真值、零正例、除零、NaN 一律不让写出，并在 `start` 事件里计数。
  `--limit` 小样本不等于覆盖边界。
- 选型记录按消费者写：每个在用模型写明本机谁钉着它、钉的哪个版本、由谁升级；说「装了没测」之前先查有没有
  消费者已经在跑它。
- 同一设置的数字两次运行差得离谱时，先比对两次的输入（哈希或修改时间）再谈模型稳定性。

## 主机准入

重活按 ETHOS 主机准入跑：一张票一个命令，入场前读 swap 与压力，排队后立刻读队列文件签 START，跑完签 DONE。
排票命令、兜底路径与三个时刻的读法在 `docs/running.md` 第三节；这里不重复。

## 权重

下载钉 revision；下载或替换后在同一提交里更新 `docs/models.md` 的对应记录块，并跑一遍它的核对命令。

## 写作与检查

- 代码、注释与 CLI 输出用英文；`docs/` 面向读者用中文，按信、达、雅写。文档的职责与读法见 `docs/README.md`。
- 文档改完跑 `prettier --check --prose-wrap preserve docs`（3.10.2，Homebrew），提交前必须通过。仓库没有
  pre-commit 配置，这道检查由提交者自己跑；表内加列后先让 Prettier 重排再读一遍，别手对齐。
- 关于第三方工具行为的结论，先读它自己的源码或配置一次再写；从结果反推容易猜错。
- 写进本文件的命令，先在本仓库跑一次无副作用的路径（拒绝、`--help`、空跑）再写。
