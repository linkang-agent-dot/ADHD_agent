# 3733二期与黑五专属阶段奖：唯一入口

目标：在福箱关闭后的二期用可消费道具承接抢购，并让两期累计3/6/10份领取本期收藏奖励。

当前为**已提交WIP草案，未合入，未作运行验收**。MR [!4996](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4996)，commit `99014dc51eb009ff05f29b39e5f79d713c969add`，目标dev_festival_11。

## 直接审阅

- [九档、候选、阶段奖、使用条件与风险对照](二期货架与黑五阶段奖_对照.md)。
- 二期101051/8212，默认罗盘12/250；第一期钥匙25/500不改。低档少4%，两个高价罗盘SKU使每场付费供给300→562，须业务复看。
- 两期3/6/10改领蓝230012/紫230013/橙230016各1；最低有条件售价合计1240钻，原620钻，不代表开箱期望。
- 抢购Lv6、航海Lv7；集卡册需预购106911已开始。运营计划首期11-14～15、二期11-28～29，未操作活动单。

## 验证边界

- 自有稀疏WT：D:/X3Worktrees/bf-flashsale-p2-20261103；base8914a697。
- `C:/Python314/python.exe -X utf8 ExportTable.py`，cwd为该WT/gdconfig/Tools/table_exporter，exit0、0错误；343警告=342未用import+1稀疏WT会所素材跳过。源六SHA=提交blob，见[导表结果](export_result.json)、[原始日志](ExportTable.log)、[导出bytes反查](exported_bytes_verify.json)、[提交与pre-push验证](commit_verify.json)。导表运行于提交前，但逐文件确认提交与导表输入完全一致。
- 独立task-checker17/17通过仅为WIP送审，见[independent_review.json](independent_review.json)及[原始持久回执](独立验收原始回执.md)。
- [四分支占号检查](四分支建号预查.json)为提交前fetch后的快照；最新dev0ad611254de，df11仍8914a697，全部候选号空闲。
- 推送钩子原结论⚠️“未做远端核验”；后续自跑ls-remote与本地SHA一致、origin/branch..branch为空。API回读MR opened/WIP=true、SHA一致、merged_at=null，见[交付回执](delivery_receipt.json)与[API原始回读](MR_readback.json)。
- 通用git diff --check报告TSV尾部空列制表符；这是源表固定列结构，保留不裁。官方pre-push检查exit0，无配置冲突。

## 接管与未决

只提交六张TSV；四个hook安装旁路变动未暂存/未提交，不回退他人现场。没有Unity/bridge/本地服/GM、主仓源码、Jenkins、iGame、部署或合并操作。当前运行验收因版本阻塞#16按用户决定暂停，不能据本稿宣称真实到账、防重、重登或支付通过。Google Sheet同步未做。

接手先审默认投放及箱量；如有调整只在同源分支追加，重新本地导表并核输入SHA。不得去WIP或合入，直到另获明确指令。后续运行环境须由leader交接，继续只走bridge与x3_game_rec.py。

## 文件性质

FINAL（本轮可接管证据）：对照.md、apply_plan.json、四分支建号预查.json、export_result.json、ExportTable.log、exported_bytes_verify.json、independent_review.json、commit_verify.json、delivery_receipt.json、MR_readback.json。业务本身仍是WIP。

工具/决策：build_draft.py只适合干净base首次生成，**已apply后不要重跑**；check_ids.py用于只读四分支占号；verify_exported.py核自有WT导出bytes；run_export.py运行本地官方导表；create_wip_mr.py只创建/回读本分支WIP MR，不合入。数值依据与决策记录见数值依据_候选与阶段箱.json、决策记录_按模块.json。

dry_run_plan.json为生成前快照；老虎机在途候选_非定稿.json仅作为未采用参考，其中Slots__Slots是旧通用栏位表，**不是本期老虎机正式消费配置**，不能据此认定正式老虎机无消费币。
