# 从gdconfig根目录运行ExportTable出现exit0假成功

- 日期：2026-08-11
- 现象：ExportTable.py输出InputPath C:\tsv并提示源文件夹不存在后exit0，实际未执行导表。
- 根因：脚本按当前工作目录的层级推导仓库根，调用cwd错误；不能只看exit code。
- 处理：读取脚本路径推导逻辑，切到Tools/table_exporter约定目录重跑；验证日志必须指向C:\x3\gdconfig\tsv且真实处理表。
- 状态：open

- 再犯 2026-08-14：脚本 exit 0 但 InputPath 指向 worktrees\\tsv 且源文件夹不存在

- 再犯 2026-08-17：ExportTable.py exit0但InputPath解析成C:\Users\linkang\.config\superpowers\worktrees\tsv，源目录不存在后直接退出。

- 再犯 2026-08-18：从全局深层worktree运行ExportTable.py时InputPath误算为worktrees\\tsv，目录不存在却exit 0形成假绿灯。

- 再犯 2026-08-18：从 gdconfig 仓根执行 ExportTable.py，脚本把 ../../tsv 解析到 worktrees 根并提示源文件夹不存在，却 exit 0

- 再犯 2026-08-19：在全局嵌套worktree根目录运行python Tools/table_exporter/ExportTable.py，InputPath误解析到worktrees/tsv，目录不存在却exit0
