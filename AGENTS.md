# 本仓库的约定

- `build/` 是生成区，永远不提交：权重、评测产物、一次性脚本都在里面。需要长期保留的结论写进 `docs/`，原始输出留在 `build/evidence/` 里靠引用指向。
- 路径只从 `bench/paths.py` 取（`REPO`、`BENCH`、`BUILD`、`EVIDENCE`、`MODELS`、`evidence(name)`），脚本里不写死本机绝对路径。
- 权重下载钉 revision，下载或替换后在同一提交里更新 `docs/models.md` 的对应记录块，并跑一遍它的核对命令。
- 报告里的每个数字都要能落到 `build/evidence/` 下的某个文件；同一组对照必须同票背靠背，跨批次数字不作比较。
- 重活按 ETHOS 主机准入跑：一张票一个命令，入场前读 swap 与压力，START/DONE 报 keeper。
- 代码、注释与 CLI 输出用英文；`docs/` 面向读者用中文，按 信、达、雅 写。
