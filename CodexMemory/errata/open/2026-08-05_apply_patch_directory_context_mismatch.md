# 多文件补丁因目录说明标题上下文不匹配而整体失败

- 日期：2026-08-05
- 任务：X3 节日外显养成线——行军皮肤排期
- 现象：同时新增生成脚本、决策记录并更新 `_目录说明.md` 时，补丁预期的“独立模块产物”标题不存在，导致整个补丁未应用。
- 根因：未先读取现有目录说明的真实标题结构，使用了臆测上下文。
- 处理：确认实际标题为“FINAL / 当前有效”，后续拆分新增文件与索引更新补丁，并使用真实上下文。
- 状态：resolved

- 再犯（由 2026-08-06_interaction_video_patch_context_mismatch.md 合并，2026-08-11）

- 再犯（由 2026-08-07_large_html_patch_context_mismatch.md 合并，2026-08-11）

- 再犯（由 2026-08-10_ui05_board_patch_context_mismatch.md 合并，2026-08-11）

- 再犯（由 2026-08-11_apply_patch_zero_context_append_failed.md 合并，2026-08-11）

- 再犯（由 2026-08-11_i18n_header_patch_context_mismatch.md 合并，2026-08-11）
