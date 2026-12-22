# GUI finish requires a path to SHA mapping

- 日期：2026-12-09
- 现象：GUI inspect passed, but finish rejected a list of path and SHA records for targets.
- 根因：Inspection targets is a list of path strings; final manifest targets and tested_targets are dictionaries mapping path to SHA256.
- 处理：Reuse the prior completed manifest schema; use mappings on finish and retain list form in inspection.
- 状态：已修正

- 再犯 2026-12-10：inspect 导出前，内联取证命令因同时读 UI .cs 和写 JSON 被拦；导出后 targets list 被检查拒绝
