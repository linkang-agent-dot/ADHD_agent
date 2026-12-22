# Sparse worktree hook dependency absent

- 日期：2026-12-02
- 现象：Normal commit reported scripts/check_video_assets.py missing.
- 根因：Cone sparse checkout omitted root scripts directory although .githooks were present.
- 处理：Hydrate the small tracked scripts directory in the intended worktree and rerun the normal hooks, without skipping them.
- 状态：已修正

- 再犯 2026-12-03：只检出业务文件与 .githooks 的工作树提交被拦，报未找到 scripts/check_video_assets.py
