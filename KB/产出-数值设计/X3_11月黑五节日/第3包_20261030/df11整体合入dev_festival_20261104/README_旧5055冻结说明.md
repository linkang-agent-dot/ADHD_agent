# df11整体合入dev_festival — 唯一交接入口

状态更新：!5055 仍为 WIP、未合入；最新目标 dev_festival@4d92acb31cf 已由另一条链 0f1fd9c767f 合入 df11@1d1fd3e 并重导配置，当前 API has_conflicts=true。先与 leader 核对重复整合路线，未改写/关闭 MR。见 late_dispatch_alignment_receipt_20261104.json。下述导表/编译/审计证据仍绑定已发布 d67b44adf0dd4c44b662118e70b22521164bf1b7，不代表新目标已重验。

目标：将七个已合MR完整带入dev_festival，保住目标侧已有配置/代码/资源。详情见MR_description.md。

- `local_final_receipt.json`：真实双父、tree571、clean。
- `df11_postmerge_receipt.json`：第1步最新df11导表exit0；`df11_postmerge_partition.json`=54项通过。
- `final_export_receipt.json` / `final_partition.json`：最终正式导表exit0、54项bytes、16语言文本、148/143×4白名单。
- `offline_compile_receipt.json` / `offline_compile_result.json`：7398源exit0/errors0、C#子树保真；首次loader失败日志单独保留，不能作为当前结果。
- `final_L1_lossaudit.log` / `final_L2_valueaudit.log` / `final_L3_serial.log` / `final_L4_Pack.log` / `final_L4_Reward.log`：最终22表、零丢/零覆盖/零串列/零新撞号。
- `audit_exceptions_resolved.json`：初版89表审计及白名单/旧号迁组/资源删除的原始告警归因；两份L4扫描0笔旧日志无效，不作验收证据。
- `independent_final_guard.json`：独立16/17客观项、blockers0；继承TSV格式warn/人验范围如实保留。

决策：白名单只做用户要求的双方纯并集；Reward只迁后建省省卡内部8行号，不改业务组和数量；资源按key融合；目标既有删除保留；生成物保留目标占位，重导产物留temp_dev不入MR。完整8行/5支空号/零外引用证明见Reward_col0_collision_*及Reward_renumber_applied.json。

复跑离线编译：`KB/方法论/tools/x3_frozen_rsp_compile.py`及同目录`X3冻结RSP离线编译_步骤说明.md`。仅获授权后只读冻结依赖；不连Unity/不写主仓。录屏归01a1a463，此目录不声明运行或GUI验收通过。

MR：[!5055](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5055)。最新交付状态见delivery_receipt.json及MR_metadata.json；local_final_receipt是推送前冻结快照。

并发target更新4b7efc7ddab的6路径已只读预演保留，见latest_target_preservation_preview.json；已编译/正式导表证据仍绑定已发布d67/tree571，不将预演包装成已重验。

最新目标源码核查发现拆组回退：629现为62901~62914共14档，633仍63311~63314共4档。此为其他整合链结果，不是已审d67结果；具体引入节点见late_dispatch_alignment_receipt_20261104.json。已报leader协调，禁止把当前目标视为拆组已通过。
