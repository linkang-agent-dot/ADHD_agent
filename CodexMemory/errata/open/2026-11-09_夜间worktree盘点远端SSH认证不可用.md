# 夜间worktree盘点远端SSH认证不可用

- 日期：2026-11-09
- 现象：2026-11-09清理中git fetch origin返回Permission denied (publickey)
- 根因：本轮无人值守进程未取得远端SSH公钥认证，无法把远端状态当作已验证
- 处理：保留全部无法核验远端的候选，记录fetch与ls-remote原始退出码，不清理不绕过验证
- 状态：已修正
