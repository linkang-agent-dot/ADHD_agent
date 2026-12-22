# df11整体合入dev_festival：最终WIP交接

本单交付是可审阅的离线合并候选。用户已授权：leader验收通过后直接合入dev_festival，无需再次等用户确认。

- MR：[!5080](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5080)，已去WIP、opened、无冲突、未合入；旧!5055已留去向说明并关闭。
- 远端已核SHA：769331f52c899ef69e2dd604625f090ba99d0bb4。真双父e4280db426c（target）+f042c02df34（df11），tree8aa4ea057e051a9ca7e1a51b229401b8a2fcd5f1。
- 已带!5024、挖孔入口居中、!5063七条16语文案；原!4878/!4985/!4996/!4994/!5023/!5037/!5042保留。!4997/!4876未合分支不在本候选。
- 629仅10档、633仅4档，移除target合dev时复活的62911~14；五行白名单206/201×4，保留target新增15包；组121→108502、Skin1025开放时间均保留。
- 本人WT正式ExportTable exit0；54+168项实际bytes核查全部通过；FrameworkConfig8/Framework606/GameMain7423源离线全0错，最终三个CS子树SHA完全相同。
- 独立冻结版17/17及最终增量12/12离线客观项通过。L1四行批准删除、L2打包key分组、资源既有删除保留原始非零日志及解释，不能改称原始审计全绿。
- 未验证Unity、GUI、视频播放、付费发奖、活动部署或录屏；本次未写主仓工作区、未碰iGame/Jenkins。3736/3742/3753按用户本人指示归力总。

决策与未核边界见MR_description_ready.md（MR_description.md为创建时冻结快照）；当前状态见ready_for_leader_receipt.json，原交付快照见delivery_receipt.json/push_verified.json；检查见export_receipt.json、partition_bytes.json、final_bytes_receipt.json、semantic_three_way.json、independent_guard.json。原文案416行审查台账仍见同级案例“每日礼包同类门槛文案_20261104/配置审查”，其21运行/部署未核及1发布gate未关闭如实保留。

接手顺序：先读MR_description，再核MR当前状态与源/目标tip；用户若先批准其他内容合进df11，刷新该来源后重验，leader验收通过后直接合入，不再等待用户点头。发布/实机验收另行授权安排。

复跑工具均已归口KB/方法论/tools：x3_merge_semantic_intent_audit.py按显式表清单核命名字段/16语key/Reward原组，批准删除必须逐行参数列出；x3_merge_asset_loss_check.py已将逐文件Git调用改为冻结树缓存并使用NUL路径，告警判据保留；x3_frozen_rsp_compile.py支持按assembly/source-root同树重编依赖链，步骤见X3冻结RSP离线编译_步骤说明.md。这些工具补充官方审计，不能替代运行验收。

机审卡量告警已再次逐父与实际bytes核对：23迁移为23，另39不变，总62；见robot_card_count_recheck.json。未照错误加法补奖励。

17:10补充派单现状核对：当前df11仍f042，正是最终候选第二父，!5051(95f7d7cc0f5)、!5024(627e772a)和!5052(baf8df7c8e3)均已在祖先链；组121.TriggerParameter=108502；HeroSkin104703.AdvanceCost在TSV及实际bytes均为5304711|5304712|82043。无候选之外的新来源提交，现有新tip导表/审计证据仍适用。细节见dispatch_1710_scope_recheck.json。
