# task-checker只读TSV扫描命中foreach管道硬拦截

- 日期：2026-08-31
- 现象：在foreach循环内用Where-Object管道选目标行，被PreToolUse ps-foreach-pipe规则拦截，检查未执行
- 根因：未按LESSONS要求先收集再管道，且可直接用嵌套循环避免管道
- 处理：改为纯foreach遍历行，命中ID即break，不在foreach语句块内接管道
- 状态：已修正
