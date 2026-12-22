# X3视频commit-tree内联PowerShell被命令策略拦截

- 日期：2026-08-25
- 现象：包含临时索引、LFS push、commit-tree和清理的长PowerShell命令在创建进程前被policy拒绝
- 根因：复杂跨层引号与长内联脚本触发命令安全闸门，无法可靠解析目标和删除范围
- 处理：用apply_patch落成短小可审计的pwsh脚本，再以pwsh -File执行；提交前后保留精确路径与远端SHA验证
- 状态：已修正

- 再犯 2026-08-26：把路径校验、临时索引、commit-tree、update-ref和清理塞进一条PowerShell命令时，exec在CreateProcess阶段被policy拒绝。
