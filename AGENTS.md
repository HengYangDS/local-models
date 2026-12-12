# 本仓库的约定

- `build/` 是生成区，永远不提交：权重、评测产物、一次性脚本都在里面。需要长期保留的结论写进 `docs/`，原始输出留在 `build/evidence/` 里靠引用指向。
- 路径只从 `bench/paths.py` 取（`REPO`、`BENCH`、`BUILD`、`EVIDENCE`、`MODELS`、`evidence(name)`），脚本里不写死本机绝对路径。
- 权重下载钉 revision，下载或替换后在同一提交里更新 `docs/models.md` 的对应记录块，并跑一遍它的核对命令。
- 报告里的每个数字都要能落到 `build/evidence/` 下的某个文件；同一组对照必须同票背靠背，跨批次数字不作比较。
- 重活按 ETHOS 主机准入跑：一张票一个命令，入场前读 swap 与压力，START/DONE 报 keeper。
- 代码、注释与 CLI 输出用英文；`docs/` 面向读者用中文，按 信、达、雅 写。
- 评测脚本写出证据前先做边界断言：空真值、零正例、除零、NaN 一律不让写出，并在 `start` 事件里计数。冒烟样本要么刻意包含边界题，要么先有断言；`--limit` 小样本不等于覆盖边界（12-12 T2Reranking 4/150 无正例，`--limit 5` 恰好躲开）。
- 选型记录按消费者写：每个在用模型写明本机谁钉着它、钉的哪个版本、由谁升级；说「装了没测」之前先查有没有消费者已经在跑它（12-12 发现 semble 每次检索都用 blink-code，覆盖文档却把它记为未测）。
- 排票走 `~/.local/libexec/agent/queue-ticket.py`（链到 notes 仓库 `libexec/`）：它查规则 2、4、9，按 `ETHOS_ACTOR` 给票打持有者，排队后从队列文件认出 `since`，结束记 `RELEASED`；START/DONE 的队列时刻只从它或队列文件读，不手写。用法 `ETHOS_ACTOR=agent:claude:session:<会话 id> queue-ticket.py --root <repo> --wait <秒> --log <文件> -- <命令…>`。
- 文档改完跑 `prettier --check --prose-wrap preserve docs`（3.10.2，Homebrew），提交前必须通过。仓库没有 pre-commit 配置，这道检查由提交者自己跑；表内加列后先让 Prettier 重排再读一遍，别手对齐。
