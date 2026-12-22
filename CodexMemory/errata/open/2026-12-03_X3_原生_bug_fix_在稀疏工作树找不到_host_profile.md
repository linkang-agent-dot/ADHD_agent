# X3 原生 bug-fix 在稀疏工作树找不到 host_profile

- 日期：2026-12-03
- 现象：WORKTREE 仅检出 bug-fix 时 run.py start 报 No module named host_profile
- 根因：run.py 的主机选择导入同仓 simple-harness/scripts 模块
- 处理：从主仓运行同版本 run.py，明确传入目标工作树，或在 sparse-checkout 加入 simple-harness
- 状态：已修正
