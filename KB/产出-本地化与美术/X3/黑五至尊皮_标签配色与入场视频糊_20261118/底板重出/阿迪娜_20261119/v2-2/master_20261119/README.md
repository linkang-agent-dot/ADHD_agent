# 阿迪娜v2-2改投master（用户11-19新口径）

**本单项已由合集替代，不再合!5904**：15:43用户要求三项同一个master MR，最新唯一[!5905](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5905)@58e11d7d871，合集本地导表exit0。!5904及旧dev!5891已留言合集去向并closed，分支保留。后续只看`KB/产出-数值设计/X3_11月黑五节日/11-19合集_master_20261119/README.md`；以下原单项过程留档。

**本项已提交**：master MR [!5904](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5904)，源提交`fd248fe23c8d8babb8c9f1aba8ff4bac0e066e89`，API回读opened/mergeable、无冲突，diff仅1张PNG；交用户或zhangli合。`ls-remote`远端源分支SHA=本地，`origin/源分支..HEAD`为空，不能将源分支已推称master已合。官方merge-tree亦无冲突。

旧dev [!5891](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5891) 已留言“按用户11-19口径改投master，见!5904”，并已close；回读state=closed、merged_at为空，源分支仍存在，未删除。回执=`master_mr_receipt.json`/`master_mr_diffs.json`/`dev_redirect_note.json`/`dev_after.json`。

本轮只处理阿迪娜这一项，回报后结束；拜访105609和W3每日礼包103017的master MR排后续。今天改动统一改投master，dev不再合；不做回滚或直接推主线。

master基线`fe21f355d02bda6dd9b9fb9535389c33c5f582bc`，本人稀疏WT=`D:/X3Worktrees/adina-plate-master-20261119`，分支`feature/adina-supreme-plate-v22-master-20261119`，源提交`fd248fe23c8d8babb8c9f1aba8ff4bac0e066e89`。只改原名PNG，未cherry-pick、未搬df其他改动；落盘SHA256与已验母版严格相同，见`prepare_receipt.json`。meta/GUID `af0828c8acea41ccad32e3cbee2c76a0`保持，198×72 RGBA。

按本次要求，完整官方导表命令：`python -X utf8 -u <本目录>/run_official_export.py`，内部cwd为本WT/gdconfig/Tools/table_exporter，输入本WT/gdconfig/tsv，X3_CLIENT_ROOT指本WT/client；所有输出隔离`D:/X3Export/adina-plate-master-20261119`，日志`export.log`。最终exit0、protoc/localization/MD5签名齐、0错误、358条unused-import警告；WT干净，仅PNG提交，meta/GUID未变。正式机器回执=`verification.json`，不依赖旧df/dev导表结果。本次基线fe21f355d02，期间master前进到977a5d3e046但未修改本PNG/meta；本地实算与GitLab均无冲突。

已验图的对比度5.27/最暗保守3.48、外框和alpha不变量详见父目录README；本次不重新出图，不改变版式或颜色。搬源图/提MR不代表已做Unity实机验收或资源更新；共享Unity未动，master需用户或zhangli合，客户端资源生效另需DLC/资源发布。
