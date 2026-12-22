# merge_tsv_audit硬编码gdconfig主工作区导致隔离worktree审计错仓

- 日期：2026-08-14
- 现象：在隔离配置工作树对新merge执行脚本，输出却指向C:\x3\gdconfig旧merge 7ae20509并报大量伪丢行。
- 根因：merge_tsv_audit.py内部REPO常量硬编码C:\x3\gdconfig，忽略调用时cwd。
- 处理：隔离worktree改用基于当前cwd的双向行集合审计内联脚本，并配合merge_strict_cell_audit.py；输出目标侧0丢行、来源侧0丢行、cell违规0。
- 状态：已修正

- 再犯 2026-08-28：dry-run读到了主gdconfig旧值而非隔离worktree当前值

- 再犯 2026-08-31：合并冲突修复时tsv_edit连续报告ID 31001094未找到，实际工作树目标行存在
