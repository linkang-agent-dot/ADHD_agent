# df11整体合入dev_festival — 唯一交接入口

当前交付：[!5080（非WIP，等待leader对当前头结论）](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5080) → dev_festival。新远端头 `78c7462db5955955b86a2ec529c0da3997478967` 已用显式ls-remote及MR源头回读精确核验，GitLab `can_be_merged`；尚未合入。旧!5055已关闭并指向本MR。

本轮最新证据：[refresh_target_f837_priority_1950/README.md](refresh_target_f837_priority_1950/README.md)。按19:50优先单依次回合df11 ae67（已为祖先）及dev_festival f837（真双父merge，无冲突，仅3图集增量）。新鲜全量ExportTable exit0，L1双向11表零丢行、语义/静态0；提交后L2/L3/L4、未改行、资源、i18n、DK均exit0；7426源GameMainLogic离线编译0错；bytes190/190+分组54/54；五格白名单226/221/221/221/221，三方及指定15包成员零缺失、重复0。独立复查8/8。PUSH-VERIFY提示未自动定位仓库，已随后手动精确核验，见ready_for_leader_receipt.json。GUI/Unity运行、服务端编译/重启、付费到账、部署、录屏未验。

coronation_1按leader18:00决定保留既存D/P和原片：现役表无引用、tableResInfo无项不阻塞，本MR不做孤儿清理。两类既存DK WARN保留。历史108表全量融合/完整协议生成证据见[整合入口](refresh_82fa_ae67/README.md)；本轮仅三图集增量，未伪装重跑历史检查。

历史冻结资料全部保留：根目录其余资料绑定旧d67；refresh_627e_445c绑定未推c694；final_f042_e428绑定旧769；refresh_target_69a21绑定9a；refresh_82fa_ae67绑定完整整合5b；coronation1_nonblocking_restore_20261104绑定7937，撤销f0e孤儿清理。旧dk_coronation1_recheck_20261104只作历史参考。原始告警及裁决全部保留。

授权：用户已允许leader确认后直接合入dev_festival，不再问用户；当前未观察到leader对78c7462新头的结论，未执行合入。不squash。3736/3742/3753按用户本人指示归力总，本窗口不做数值方案。全程不碰共享Unity、主仓工作区、iGame、Jenkins。

21:10必需清单台账已收口：[完整审查报告](refresh_target_f837_priority_1950/配置审查/README.md)，verify_ledger exit0、53AO/536行完整且原条目未改；142通过/250不通过/144不适用，220行明确未核、18历史行缺可确认修复commit证据。去重12组静态事实与业务待裁定均有证据，未扩改配置；不把完整性通过当发布就绪。已补MR描述并回读一致、已写reports，!5080仍非WIP/can_be_merged，未合入。
