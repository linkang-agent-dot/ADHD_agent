# Errata README 路径再次误判

- 日期：2026-08-10
- 任务：记录提亚马特美术反馈纠错
- 现象：读取了不存在的 `errata/open/README.md`，实际规范位于 `errata/README.md`，命令报错后才通过文件搜索定位。
- 根因：未先复用既有路径教训，机械假设 README 位于 open 子目录。
- 处理：已读取正确 README；后续固定使用 `C:\ADHD_agent\CodexMemory\errata\README.md`，不再猜测子目录路径。
- 状态：open
