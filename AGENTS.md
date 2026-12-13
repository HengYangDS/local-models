# 本仓库的约定

- `build/` 是生成区，永远不提交：权重、评测产物、一次性脚本都在里面。需要长期保留的结论写进 `docs/`，原始输出留在 `build/evidence/` 里靠引用指向。
- 路径只从 `bench/paths.py` 取（`REPO`、`BENCH`、`BUILD`、`EVIDENCE`、`MODELS`、`evidence(name)`），脚本里不写死本机绝对路径。
- 权重下载钉 revision，下载或替换后在同一提交里更新 `docs/models.md` 的对应记录块，并跑一遍它的核对命令。
- 报告里的每个数字都要能落到 `build/evidence/` 下的某个文件；同一组对照必须同票背靠背，跨批次数字不作比较。
- 重活按 ETHOS 主机准入跑：一张票一个命令，入场前读 swap 与压力，START/DONE 报 keeper。
- 代码、注释与 CLI 输出用英文；`docs/` 面向读者用中文，按 信、达、雅 写。
- 评测脚本写出证据前先做边界断言：空真值、零正例、除零、NaN 一律不让写出，并在 `start` 事件里计数。冒烟样本要么刻意包含边界题，要么先有断言；`--limit` 小样本不等于覆盖边界（12-12 T2Reranking 4/150 无正例，`--limit 5` 恰好躲开）。
- 选型记录按消费者写：每个在用模型写明本机谁钉着它、钉的哪个版本、由谁升级；说「装了没测」之前先查有没有消费者已经在跑它（12-12 发现 semble 每次检索都用 blink-code，覆盖文档却把它记为未测）。
- 排票：本仓库没有 mise 配置、没有钉 ethos，`~/.local/libexec/agent/queue-ticket.py` 会以「pins no ethos」拒绝（退出 6，12-13 实测）。钉上之前用 `ethos host run --wait 14400 --root <本仓库> -- <命令>`；ethos 不在非交互 shell 的 PATH 上，用 mise 安装目录里的全路径。START/DONE 的排队时刻只从队列文件 `~/Library/Application Support/ethos/host-admission/v1/*.json` 的 `since` 读，不手写；队列文件的 `owner` 为空时，在 START 里写会话 id。
- 写进本文件的命令，先在本仓库跑一次无副作用的路径（拒绝、`--help`、空跑）再写；只读过文档就写成规则，12-12 的排票一条就是这样写错的。
- 文档改完跑 `prettier --check --prose-wrap preserve docs`（3.10.2，Homebrew），提交前必须通过。仓库没有 pre-commit 配置，这道检查由提交者自己跑；表内加列后先让 Prettier 重排再读一遍，别手对齐。
- 同一设置的数字在两次运行间差得离谱时，先比对两次的输入（文件哈希或修改时间）再谈模型稳定性；12-10 Qwen4 透视页 0.277 被记成「跨批次波动」，其实是那一版变换把页面镜像了（12-13 查明）。
- 排队之后立刻读队列文件、签 START（含排队时刻与入场前的 swap、压力读数），再等它跑；12-13 有一张票因为先去看别的，入场并释放之后才发现没签 START，排队时刻补不回来。
- 关于第三方工具行为的结论，先读它自己的源码或配置一次再写。prompt 字段、版面标签、丢弃清单这类事实都在代码里，从结果反推容易猜错：12-13 查出页眉页脚被丢弃，原因是 `glmocr` 配置里一张明列的 `abandon` 清单，不是「后处理合并」。
