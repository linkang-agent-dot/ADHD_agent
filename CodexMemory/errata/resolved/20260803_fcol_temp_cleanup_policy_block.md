# FCOL第三方临时资料清理命令被策略拦截
- 日期：2026-08-03
- 任务：完成国服官网分析后清理本次误抓的第三方网页临时目录。
- 现象：对已校验的 `C:\ADHD_agent\_tmp_scripts\fcol_ev_20260803` 执行 PowerShell `Remove-Item -Recurse -Force` 时被工具策略拒绝，命令未执行。
- 处理：不再尝试绕过策略；该目录内容未用于结论，后续按允许的清理方式处理。
- 状态：open

---
## 复核结论（2026-08-03，Claude 批量分诊）
- 非坑:删除被策略拦截=删中间产物需确认的规矩在生效,预期行为
- 状态：resolved

- 再犯 2026-08-13：复制最终HTML到临时目录做自包含检查时，命令包含 Remove-Item -Recurse -Force，被策略拒绝。

- 再犯 2026-08-20：对已审计 worktree 残留使用数组循环 Remove-Item -Recurse -Force，被执行策略拒绝，未执行删除

- 再犯 2026-11-22：Get-Item -LiteralPath C:/ADHD_agent/.git报找不到，但objects和Get-ChildItem能读
