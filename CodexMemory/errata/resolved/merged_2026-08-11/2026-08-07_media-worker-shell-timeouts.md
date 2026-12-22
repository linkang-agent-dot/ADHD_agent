# media-worker PowerShell 查询超时与错误路径

- 日期：2026-08-07
- 任务：执行 x3-media 任务 `20260807-174643-e2d9`
- 现象：将候选脚本检查与 tasks 全目录文本扫描放在同一条 10 秒命令中导致超时；随后误读 `errata/open/README.md`，实际 README 位于 `errata/README.md`。
- 根因：搜索范围与超时预算不匹配；未先确认 errata 目录结构。
- 处理：拆分命令，仅在必要文件范围内查询；读取正确 README 后按格式记录。
- 状态：open

- 再犯 2026-11-09：worker明确源码清单可读但README仍在补写，主对话一并读取README报不存在。
