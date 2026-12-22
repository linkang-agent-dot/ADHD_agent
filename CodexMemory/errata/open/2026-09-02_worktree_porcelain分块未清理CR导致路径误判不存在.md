# worktree porcelain分块未清理CR导致路径误判不存在

- 日期：2026-09-02
- 现象：汇总脚本生成51行但所有C盘路径尾随CR，HEAD解析为空且Test-Path误判MISSING
- 根因：使用带捕获组的换行正则分块，并未对porcelain字段Trim，Windows CR残留进入路径
- 处理：改用非捕获分隔并对path/head/branch字段Trim，重新生成后再使用结果
- 状态：已修正
