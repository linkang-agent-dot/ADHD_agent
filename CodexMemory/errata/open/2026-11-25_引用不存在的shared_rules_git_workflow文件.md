# 引用不存在的shared-rules git-workflow文件

- 日期：2026-11-25
- 现象：等待提交hook时按惯例猜git-workflow.md查询报路径不存在
- 根因：未从已存在的.agents索引列出文件
- 处理：移除该不必要查询，只追本轮commit实际hook进程和日志，后续用rg files验证路径
- 状态：已修正
