# df11 单独内容合入 dev：!5101

Leader 关心：这条整合是否保住双方业务、是否有可复核验证，以及能否进入合并验收。

交付 MR：[!5101](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5101)，非 WIP、目标 dev。提交已推送并核实，尚未合入主线。GitLab 当前读回 merge_status=unchecked、has_conflicts=false；unchecked 不等于 can_be_merged，待服务端计算。创建 POST 返回500但按最新MR列表找回实际已创建单，未重复POST。

## 冻结身份与证据

| 对象 | 固定值 |
|---|---|
| 窗口 | 01a1a18e-921e-7fd2-ae14-4b887a404003 |
| WT / 分支 | D:/X3Worktrees/df11-dev-direct-20261104 / merge/df11-direct-dev-20261104 |
| df11 源 | ae67b836e7ebcb83242fe025e1bb83565d832ecc |
| 首轮 dev / base | bfd9ff9f512db5a03315725f46159dca1306d5d8 / 1d1fd3e9ed1d0f8844dc93095a203d39fab01926 |
| 实际二次回合 dev | 367d3154d29ba4d11ef2a6b74bbfcbbca559d8d7 |
| 最终 SHA / tree | 96122229abbe414b3543c3e638d074ab0c6571c4 / 3517593cd6df1972a42a6a01869e4f1d42dda903 |
| 两个真实 merge | 412fa3cef0875fa657ce9b63f83643d70e402373（ae67+bfd9）；96122229abbe414b3543c3e638d074ab0c6571c4（412fa3+367） |

驱动 tsv3way 生效；全程按成员/组/字段三方裁决。旧 !5080 停止更新，不再并行推 dev_festival 路线。验证后 origin/dev 又前进到 f3be0d499370c4e9dbde62685558d7603a1f7d84；本报告不把冻结367的验证冒充对未来目标tip的验收，MR状态以API读回为准。

## 最终结果

- AchievePack121 TriggerParameter=108502，导出 bytes TriggerParamVals=[108502]。
- ActvOnline100652~100656 五格三方并集 215/210/210/210/210，无重复，无任何父侧成员丢失，含208511~208525。
- TXT_Pack_Name_208511~525与TXT_ActvDigKeys_AchieveTitle 共16key×16语保留“深渊探宝”新值，等于!5066与实际冻结dev；导出bytes一致。机器检查1078/1078。
- 629仅10档、633仅4档；移除dev重加的62911~62914四个重复任务，保留633四档与Reward60350~53、不改奖励数值。跨表/bytes54/54。
- Reward17920同值/1320仅dev改/26仅df11改/0同组双改。1085021~3采用dev完整换号段82190124~129，旧号留给67122/67123；95旧col0不复活。海妖卡23+39=62，十个原通关组不再重复产卡。
- Display_Item/Model逐key融合，同key真冲突0。coronation_1为df11既存无表引用，按leader结论不清理。

## 新鲜验证

| 检查 | 结果 | 证据 |
|---|---|---|
| 全量 ExportTable | exit0，三成功签名、无Exception | refresh367_staged/checks.json / ExportTable.log |
| L1双向丢行 | 最终11表exit0；首轮105表完整覆盖另存 | refresh367_staged/checks.json；final_staged |
| L2值级 / L3串列 / L4三家族撞号 | 最终均exit0 | final_audits/results.json |
| 资源吞改 / 未改行 / i18n | 最终均exit0 | final_audits/results.json |
| 语义意图 / 目标静态门禁 | exit0 | refresh367_staged/semantic.json / checks.json |
| DK预打包 | exit0、阻断0、两类既存WARN | DK_final351.log |
| 三保护值 / 分组bytes | 1078/1078；54/54 | final_three_policy_bytes.json；final_partition_bytes.json |
| 协议生成 | 完整生成对比exit0，末轮输入源码相等 | protocol_staged.log；protocol_final_equivalence.json |
| 离线编译 | Protobuf26、LoopScroll21、Config8、Framework606、GameMain7426，五库exit0、0错 | final_offline_compile_receipt.json |
| push | 远端分支=96122229abb；未推提交0；工作区干净 | push_receipt.json；push.log |
| 独立复核 | task-checker独立核对源码/引用快照/编译hash/保护值/四树/审计 | 独立回执与规定handoff，补充归档 |

依赖缺API时仅以本次同Git树包源码在D盘重编对应DLL，未改业务源码迁就旧DLL。首次GameMain旧Loop引用失败的原目录仍保留，不以重试成功覆盖历史失败。MESSAGE_VERSION=2653。

首轮原始红项未隐瞒：L2的48条为10条并集+38条Text col0分组；资源4399条是dev既存删除；未改行4条为授权Task去重、12条为空尾补列。四树、字段语义、16语逐key证据已解释，见round1_audit_resolution.json。最终回合各审计exit0不代替这些首轮说明。

## 配置审查与未决项

旧536行完整审查台账：
../第3包_20261030/df11整体合入dev_festival_20261104/refresh_target_f837_priority_1950/配置审查/
本次再次verify exit0，142通过/250不通过/144不适用，原日志见inherited_review_verify.log。它绑定旧!5080，不冒充当前dev完整业务审查；220条未核、18条历史修复证据不足（后者为前者子集）及已去重业务问题保留给leader/QA。台账完整不代表业务全通过，本次只完成整合验证。

发布边界：包含服务端协议/代码，未部署起服；客户端全包/DLC方式未核；双端2653及兼容策略待发布负责人确认。未连接Unity、未控制电脑、未写主仓工作区、未改/拷.unity、未碰iGame/Jenkins。没有GUI/运行时验收声明。

首轮commit暂存702个dev既存视频，而相对dev视频净差异0：只豁免一次冗余视频hook，其他门禁照跑；最终commit无豁免。机器证据video_hook_scope_waiver.json，未宣称媒体播放/格式已验。推送AI hook按已知挂起配方单项跳过，静态与独立审查证据另存，未用--no-verify。

## 接管与复跑

1. 先核 mr_receipt.json 与 push_receipt.json 中 SHA、目标、非WIP和最新可合状态；只有leader验收后合。
2. 从final_audits/results.json、refresh367_staged/checks.json及final_offline_compile_receipt.json核对应最终tree，禁止用旧stage结果替代。
3. 若目标推进导致冲突，在本WT回合固定新tip，沿用逐格并集；重跑受影响审计、全量导表、最后CS改后离线编译，再推同MR。
4. 若重现629串组，查task629_resolution.json；不能复活已迁到633的旧629四行。
5. 需要复跑离线编译用 KB/方法论/tools/x3_frozen_rsp_compile.py，参考本目录final模板RSP与各D盘result.json；所有输出留隔离目录。
6. 原始日志/失败证据/中间树保留供接管，不清理，不执行旧主仓升级方案。

MR完整描述在MR_description.md。当前等待GitLab可合状态与leader验收；不自行合主线。

## 最后状态补充

22:05派单收口：!5080已留言由!5101取代并关闭；动画302,905字节、套装prefab1,450,388字节，旧/新/源三树Git对象相同，非空且非LFS指针，controller GUID吻合，未改资源。两MR均已回复证据；详见[资源复核与关闭回执](resource_followup_2205.md)及resource_empty_claim_audit.json。原delivery_manifest.json为此前交付时快照，后续报告以resource_followup_manifest.json的新指纹为准。

独立结论已归档 independent_guard.json：8/8、0阻断。GitLab多次状态重算/读取超时，最后成功回读仍为unchecked/has_conflicts=false，不能写can_be_merged。远端dev已到4c820c6bf2b817163da8def00beb10208d030ea5；本地只读工作区的merge-tree预检exit0、无冲突，预检树197835383982d7b08186d709ccb0fec0ae572626，见latest_dev_merge_preview.json/log。此预检没有更改分支/index/工作区，不代表对该预检树再次跑过导表/编译。完整验证仍绑定351最终树。后续由leader待GitLab状态恢复后验收合入。
