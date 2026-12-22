# Errata 模板 README 路径判断错误

- 日期：2026-08-06
- 任务：记录至尊徽记 UI 纠错
- 现象：首次尝试读取 `errata/open/README.md` 报路径不存在，实际模板位于 `errata/README.md`。
- 根因：把“记录写入 open 子目录”误推为“README 也位于 open 子目录”，未先定位文件。
- 处理：使用 `rg --files C:\\ADHD_agent\\CodexMemory\\errata` 定位并读取实际 README；后续固定读取 `C:\\ADHD_agent\\CodexMemory\\errata\\README.md`。
- 状态：resolved。

- 再犯（由 2026-08-06_remote_only_branch_and_errata_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-07_media-worker-shell-timeouts.md 合并，2026-08-11）

- 再犯（由 2026-08-07_media-worker_optional-reference-read.md 合并，2026-08-11）

- 再犯（由 2026-08-07_media_worker_powershell_secret_interpolation_block.md 合并，2026-08-11）

- 再犯（由 2026-08-07_x3_search_scope_and_errata_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_disk_cleanup_tool_probe_and_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_errata_readme_path_assumption.md 合并，2026-08-11）

- 再犯（由 2026-08-10_errata_readme_path_repeated.md 合并，2026-08-11）

- 再犯（由 2026-08-10_gantt_preview_browser_file_url_block_recurred.md 合并，2026-08-11）

- 再犯（由 2026-08-10_powershell_inline_node_quote_collision.md 合并，2026-08-11）

- 再犯（由 2026-08-10_visualization_headless_chrome_path_and_errata_readme.md 合并，2026-08-11）

- 再犯（由 2026-08-11_media_worker_grfal_tool_help_recurrence.md 合并，2026-08-11）
