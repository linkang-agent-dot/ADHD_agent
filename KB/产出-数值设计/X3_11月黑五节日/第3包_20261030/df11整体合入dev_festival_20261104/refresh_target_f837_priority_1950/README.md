# !5080 最新目标回合（19:50优先单）

给 leader 的重点：最新 df11 与 dev_festival 均已纳入，新鲜导表、审计及离线编译完成；本轮交付头为 `78c7462db5955955b86a2ec529c0da3997478967`，尚未合入。旧 !5055 已关闭，继续 [!5080](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5080)。

## 版本与三方处理

- 来源 ae67b836e7ebcb83242fe025e1bb83565d832ecc 已是祖先，merge日志为Already up to date。
- 后回合目标 f83797ddd7fed9250663a89b59f5a7f701e415bb：真实双父 merge，无冲突。tree20a08c797ddf92139b2022c7be15ae87203b3eba；双父7937ab7a243c788117e16952b79b8c98ebceb5ed、f83797ddd7fed9250663a89b59f5a7f701e415bb。
- 仅三个图集增量，最终blob等目标。见staged_review.json及两份merge日志。
- 白名单100652~100656逐格严格并集，226/221/221/221/221；base、df11、目标及15包208511~208525全保留，重复/缺失0。字段按RechargePointPackWhitelist定位，见whitelist_union_current.json。

## 本轮新鲜证据

| 检查 | 结果 | 证据 |
|---|---|---|
| 全量导表 | exit0，三签名齐，无Exception/Traceback | staged/checks.json、staged/ExportTable.log |
| L1双向/语义/实际目标静态 | 11表零丢行、0意外、静态exit0 | staged/checks.json及各日志 |
| L2/L3/L4/未改行/资源/i18n | 全部exit0，零覆盖/串列/撞号/吞内容/空覆盖 | postcommit_audits.json、各同名log |
| 离线GameMainLogic | 新冻结7426源，exit0/errors0 | offline_compile_receipt.json；D:/X3DF11Priority1950Offline_20261104/result.json |
| 导出protobuf反查 | 190/190关键链、54/54任务分组 | final_bytes_receipt.json、partition_bytes.json |
| DK门禁 | exit0/BLOCKING0，两类继承WARN保留 | DK.log |

FrameworkConfig/Framework依赖源码子树及Packages哈希等父版本，复用已验证D盘冻结依赖，不声明本轮重编；不读写新主仓依赖。全量108表融合与完整协议生成证明见../refresh_82fa_ae67，历史原始非零告警及裁决保留。本轮仅增三图集，不隐藏继承历史。

coronation_1按leader18:00决定保留既存D/P和原片；未被现役配置引用，tableResInfo缺项非本合并引入且无业务影响，清理另案。GUI/Unity运行、服务端编译/重启、付费到账、部署及录屏未在此单验证。未碰共享Unity、主仓工作区、iGame、Jenkins。

## 交付状态

本地检查已完成，远端推送与MR状态见随后生成的ready_for_leader_receipt.json。独立复查见independent_guard.json。等待leader对当前头结论后直接合；不再次询问用户，不squash。


补充保留push原始软警：hook回退全量i18n模式时报29个既存bad_key和11个既存显式引用缺项（两类、硬0）。同远端旧头7937增量dry-run无新增冲突，本轮Text/配置子树未改；完整列表见push_fullmode_i18n_warnings.json，原push日志保留，不把全量原始告警说成0。


## 20:25 !5066三项补核

!5066合并2efc0c74e5e已在当前78c7462祖先链内；本次重新fetch后目标仍f837、来源仍ae67，无需新增合并或改仓库。只读新鲜核验1079项全部通过（dispatch2025_5066_three_checks.json）：

1. 100652~100656白名单仍为226/221/221/221/221，每格均含208511~208525；当前有序并集/去重及父成员保全证明继续有效。
2. AchievePack121原始TSV字段TriggerParameter=108502，导出protobuf字段TriggerParamVals=[108502]；等!5066和目标，未被来源108501覆盖。
3. TXT_Pack_Name_208511~208525及TXT_ActvDigKeys_AchieveTitle共16key×16语，逐值等!5066与目标新值、全部非空，实际i18n bytes一致；简中均为“深渊探宝成就礼包”。未只比较简中或仅查看diff。

本轮无仓库修改，无需重跑相同树导表/编译，不追加无意义提交。GUI/Unity运行未验，仍待leader对当前合并头结论。

独立task-checker补核4/4，0阻断；实际核25份输入哈希及16key×16语256值。见dispatch2025_independent_guard.json。


## 21:10 GKD 必需验证收口（当前头无新增代码）

x3-config-review完整原文清单四片已完成，verify_ledger.py exit0：53活动/536行，原前三列未改，142通过/250不通过/144不适用；这是完整性通过，不是全业务无问题。250中220行明确未核，18历史行缺可确认修复commit证据。台账、原始日志、未核/历史CSV、去重12组问题和业务待裁定项见：
`df11整体合入dev_festival_20261104/refresh_target_f837_priority_1950/配置审查/README.md`（verify_ledger.log / verify_ledger_run.json）。

主要问题移交：20:50回收新规则尚未改；100653~656缺省省卡130195~199（目标本有缺口，严格并集不等于全付费覆盖）；3735三期首包3735001/4/7缺PackTypeInfo且无替代UI；103911任意礼包文案仍漏$4.99；6包中文Desc含内部说明/缺key。皮肤104704隐藏、1047基准互动信物0、跨服131空门槛、备注价、规则共享/排序/兑换依据均列明确影响边界待业务裁定。没有据此扩大本MR修改，不把未实机项当已复现；完整性verify不关闭发布/运行gates。

当前头仍78c7462db595、非WIP；全量ExportTable exit0、审计、7426源0错及5066专项1079+独立4/4证据保持。已推，不等待其它单；当前尚未合入，交leader对当前头和问题移交给结论，不再请求用户确认。
