# 3740 独立双倍礼包实施入口

## ★ 最新状态（2026-11-11，以本节为准；下方「当前状态」各条为 11-09/10 历史）

- **已合入 dev_festival**：[!5412](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5412)（feature/bf-coupon-3740-df-20261111，head 6a7117388e3），merge commit **f5c9277caa2**（父 cceb311a390 + 6a7117388e3），11-11 12:32。用户 11-11 实机走查通过（「多倍券我看过了，没问题」）。旧 !5316 已关闭，note 890183 写明去向。
- **上线方式**：**服务端部署重启 + 客户端 DLC**。
  - 服务端：server/GameServer（非 Hotfix）有新增文件（ServerPlayer.GiftCoupon、Model/GiftCouponPack*、UnionGiftData.CouponPack），只热更 Hotfix 不够。
  - 客户端：`x3_dlc_eligibility_check.py --base origin/dev_festival --head 6a7117388e3` exit 0，0 个只能整包的文件（资源 DLC 14 / 热更代码 27 / 同步配置 10）。
  - 协议：`BuyGiftExtraInfo.couponExtraInfo = 17`，df 上的 `reserved 16` 保留不动（cb811c2ed50 撤旧券时保留）；新增 9 条消息；MESSAGE_VERSION 2669 → 2670。
  - 版本校验：登录 msgVer 校验在 ServerBoot.cs:474，开关 ServerSwitch.ENABLE_CHECK_MSG_VERSION 默认 false。VersionControl/ClientBoot/Protos 都在可热更的 GameMainLogic，打了新 DLC 的老包上报 2670。生产开关现值**未核**。
  - AI 审查报「C26 禁止 protobuf 改变」：仓库里找不到 C26 原文；df 有先例（4b2537bb494 服务器团购在同一个 BuyGiftExtraInfo 加 15 号）。用户拍板按现方案合，leader 在 note 890198 写明理由。
- **⚠ 待办**：
  1. **合并后 dev_festival 还没跑导表**：df 没有 webhook，截至核查时 12:32 之后 Jenkins「X3导配置」没有 df 构建，队列里也没有。按 11-03 规定不由功能开发窗口排 Jenkins，由 leader/发布负责人决定何时触发。
  2. **横幅 [!5417](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5417) 已合 df：合并提交 11426b032c0**（11-11 16:15，父 c1e7b52120c + 16540bfedc3）。验收依据为离线叠字预览（leader 与用户定，不为横幅重叠整套多倍券）；按 origin/dev_festival 回读，2 个 DK 注册和资源全部 OK。**新图要等 df 下次导表回推白名单后才会显示**：
     - 领券页 103740 → `DK_img_Activity_bf_bg_18`（候选 2）。
     - 专区页 103741 → `DK_img_Activity_bf_bg_19`（B-1：只画礼盒、不画券，UI 右上角大券为主体）。
     - 540×500，左上压暗 0.55。DK 门禁、registry、本地导表都通过；**待 Unity 实机截图后撤 Draft**。
     - 素材与预览在 `D:\X3Coupon3740_Claude_20261110\banner\`（final_bf_bg_18/19.png、ov_cmp_dark55.png、overlay_preview.py）。df 导表按用户暂不触发，合并后要等导表回推白名单才会显示。
  3. 地牢药水 R 级默认档（超R $1.99 / 其他 $2.99）：用户 11-11 答复「不用更改」。
- **!5412 内容和验证**：
  - 95 个文件，导表产物不带。tsv 用 row_sync 搬行，每表增删行数相等；DK 取并集，1164 对齐。
  - 本地 ExportTable exit 0；服务端 Hotfix 0 错，Tests.GiftCouponPack 24/24；客户端离线 csc 7597 源 / 343 引用 0 错。
  - 重提流程和离线编译方法见 memory `workflow_x3_clean_mr_rebuild_and_offline_compile`，工具在 `KB\方法论\tools\x3_client_offline_compile.py`。
- **11-10/11 实机改动**（用户反馈逐条落地）：
  - 积分：按普通礼包算，不计节日累充 902；根因是 DoNotRechargePoints 收录了券包，已移出。
  - 道具格自适应放大，最大 110；×2 角标放大 30%、文字居中。
  - 没券时显示「前往获取」，点击跳领券页。
  - 领券页：改名「领双倍券」，加说明和 RuleTips 3740；任务名改为累计登录 / 累计充值。
  - 方形券图标 DK_icon_global_GiftCoupon_x2_sq。
- **给 +1/+2 的功能报告**：[功能报告_20261111/双倍礼包_功能报告_FINAL.html](../../功能报告_20261111/双倍礼包_功能报告_FINAL.html)，单文件，截图内嵌。
- 积分验证录屏：`D:\X3Coupon3740_Claude_20261110\rec\3740_points_rule_verify.mp4`。实机截图：`D:\X3Coupon3740_Claude_20261110\shots3\R_*.png`。

## 当前状态（历史：11-09/10，已被上节覆盖）

- **20:03协议裁决已执行到离线生成；等待另外2处源码冲突裁决**：owner为codex-01a1affd（多倍券），主仓01f37379/-uall328。录屏期间旧W券field15临时替换为候选df合同（15服务器团购、16券），不合并旧券；官方ProtogenCli已在D盘隔离client从该gift和现役其余协议同源重生，exit0，版本2670/MD5=58032A020441F1D50974B958E25D2034，4组生成文件无增删，尚未写live。按ed先例准备严格review门禁：保留原始raw冲突+20:03授权，仅放行精确tag15替换；其他field/msgid冲突仍拦，8个正反例测试通过，正式gate待最终target产生。UIBtnPurchase原Union团购API与df泛化Bargain API、DeliveryModule对应判断仍有源码冲突，已报leader建议保留主仓团购仅追加券逻辑，未自行裁决；详D盘remaining_resolution_proposal.md。尚无正式可apply plan，没有apply/主仓编译/重启/Play/GM/录屏。
- **离线配置准备**：D:\X3Coupon3740Controlled_20261109\config_union以现役589TSV为底，仅三方叠10表批准增量，合为591表，官方ExportTable exit0。19Pack/57Reward/6Task/2AO/43key全16语通过；实际live bytes比较7业务表非目标行/旧ID全不变，16语各104901个已有key全保留，仅新增43；证据runtime_binary_preservation.json。后续只叠25目标bytes，MD5按实际最终受控文件集生成，不能整目录覆盖非目标运行配置。
- **现场保护**：D:\X3Coupon3740Controlled_20261109\baseline_only为官方snapshot（target当前HEAD，仅原件快照），328状态/文件/场景/index均有指纹；handoff_runtime_original与manifest保留当前299份Core/Hotfix/bin产物共339278867字节。当前三份Resource Hotfix与ed的D盘参考样本不同，恢复必须用本次实际交接原件。no_live_change_verified.json已核主仓与299运行产物全未变化。gui-evidence.runtime仍为空；下文早期“待共享Unity交接”由本项更新为“owner已交接，待两处非协议源码整合口径”。交付只给原始连续MP4+时间点，不做分屏成片。

- **18:36审查修复及新AI复审已通过，实机待交接**：2c05770fe7fe9195b19f23136795d0973dcb3072修复PayOrder消费幂等、事件总线吞异常和出站等待边界，13文件；真实影响为付费资格/触发/联盟邀请副作用重放，本单发货扣券另有settledOrderKey账本。Hotfix新鲜编译0错/133警告，专项21/21通过（含真实库存原语扣券发奖后崩溃重载），客户端最终7598源/343引用C#9编译0错。note887636的Ack缺errCode为官方生成器自动注入1004的误报；c96e4d7400d只补仓内文档，未改业务或线协议号。19:29:55再次触发后，pf-robot note887656于19:34:30完成，明确“✅ 无问题”，无新🚨，对应当前c96提交；回执ai-review/approval.json与approved_note_887656.json。机器人为仅diff审查并跳过meta/PNG，不能替代实机；MR继续Draft，共享Unity未交接。
- 界面定稿授权：leader 17:08转用户“其他没问题了，开干”；v2.3c + “黑五专享！限时礼包双倍奖励！”为最终依据，无需再等视觉确认。唯一视觉入口为[Claude FINAL目录说明](../../Claude专区优化_v2/README.md)及其FINAL/14份文件；候选目录仅历史，不再作当前引用。此授权不代替共享Unity交接与实机验收。
- **Draft MR [!5316 → dev_festival](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5316)**；当前HEAD c96e4d7400dbba61810d29864ab2419a4a294ad8，已用目标feature分支的ls-remote核实远端与本地相同。API实际回执见gitlab_mr.json。文档块5b982116cf12含40行R默认表。
- WT：C:\x3p-wt-bf-coupon-3740-df-20261109，feature/bf-coupon-3740-df-20261109；从当时最新origin/dev_festival a2ed74bedc5669f8f2e5ee06486f5bf79d0e1aaf创建。
- 配置：a606aff1569eeee5015eca1649af2eb354e5f4cc，46文件；全量导表exit0、九表bytes反解对账、42key全16语。Text尾空列修正：9c37ed95c37ede65eae6f0929ccd3a27bdee4a4a，不改变语言内容与bytes。
- 网络协议：a58c67f40b622d2ad45a8caf84787c459430a9fe，官方ProtogenCli生成，5文件，无旧老虎机迁入。
- 必要基座兼容：a808bb085863547cf2b5bc2ffe257bf158e6ea12，三处C#10扩展属性模式等价改C#9嵌套模式，2文件3行，未改变行为。
- 服务端：139230541a24c2939d568c94e845c4a5cb6aa13d，固定券包事务/实例限购/退款防重；合同补充2b0dd2b73c3751254234c4cd67555046a544c552。Hotfix新鲜编译0错误，券专项测试10/10通过。
- 客户端：e2ed73bec12bff64fa58e2c429c26ed22dcf8593，35文件；实际WT的C#9全量7598源/343引用编译0错误，静态检查48/48、DK与真实提交GUID闸通过。复制模板的失效标题渐变引用已仅在新Shop修正。
- 横幅补齐：5fb0eed7c937d9818c1319d443cf01df8cfdef38，AO103741.ActvDesc正式绑定TXT_ActvOnline_ActvDesc_103741，中文为“黑五专享！限时礼包双倍奖励！”，16语已逐包解码；移除客户端描述覆盖。新增正式key后共43相关key；本增量重新导表exit0、客户端编译0错、i18n检查0ERROR/0INFO。见config/banner_validation.json、config/export_banner.log。
- 运行：owner已交接，尚未实机；候选预整合在途协议冲突已报leader，等待整合口径，不自行选边。原件快照和运行产物备份具备，未触发编译或Play。

## 接管资料

- [实机录屏方案](实机录屏方案_20261109.md) + controlled_overlay_manifest.json：受控叠加/协议门禁/GM/七步连续录像/restore。已刷新至候选c96e4d7400d，共120差量、9协议；实际叠加集成target与overlay SHA仍须现场三方方案冻结后填。只有方案已完成，未占Unity/执行GM/录像。
- [本轮审查修复和测试映射](server/审查修复_20261109/README.md)：三个消费者、领券/退款/联盟礼物审计、持久序列化保证与唯一短期提示取舍。真实Mongo/SDK/Web/跨进程故障仍未验。
- [已批准方案](../README.md)、[19包与奖励](../19个翻倍包.md)、[R默认40行](../R级默认档/R级默认档表.md)。
- [配置实施与导表](config/README.md)，实验证据export.log/binary_validation.json/validation.json。
- [客户端接手](客户端接手.md)、[服务端接手](server/README.md)、[配置独立验收](config/独立验收.md)。编译、测试和静态日志均在各接手文档索引；gui-evidence.json的运行验收保持未完成。
- 协议实际源：WT/client/Assets/TFWConfig/Protobuf/gift.proto；新增couponExtraInfo字段16，不能套旧15（已被服务器团购使用）。
- R运行时真源：GiftConst PAY_R_LEVEL_0..4、PayData.rLevel，经BIServerMgr /user_rlevel返回值减1；不能按LTV阈值自行推断。补查中已发现旧经验LTV阈值与现役标签大量不一致；统计表保持官方日快照，不受影响。专区额外GetGiftCouponRLevel请求刷新，原SKU定位/玩家切档优先。

## 骨与皮

骨：原生UIActvMainPanel+TaskTemplate+价格按钮/道具格；新Pack奖励固定、Prepare预占、持久收据、每期名额、独立退款、普通累充排除；非券路径保持。
皮：Claude v2.3c布局及其最新fixed_desc横幅、蓝金×2券图形、礼包族内容/价格档、AO组和本期券ID。后续排期不在本轮部署。

## 未核项

离线导表、服务器/客户端编译及必要规则测试已通过。共享Unity界面、真实SDK/Web支付/退款、数据库故障及重启补投仍待联调；不以离线检查或候选图代替实机。价值折钻/总敞口仍是上线前检查，Draft MR不代表生产已开。

## 下一位接手人

先读客户端接手和server/README，不重做数据或改用旧选券方案。等leader明确共享Unity交接后，按gui-evidence.json列出的7类页/状态以及客户端接手中的支付边界走真实流程并录连续实机；当前runtime为空，不能complete。未部署活动、未处理排期、未合入MR。WT的4个.githooks本地环境修改和gdconfig/temp_coupon_client未提交，保留勿混进功能提交。

## 当前接管入口（2026-11-09 22:35）

见 [恢复交接_20261109.md](恢复交接_20261109.md)。共享环境已还原释放；MR5316最新025d6936已推。只有原生领券+2取得实机证据，修补后专区与交易仍待最后排队连续录屏；不代表GUI验收通过。起服按官方Resource cwd。


补验：当前WT提交025d6936的离线C#9编译exit0，7598源码/343引用，编译期间源SHA未变；两份Shop修补文件与10卡/80槽静态记录SHA一致。证据client_offline_recheck_025d6936.json。没有使用共享Unity或写主仓；修补后实机与连续录屏仍待末位排期。
