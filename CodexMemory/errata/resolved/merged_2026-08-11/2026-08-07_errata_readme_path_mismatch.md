# 错误仓库 README 路径与说明不一致

- 日期：2026-08-07
- 任务：按用户纠错即时写入 Codex errata。
- 现象：按“同目录 README.md”读取 `errata/open/README.md` 报路径不存在。
- 根因：实际格式说明位于 `errata/README.md`，不在 `errata/open/`。
- 处理：通过递归只读检索定位实际 README；后续固定先读 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 状态：open
