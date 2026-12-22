# Codex Errata

> 🔒 **写入唯一入口（2026-08-11 起）**：`python C:\ADHD_agent\CodexMemory\scripts\errata_add.py --title ... --现象 ... --根因 ... --处理 ...`
> 脚本机械判重：重复经验自动记再犯/REPEAT_LOG，不建新文件；PreToolUse gate（errata_gate.py）会物理拦截绕过脚本的手建文件。下文格式规范仍有效，但由脚本代为落盘。

> 本 README 与规则卡 `LESSONS.md` 都在 **errata 根目录**（`C:\ADHD_agent\CodexMemory\errata\`），不在 open\ 子目录。

写记录前**先查 `LESSONS.md`**：
- **再犯**（规则卡里已有的坑）→ 在 LESSONS.md 对应行「再犯」计数 +1 并附日期，**不新建文件**；
- **新坑** → 在 `open\` 新建记录；同类第 2 次出现时当场提炼一行进 LESSONS.md。

复核确认后，把通用项目知识写入共享 KB，把 Codex 专属经验写入本目录 memory，并将记录移入 `resolved\`。

最低字段：标题、日期、任务、现象、根因、处理、状态（`已修正` / `open`）。
