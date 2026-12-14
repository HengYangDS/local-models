# 本仓库的约定

- `build/` 是生成区，永远不提交：权重、评测产物、一次性脚本都在里面。需要长期保留的结论写进 `docs/`，原始输出留在 `build/evidence/` 里靠引用指向。
- 路径只从 `bench/paths.py` 取（`REPO`、`BENCH`、`BUILD`、`EVIDENCE`、`MODELS`、`evidence(name)`），脚本里不写死本机绝对路径。
- 权重下载钉 revision，下载或替换后在同一提交里更新 `docs/models.md` 的对应记录块，并跑一遍它的核对命令。
- 报告里的每个数字都要能落到 `build/evidence/` 下的某个文件；同一组对照必须同票背靠背，跨批次数字不作比较。
- 重活按 ETHOS 主机准入跑：一张票一个命令，入场前读 swap 与压力，START/DONE 报 keeper。
- 代码、注释与 CLI 输出用英文；`docs/` 面向读者用中文，按 信、达、雅 写。
- 评测脚本写出证据前先做边界断言：空真值、零正例、除零、NaN 一律不让写出，并在 `start` 事件里计数。冒烟样本要么刻意包含边界题，要么先有断言；`--limit` 小样本不等于覆盖边界（12-12 T2Reranking 4/150 无正例，`--limit 5` 恰好躲开）。
- 选型记录按消费者写：每个在用模型写明本机谁钉着它、钉的哪个版本、由谁升级；说「装了没测」之前先查有没有消费者已经在跑它（12-12 发现 semble 每次检索都用 blink-code，覆盖文档却把它记为未测）。
- 排票：本仓库没有 mise 配置、没有钉 ethos。`queue-ticket.py` 现在接受调用者 PATH 上的 `ethos`，不再以「pins no ethos」拒绝（12-13 实测：`--entry-check` 退出 0，打印「own tickets 0 of 2; swap used 3358.31 MB, pressure level 1」）；它要求 `ETHOS_ACTOR`（不设退出 5；取 `CLAUDE_CODE_HOST_SESSION_ID`，带 `local_` 前缀的那个，不是 `CLAUDE_CODE_SESSION_ID`），日志里会记下队列文件与排队、入场、释放时刻，START/DONE 直接读日志。用法：`ETHOS_ACTOR="agent:claude:session:$CLAUDE_CODE_HOST_SESSION_ID" mise x github:HengYangDS/ethos@0.2.0-beta.14 -- python3 -I ~/projects/agentic-workstation-notes/libexec/queue-ticket.py --root <本仓库> --wait <秒> --log <文件> [--precheck '<命令>'] -- <命令>`。12-13 用这条路排了三张票（第 3 页验证、第 3 页保留页眉页脚、第 9 页），日志里 QUEUED、ADMITTED、RELEASED 三行齐全，START/DONE 直接读它。
- 兜底：`queue-ticket.py` 不可用时仍用 `ethos host run --wait 14400 --root <本仓库> -- <命令>`，ethos 用 mise 安装目录里的全路径。这条路 START/DONE 的排队时刻只从队列文件 `~/Library/Application Support/ethos/host-admission/v1/*.json` 的 `since` 读，不手写；队列文件 `owner` 为空时在 START 里写会话 id。这个版本的 `ethos host run` 不打印排队、入场与释放（12-13 实测）：队列文件名第二段是它的 pid，`pgrep -P <pid>` 第一次返回非空就是入场，队列文件消失就是释放。不要用 `pgrep -f <脚本名>` 认子进程，它会匹配到包装进程自己的命令行。
- 写进本文件的命令，先在本仓库跑一次无副作用的路径（拒绝、`--help`、空跑）再写；只读过文档就写成规则，12-12 的排票一条就是这样写错的。
- 文档改完跑 `prettier --check --prose-wrap preserve docs`（3.10.2，Homebrew），提交前必须通过。仓库没有 pre-commit 配置，这道检查由提交者自己跑；表内加列后先让 Prettier 重排再读一遍，别手对齐。
- 同一设置的数字在两次运行间差得离谱时，先比对两次的输入（文件哈希或修改时间）再谈模型稳定性；12-10 Qwen4 透视页 0.277 被记成「跨批次波动」，其实是那一版变换把页面镜像了（12-13 查明）。
- 排队之后立刻读队列文件、签 START（含排队时刻与入场前的 swap、压力读数），再等它跑；12-13 有一张票因为先去看别的，入场并释放之后才发现没签 START，排队时刻补不回来。
- 关于第三方工具行为的结论，先读它自己的源码或配置一次再写。prompt 字段、版面标签、丢弃清单这类事实都在代码里，从结果反推容易猜错：12-13 查出页眉页脚被丢弃，原因是 `glmocr` 配置里一张明列的 `abandon` 清单，不是「后处理合并」。
- 版面与 OCR 的结果要和源页双向点数：既看每个区域落在页面的哪一块，也看页面上每一块（卡片、图注、栏目标题）有没有对应的区域。只查「有没有被合并」会漏掉整块缺失：12-13 第 3 页四栏切分正确，左上一张卡片却一个区域都没有检出。查缺块先看它的候选分数与阈值：那次是 `text` 0.278 与 0.277，默认阈值 0.3，降到 0.25 找回且这一页没有其他变化。这本书的运行脚本统一用 `pipeline.layout.threshold 0.25`（12-13 在第 3、5、9 页逐块量过：只多第 3 页那两块，无丢失、无合并；其他文档未量，仍用默认 0.3）。本书常规运行默认带 `--config keep-margins.yaml`，把页眉页脚作为正文保留（12-13 第 3、5、9 页验过：多出 2 条页眉 2 条页脚，正文逐块不变）；实验脚本按各自对照目的保留原配置。比较两次 OCR 输出前先固定并发：mlx-vlm 服务端默认连续批处理，同批多条序列时 GLM-OCR 会跑成重复循环、顶到 `max_tokens`（12-13 实测，4 路并发 3 条退化成一行重复 28 次）；起服务时加 `--max-num-seqs 1`，同样 4 路全部与单请求逐字相同。`pipeline.max_workers` 只决定同时多少请求在飞，不是保证。判断类别先看页面上的线：列线加行线的网格是表，只有列线的分栏是文字块（12-13 第 5 页有两条列线和五条行线，判 `table` 正确；第 3 页底部只有列线，读成文字块）。`glmocr parse` 的输出经 `bench/reorder_regions.py` 重排后再读：先按水平空隙分区带，带内按左边界分栏，整段 x 区间被另一栏包含的栏并过去，再按（栏, y）排。顺序来自检测模型自己的顺序头，相邻块会排反（12-13 第 9 页两块只差 2 票、两个方向都饱和）；运行脚本在 parse 之后调用重排，失败即退出，不留下未重排的结果。
- 调 Ollama 的脚本在请求的 `options` 里设 `num_ctx`，按最长提示定，不用模型默认值：12-14 `qwen4:35b-a3b` 按默认 262144 加载，模型文件 22 GB，运行时常驻峰值 44.6 GiB，把主机压力推到 2。报内存用 `ps -o rss` 或 `ollama ps` 读运行时数字，不拿模型文件大小代替。
- 模型活的票进场后先读一次 `ollama ps`（12-14 15:02 的票 25870）：有两个模型同驻 GPU 就先等另一个卸载再开跑，不要跑起来看时延逐条恶化。实测同驻时单条时延从 4–5 秒掉到 66 秒，约 14 倍。
