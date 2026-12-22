# 黑五之约105609：8/1已合df，master合集!5905待合

**15:43最新：已入唯一master合集[!5905](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5905)@58e11d7d871**，新master WT完整导表exit0，源行与df逐字节相同。dev!5894已留言合集去向并close，源分支保留，不合dev。df!5893已合事实不变。最新唯一入口=`../11-19合集_master_20261119/README.md`，用户或zhangli合master、11-30前配置热更；下面双MR初始记录为历史。

- df：[!5893](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5893)，已于15:12:45合并，merge commit=`f0414c9c337251954935fc2a2064f15261f83c57`；源提交`6ce6c2748d6e18bf359a85f6a2ce87ea2e345367`（含主改动74a86c012f4及备注修正）。本窗口未执行合并。
- dev：[!5894](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5894)，功能分支→dev，提交`6e5cb287328555e78b6ac1295c1559a5084b51d8`。

最新API回读：df!5893=merged，dev!5894=opened/mergeable/has_conflicts=false，dev仍交用户合。状态回执=`mr_status_latest.json`；fetch后已反查远端df：Reward10560901/02分别3791001×8/×1，157~160与5610新指针正确。源分支PUSH-VERIFY和ls-remote证据保留，两个WT保留。本地完整导表结论对应源提交，未执行热更，不代表已线上生效。原始创建回执=`df_mr_receipt.json`/`dev_mr_receipt.json`及对应diff（当时均opened）。

用户已选阶段每档8枚星璃老虎机币3791001、每张邀请函1枚；四档全领且7天每日5次=67枚，主力付费包采购锚约$13.3732。原先6/1是已否决备选，数值推导保存在`数值草案_待用户定数.md`，不得按旧标题理解为尚未定数。

目标链：AO105609 → ActvVisitPack5610 → StageReward10 → ActvVisitPackReward157~160 → 新Reward10560901（3791001×8）；5610.InvationReward → 新Reward10560902（3791001×1）。旧组2097/2098及其行16151087/16151088原样保留，便于隔离和以后换皮。阶段组10仅5610使用。

先跑git grep 2097/2098，四分支证据在`*_2097_2098_grep.txt`/`config_precheck.json`。df/dev中其他命中为RankID、行号、升级数值等；ActvUnionRechargeBargain的PersonalRankId/UnionRankId及AO150301.RankID均引用Rank，不是Reward共享引用。源Reward的seq和RewardID必须区分：seq2097/2098属于另一个组9764，绝不修改它们。本次新seq与RewardID均用10560901/10560902，已核相关分支空闲。

本人稀疏WT：`D:/X3Worktrees/visit105609-df-20261119`与`D:/X3Worktrees/visit105609-dev-20261119`。df原始基线e72133eba54；dev原始基线ceb1d8f9573。只改三张TSV，预期总7+/5-。dev通过官方`x3_row_sync_branch.py`逐字节搬行，不cherry-pick、不整表覆盖。

完整官方导表：`python -X utf8 -u <本目录>/run_official_export.py df|dev`，内部cwd各WT的`gdconfig/Tools/table_exporter`，输入各WT的`gdconfig/tsv`，X3_CLIENT_ROOT显式指各WT/client；全部输出隔离到`D:/X3Export/visit105609-df|dev-20261119`。最终备注修正后两支均重导exit0，protoc/localization/MD5三签名齐，0错误，各358条unused-import警告；日志各输出目录`export.log`。最终7行逐字段及两支一致性核验通过，旧Reward行未变。正式回执=`config_verification.json`，工具=`verify_config.py`，具体改动=`config_change_manifest.json`。

独立配置验收=`config-task-checker-report.json`：实际技术通过，严格清单6/9、blockers3，不能宣称全绿。两个属旧规则冲突（seq从1与官方组内连续规则冲突；强制P2 QA工具与X3 TSV真源冲突），一个为全服实际人数N未知。人均已精算67币/$13.3732，全服满领奖上限只能写67×N币/$13.3732×N；没有已核全服总量或每玩家等值补偿的结论。建议leader按官方X3技术证据审核本次MR、另修旧清单条款，可调；本次没有改验收规则来放行。pre-push还报告2项i18n软告警、硬阻塞0，未改Text表，未绕过hook。

生效：df及dev MR均待人工合并；**配置热更须在2026-11-30活动开启前完成**。本次不执行热更、不碰共享Unity、不排jolt/Jenkins，未更改皮肤/门头礼包本体、邀请函每日5张或活动排期。
