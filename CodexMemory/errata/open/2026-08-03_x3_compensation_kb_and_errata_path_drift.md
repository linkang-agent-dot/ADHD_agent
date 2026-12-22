# X3 补偿调查开工路径漂移与 Errata README 重复误址

- 日期：2026-08-03
- 任务：调查 2026-07-30 X3 拼图活动误上线玩家，并准备补偿邮件
- 现象：按会话 AGENTS 文本读取 `.Codex\projects\...\memory` 四份知识库失败；随后又误读 `errata\open\README.md` 失败。
- 根因：本机共享知识库实际仍在 `.claude\projects\...\memory`；Errata 说明位于 `errata\README.md`，此前已有同类记录但本轮未先检索复用。
- 处理：通过实际目录与 `rg --files` 定位正确路径；后续读取共享 KB 先验证根目录存在，Errata 模板固定读取根目录 README。
- 状态：open

- 再犯（由 2026-08-04_wait_api_and_codex_memory_path.md 合并，2026-08-11）

- 再犯（由 2026-08-05_price_ladder_patch_context_and_errata_path.md 合并，2026-08-11）

- 再犯（由 2026-08-05_shared_memory_path_drift.md 合并，2026-08-11）

- 再犯（由 2026-08-06_bugcheck_repeated_memory_and_errata_path_drift.md 合并，2026-08-11）

- 再犯（由 2026-08-06_x3_client_ui_workflow_memory_path_stale.md 合并，2026-08-11）

- 再犯（由 2026-08-06_x3_ui_workflow_memory_path_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-07_codex_kb_path_case_and_errata_readme.md 合并，2026-08-11）

- 再犯（由 2026-08-07_errata_readme_path_mismatch.md 合并，2026-08-11）

- 再犯（由 2026-08-07_skin_kb_path_and_search_fallback.md 合并，2026-08-11）

- 再犯（由 2026-08-07_x3_client_ui_workflow_memory_path_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-07_x3_client_workflow_memory_path_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-07_x3_kb_path_codex_alias_missing.md 合并，2026-08-11）

- 再犯（由 2026-08-07_x3_ui_memory_path_and_huge_html_read.md 合并，2026-08-11）

- 再犯（由 2026-08-10_grfal_tool_info_and_errata_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_hero_quality_kb_and_errata_path_drift.md 合并，2026-08-11）

- 再犯（由 2026-08-10_media_worker_grfal_tool_info_and_errata_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_memory_path_alias_mismatch.md 合并，2026-08-11）

- 再犯（由 2026-08-10_repeated_x3_memory_and_errata_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_session_kb_and_reskin_archive_path_drift.md 合并，2026-08-11）

- 再犯（由 2026-08-10_shared_memory_and_errata_path_recurrence.md 合并，2026-08-11）

- 再犯（由 2026-08-10_x3_memory_codex_path_missing_again.md 合并，2026-08-11）

- 再犯（由 2026-08-10_x3_project_repo_memory_path_drift_video.md 合并，2026-08-11）

- 再犯（由 2026-08-11_codex_kb_route_case_and_root_drift.md 合并，2026-08-11）

- 再犯（由 2026-08-11_codex_memory_path_and_powershell_filter_error.md 合并，2026-08-11）

- 再犯 2026-11-04：rg查x3-config-review时把不存在的.agents镜像根与真实.claude根一起传入，返回os error 2
