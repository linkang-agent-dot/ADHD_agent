# git update-index --really-refresh 路径参数仍扫描整仓

- 日期：2026-08-26
- 现象：想只刷新 UIHeroName 状态，命令却列出整个脏仓的 needs update 并 exit 1
- 根因：update-index --really-refresh 的 refresh 行为面向整个索引，不适合脏仓单文件状态清理
- 处理：先用 git hash-object --path 证明过滤后 blob 与 HEAD 相同，再对该单文件 git add；随后核验 cached diff 为空和 status 清洁
- 状态：已修正
