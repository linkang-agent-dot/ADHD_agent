已拆为 !5114 !5115 !5116 !5117 !5118 !5119 !5120 !5121。

8份目标均为dev，文件数77/45/46/80/64/1/10/60，均已GET /changes HTTP200核对完整差异，overflow=false；Text新增55key/修改7key清单在!5119附件。请按上述顺序合入，整批业务发布，不再合本大单。完整三方锚点458adecb3fa（含最新df11 !5099），导表exit0及7427源离线0错；原始L1/L2例外与裁决证据保留。

---
以下为旧单历史说明：
## 结果与范围
将 dev_festival_11 的独立内容整支三方合入 dev。源冻结 ae67b836e7ebcb83242fe025e1bb83565d832ecc；实际回合 dev 冻结 367d3154d29ba4d11ef2a6b74bbfcbbca559d8d7。最终 SHA 96122229abbe414b3543c3e638d074ab0c6571c4，tree 3517593cd6df1972a42a6a01869e4f1d42dda903。两次真实双父 merge；tsv3way 生效，无批量选边。旧 !5080 停止更新，本 MR 交 leader 验收后合。

保留 df11 现役增量，含 !5051 海妖挖孔入口、!5024 海妖阶段奖、!4997 三期特惠及其后修正；此前 !4878/!4985/!4996/!4994/!5023/!5037 等按整支历史纳入，已在 dev 的修复保持。老虎机未合源分支的内容不带入。

## 三项保护值（TSV + 导出 bytes）
- AchievePack 121：TriggerParameter=108502，bytes TriggerParamVals=[108502]。
- ActvOnline 100652~100656 RechargePointPackWhitelist 逐格三方有序并集：215 / 210 / 210 / 210 / 210，无重复、无父侧成员丢失，全部含 208511~208525。
- TXT_Pack_Name_208511~208525 和 TXT_ActvDigKeys_AchieveTitle 共16 key×16语言，保留 !5066 的“深渊探宝”新值，与 dev 一致。
三项保护机器检查1078/1078；629/633分组及奖励反查54/54。

## 冲突裁决
- Reward 按完整 RewardID 组：17920同值、1320仅dev改、26仅df11改、同组双改0；target换号后1085021~3取82190124~129，旧号已供67122/67123使用，不复活重复行。保留海妖阶段23卡+其他39卡=62卡。
- ActvTask：dev既存多出的62911~62914与迁移后63311~63314重复。按已批准 !5037 拆组意图移除四个旧任务，629仅10档、633仅4档；Reward60350~60353保留，奖励数值不变。
- Display_Item/Display_Model逐key三方融合，同key真冲突0。
- coronation_1 的孤儿DK为df11既存、无表引用；按leader指示不清理。

## 验证
最终树完整 ExportTable exit0；L1双向丢行0、L2值级0、L3串列0、L4 Pack/Reward/Item撞号0；资源吞改0、未改行真变0、i18n错误0。首轮105表覆盖和最终11表增量覆盖均留原始证据。
离线编译同源依赖链：Protobuf26、LoopScroll21、FrameworkConfig8、Framework606、GameMainLogic7426，五库均exit0/0错误。Proto完整生成一致，后续协议输入源码相等证明保留。MESSAGE_VERSION=2653。
DK pre-build exit0、阻断0；两类既存WARN（Path_Item五个孤儿、12个exportCode const缺失）未扩大范围处理。

首轮L2 raw1的48条（10并集报告+38 Text col0重新分组）、资源raw1的dev既存4399个删除、未改行raw1的4个授权Task删重及12个空尾补列，均有四树/逐key16语/字段语义证据解释，原日志未改；最终回合审计各项exit0。
首轮暂存含702个dev既存视频，但相对dev的MR视频净差异0：仅该次冗余视频hook用SKIP_VIDEO_CHECK，其他门禁照跑；最终commit普通hooks全部运行，无 --no-verify。没有声称视频播放/格式验收。

## 证据与边界
本地证据唯一入口：
C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\df11单独合入dev_20261104\README.md
核心：refresh367_staged/checks.json；final_audits/results.json；final_offline_compile_receipt.json；final_three_policy_bytes.json；final_partition_bytes.json；round1_audit_resolution.json；DK_final351.log。
既有配置审查536行台账及verify证据保留在：
C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\df11整体合入dev_festival_20261104\refresh_target_f837_priority_1950\配置审查
它绑定旧 !5080 冻结范围，台账完整不等于业务全通过（220条未核、18条历史证据待补，后者为前者子集）；不冒充对当前dev全分支的完整业务验收。本次新鲜验证绑定上述最终tree。

- 服务端：含协议/代码增量，发布需对应服务端部署；本单未起服、未部署。
- 客户端：完整包/DLC发布方式未核，离线编译不替代Unity/运行时验收。
- 兼容：MESSAGE_VERSION2653，正式发布须确保双端及兼容策略一致；未验证线上兼容。
全程不连接Unity、不控制电脑、不写主仓工作区、不写/拷.unity、不碰iGame/Jenkins。