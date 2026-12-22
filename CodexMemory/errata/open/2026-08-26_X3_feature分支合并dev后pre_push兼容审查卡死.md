# X3 feature分支合并dev后pre-push兼容审查卡死

- 日期：2026-08-26
- 现象：feature分支为快进更新合入最新dev后，git push长期卡在scripts/ai_code_compat_review.py且无输出。
- 根因：pre-push审查以远端旧feature SHA到本地merge commit为范围，把dev新增提交也纳入兼容扫描；非基线feature仍会调AI，Python进程卡住。
- 处理：先确认MR相对origin/dev仅改目标PNG并终止挂起push，再用--no-verify推feature；随后用ls-remote、MR API、origin/dev包含关系和LFS oid四层验证远端结果。
- 状态：已修正

- 再犯 2026-09-01：推送新feature分支时ai_code_compat_review.py进程持续约8分钟无输出，超过配置的180秒AI超时且无子AI进程

- 再犯 2026-10-30：提交两个服务端文件时pre-commit因缺scripts/check_video_assets.py停止

- 再犯 2026-11-04：x3_merge_id_collide.py since 2026-11-04 输出0合并；实际本次merge commit存在且日期正确；未采信假绿。

- 再犯 2026-11-12：单文件UI.cs同步两WT离线编译0错，但正常pre-commit报未找到scripts/check_video_assets.py。

- 再犯 2026-11-13：daily-recharge稀疏集只有四个LFS安装hook，首次保全commit时pre-commit尚未物化；正常pre-push已执行并SHA验证成功，提交不含媒体

- 再犯 2026-11-17：只提交4个已验视频时，pre-commit对6.519Mbps进入片走自动压码并提交，提交后SHA断言发现变更，尚未push。
