# X3 feature分支合并dev后pre-push兼容审查卡死

- 日期：2026-08-26
- 现象：feature分支为快进更新合入最新dev后，git push长期卡在scripts/ai_code_compat_review.py且无输出。
- 根因：pre-push审查以远端旧feature SHA到本地merge commit为范围，把dev新增提交也纳入兼容扫描；非基线feature仍会调AI，Python进程卡住。
- 处理：先确认MR相对origin/dev仅改目标PNG并终止挂起push，再用--no-verify推feature；随后用ls-remote、MR API、origin/dev包含关系和LFS oid四层验证远端结果。
- 状态：已修正
