# !5080 最新来源/目标回合 — 接管入口

目的：完整带入最新 df11，同时保留 dev_festival 现役改动，供 leader 决定合入。当前候选 `5b399125fde8dbc8949a9857f60126c00e54ce28`，tree `8a051914d57063bae0998fa28f544d10f92baef0`；MR https://git.tap4fun.com/x3/x3-project/-/merge_requests/5080。未合入，尚未观察到 leader 对此新头的结论；远端状态以 push_verified.json / MR_metadata.json 为准。

## 决策与结果

- 来源 `ae67b836e7e`（包括新合 !4997/标签修复），目标 `82fa53e7a13`（远航赛及海妖专属累充/日充/BP）都为候选祖先。真实三方合并，没有 squash、批量选边或覆盖主仓。
- 五行白名单冲突分别取三方成员并集，100652=226，100653~656各221，原成员缺失0。只融合五格，不改奖励/价格；具体引用及名单见whitelist_decision_precheck.json和whitelist_patch_receipt.json。
- 保留629十档/633四档拆组、海妖七阶段23卡+原四组39卡=62、Hero104703材料82043、成就礼包121触发108502；新旧礼包闭环及112条门槛文案全部反查。
- 导表exit0，分组54/54、最终bytes190/190；108表L1零丢行和语义0意外。7426源新GameMain编译0错，FrameworkConfig8/Framework606逐源SHA可复用；完整ProtogenCli生成一致，3223协议ID无同号异义。
- 独立task-checker 15/15适用离线客观项通过；GUI、Unity运行、服务端编译、到账、部署、全节日ROI/敞口均不在本轮已验证范围。

## 告警如何判定

- L2 rawexit1只有五格并集被两侧计为十条第三值，成员证明完整；见L2_resolution.json。
- 资源rawexit1保留：4331(rename)/4399(no-rename)删除全为目标早已删除、base与来源未动，四全树零意外选择；见four_tree_preservation.json与asset_loss_resolution.json。不复活旧字体、X2资源和已清理导表中间文件。
- sourceae67/static.log曾误将来源当MR目标，ConstConfig硬告警不成立；ConstConfig与真实目标逐字节一致，static_actual_target.log硬0。Text超宽仅空尾列，非空溢出0、空译文覆盖0。
- 旧semantic.log未覆盖整张新表而失败，semantic_union_newtables.json为修正后108表结果；保留失败记录，不冒充全绿。
- 机审卡量与空动画告警的重算/原文件证据分别保留于历史卡量收据与robot_animation_nonempty_recheck.json，没有补卡或改资源。

## 重跑与下一步

1. 本人WT `D:/X3Worktrees/df11-devfestival-refresh-20261104`。改动证据以冻结Git树为准；后续若来源或目标再有实质变动，先取新端点再决定增量验证，不能沿用旧编译冒充新源码。
2. 本地导表在 `gdconfig/Tools/table_exporter` 执行 `python -X utf8 ExportTable.py`。本次日志/三签名/SHA见sourceae67/checks.json。
3. 编译通用方法 `KB/方法论/tools/X3冻结RSP离线编译_步骤说明.md`，工具x3_frozen_rsp_compile.py；本次新编译输出 `D:/X3DF11FinalAe67Offline_20261104/`。不连接Unity，不写主仓。
4. 最终审计见audit_runs.json及各原始log；完整协议校验用本人WT `.githooks/check_proto_gen.py --ref <sha> --all`，警告“完整校验未完成”不能算通过。
5. user已授权leader确认后直接合dev_festival，无需再次问user；未收到leader对此新头结论前不合。合入时锁定sha、不squash，回读真实merge commit，然后按既定范围本地导表复核，不排Jenkins。

历史final_f042_e428、refresh_target_69a21和本目录target82/sourceae67失败/修正证据全部保留，禁止混用版本。3736/3742/3753按用户指示归力总，本窗口不做数值方案。
