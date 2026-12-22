# 黑五11-19合集→master：唯一有效master交付入口

**唯一master合集：[!5905](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5905) 已由外部合入master**，merge commit=`9a7e10280f9f9022ed5624e550fa06d090458ad2`；源分支`fix/bf-bundle-master-20261119`，已验源commit=`58e11d7d8715820ed37f9fa69d557a277ad4cec2`。本轮重新API读取、fetch后确认master HEAD=9a7e10280f9，源提交为祖先；8个目标文件加PNG.meta与已导表验证源提交逐字节完全一致（git diff --quiet exit0）。合后回执=`post_merge_verification.json`。本窗口没有执行merge/热更/DLC，合入不等于线上已生效。原创建回执中的opened状态为历史。

被替代MR均已留言指向!5905并关闭：旧master!5904、dev!5891/!5894/!5901，API回读全部closed、未合，四个源分支全部仍存在。旧!5891此前已关闭，本次补了合集新去向。回执=`retired_mrs.json`、`redirect_note_*.json`。W3 df!5900独立保留，已由外部于15:45:53合入fcccf1a7872883ff388c3e57d8c1086ad17d4259，本窗口只读核实，未合/未关它。

用户最新15:43要求三项合成一个master MR，取代此前单项master!5904及逐项方案。需求源与完整边界见`需求与交接.md`；旧W3 A/B已撤回，正式25/125不再等定数。W3 df!5900独立保留，API现查已于15:45:53合入，未由本窗口合并或关闭。

本人稀疏WT=`D:/X3Worktrees/bf-bundle-master-20261119`，分支`fix/bf-bundle-master-20261119`，master基线977a5d3e0467945a7cd3747fda7c08a9260cce72；合集commit58e11d7d8715820ed37f9fa69d557a277ad4cec2。仅7TSV+1PNG、23增15删。三项对应：阿迪娜df e72133eba54；拜访df!5893/f0414c9c337（行源6ce6c2748d6）；W3 df!5900（行源242bbea2508）。

两份配置改动先官方baseline_check零冲突，再官方row_sync搬行，均逐字节零不一致；PNG按`git checkout e72133 -- <PNG>`检出。`prepare_verification.json`/`verification.json`核实目标行与上述批准源一致，旧组、其他行、全部其他Text别名每次出现值不变；PNG SHA256与已验母版一致、GUID不变。脚本=`verify_bundle.py`。

本合集完整官方ExportTable已exit0，cwd为本WT/gdconfig/Tools/table_exporter，命令`python -X utf8 -u <本目录>/run_official_export.py`；输入本WT/gdconfig/tsv，X3_CLIENT_ROOT本WT/client，全部输出隔离`D:/X3Export/bf-bundle-master-20261119`，日志`export.log`。最终签名/警告计数见verification回执，未复用旧单项导表结果。

本合集新鲜完整导表exit0、protoc/localization/MD5三签名齐，0错误、358条unused-import警告；`verification.json`及`task-checker-report.json`已归档。独立技术核实源逐字节、PNG/LFS/meta、全部文本别名均一致；严格旧清单6/9、blockers4（三条未过规则+cannot_verify汇总），原因为P2工具域与X3冲突、seq从1与官方组内连续冲突、全服人数N未知，不把它们隐瞒或写成已发现真实配置错误。总奖励标定敞口为6686.6×拜访满领奖人数+87400×W3满购人数钻；实际人数未核。pre-push两类i18n存量软告警、硬阻塞0，未跳hook。

完整发布回执=`master_mr_receipt.json`/`mr_diffs.json`，官方merge-tree实算无冲突。未直推master/合并/热更/DLC/操作共享Unity；配置需W3提单前合入、11-30前热更，图片需资源发布，未声明实机或线上完成。按本轮要求，唯一合集已提交且旧MR去向处理完毕，回报后结束。

Tag2300%按明确要求继承，采购锚单包6.006x/满购7.006x的差异保留披露，不称实证ROI。独立配置清单既知规则冲突及全服人数N未知另列，不能由此把正确配置改成旧规则要求，也不冒称清单全绿。
