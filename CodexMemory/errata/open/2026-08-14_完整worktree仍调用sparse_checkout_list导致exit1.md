# 完整worktree仍调用sparse-checkout list导致exit1

- 日期：2026-08-14
- 现象：memorial runtime worktree 已明确有完整 81621 client 文件，末尾 sparse-checkout list 报 fatal 使整条探测失败
- 根因：把只适用于稀疏 worktree 的诊断混入复合命令，未先查 core.sparseCheckout
- 处理：后续先 git config --worktree --get core.sparseCheckout；完整 worktree 不调用 sparse-checkout list
- 状态：已修正

- 再犯 2026-08-18：git worktree add 命令尚未执行，shell_command 因目标 workdir 不存在直接报目录名称无效

- 再犯 2026-08-19：完整 worktree 检出超时被终止后，继续 sparse 初始化时报对应 worktree 的 index.lock 已存在
