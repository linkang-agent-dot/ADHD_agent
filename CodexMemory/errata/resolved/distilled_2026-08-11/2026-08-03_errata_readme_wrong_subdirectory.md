# Errata README 路径误写到 open 子目录

- 日期：2026-08-03
- 任务：记录 10 月万圣节美需用户纠错
- 现象：读取 `C:\ADHD_agent\CodexMemory\errata\open\README.md` 失败。
- 根因：误以为模板说明位于 `open` 子目录，实际文件位于 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 处理：用 `rg --files` 定位后读取正确路径；后续固定从 errata 根目录读取说明。
- 复发：2026-08-06 在记录 Chrome headless 截图错误时再次误读 `errata\\open\\README.md`；已再次确认唯一说明文件在 `errata\\README.md`，后续不得靠目录习惯猜测。
- 复发：2026-08-07 继续纪念卡系统开工时又误读 `errata\\open\\README.md`；已用 `rg --files` 重新定位根目录 README。以后模板路径固定使用 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 复发：2026-08-07 media-worker 收工记录工具错误时再次误读 `errata\\open\\README.md`；随后改读根目录 README。固定路径仍为 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 复发：2026-08-07 本次 GM 下发开工时再次误读 `errata\\open\\README.md`；已改读根目录 README。后续不得再拼接 `open\\README.md`。
- 复发：2026-08-07 media-worker 清理中间视频时再次误读 `errata\\open\\README.md`；已改读根目录 README。后续固定直接读取 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 复发：2026-08-10 更新 UI-05 验收看板时再次误读 `errata\\open\\README.md`；已立即改读根目录 README。固定路径不变。
- 复发：2026-08-10 修正 UI-07 时再次误读 `errata\\open\\README.md`；已改读根目录 README，并再次确认唯一模板路径为 `C:\\ADHD_agent\\CodexMemory\\errata\\README.md`。
- 状态：open

- 再犯（由 2026-08-03_x3_festival_doc_kb_path_drift_repeat.md 合并，2026-08-11）

- 再犯（由 2026-08-06_gdconfig_checkout_hook_timeout_and_errata_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-06_x3_memory_and_errata_readme_path_drift.md 合并，2026-08-11）

- 再犯（由 2026-08-07_errata_readme_path.md 合并，2026-08-11）

- 再犯（由 2026-08-10_errata_readme_repeated_wrong_subdirectory.md 合并，2026-08-11）

- 再犯（由 2026-08-10_liuliu_review_html_stale_codex_memory_and_errata_readme_paths.md 合并，2026-08-11）

- 再犯（由 2026-08-10_local_file_browser_block_and_errata_readme_path.md 合并，2026-08-11）
