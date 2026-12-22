# 完整worktree仍调用sparse-checkout list导致exit1

- 日期：2026-08-14
- 现象：memorial runtime worktree 已明确有完整 81621 client 文件，末尾 sparse-checkout list 报 fatal 使整条探测失败
- 根因：把只适用于稀疏 worktree 的诊断混入复合命令，未先查 core.sparseCheckout
- 处理：后续先 git config --worktree --get core.sparseCheckout；完整 worktree 不调用 sparse-checkout list
- 状态：已修正

- 再犯 2026-08-18：git worktree add 命令尚未执行，shell_command 因目标 workdir 不存在直接报目录名称无效

- 再犯 2026-08-19：完整 worktree 检出超时被终止后，继续 sparse 初始化时报对应 worktree 的 index.lock 已存在

- 再犯 2026-08-28：尝试sparse-checkout add单个文件，在cone模式下报目标不是目录。

- 再犯 2026-08-31：新worktree检出96954文件时工具提前结束，工作树出现大批暂存删除和未跟踪文件

- 再犯 2026-10-30：隔离WT仅稀疏含Actv脚本，沿已知仓路径读取Mecha源码失败。

- 再犯 2026-11-02：搜索code_tid脚本时把client/scripts作为搜索根，但该目录在隔离checkout不存在。

- 再犯 2026-11-20：读取runtime/prepare_runtime_handoff.py但该脚本未复制到该目录，批次exit1
