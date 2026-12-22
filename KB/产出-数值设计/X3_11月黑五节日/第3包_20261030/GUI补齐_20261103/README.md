# 第3包界面实现与验收入口

目标：补齐老虎机界面与多倍券购买入口。当前bde6老虎机已有六主题实机成片和完整还原对账，但有三项视觉缺陷；a94多倍券本轮未录，!4876保持WIP。

## 当前结论与唯一接手入口

- [老虎机R3成片、问题与还原](实机录屏_R3/README.md)：6片23.800/40.667/25.200/26.867/20.767/15.233秒，左实机右说明，完整解码及实看。真抽、每日一档、阶段一档、RewardList详情和排行回包有服务端证据；兑换为真实未开放态。
- [R3完整机器回执](D:/X3SlotGuiAcceptance_20261103_R3/handoff_to_leader.json)：13旧+8新还原、17偏好一致、GameBoot不写盘且与HEAD字节相同、1318status逐条一致、原MVID及非Play/非编译/UID0恢复、桥退出0、owner交leader。
- GUI仍需修：奖品横条和长名称适配；结果页全屏橙底/大留白；阶段旧万圣背景/上部空白/标题及返回样式。后续在自己的WT另轮修，本次未改源。R3账本保留五个失败检查，不调用complete。
- 源：老虎机bde6ef7b7d0428b0c5f742a781b260cb9a3db947，多倍券a94c02f00a1806552cace5d63bdc69dd8ef4c559，均已推送到[WIP !4876](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4876)，未合入。本轮未提交主仓、未改服务器Hotfix/配置。
- [多倍券说明用户参考与待核文案](多倍券说明_参考待核_20261103.md)：参考图已存；活动有效期、指定礼包、基础钻石/VIP不参与、单券一次需与实际结算核对后落地。正式券/倍率/白名单和奖池数值仍待审，不在本轮启用。

## 复核入口

- [开工前缺口表](缺口表_开工前.md)：P2对照、已有/缺失界面和实施范围。
- [老虎机提交与编译清单](slot_delivery_manifest.json)：18文件、SHA、7264源/343引用客户端编译exit0，服务端0错误/2983既有警告，44/44测试。
- [静态检查](gui_static_validation.json)：2803/2803通过，不代替实机。
- [独立增量复验](slot_independent_delta_review.json)：新增按钮文字越界和两条视频装配路径不一致已解除。
- [多倍券盘点与合同](coupon_ui_audit_readonly.json)：真实购买链、现有缺口与数据边界。
- [最终交付清单](final_delivery_manifest.json)：两提交共29个最终差量文件，客户端7265源/343引用exit0，编译输入tree与最终commit完全相同；Editor Builder exit0。客户端300条既有警告，比较上一编译无新增警告。
- [多倍券源码交接](coupon_source_handoff.json)：实际源码方法33/33，包含旧首充陈旧预览反例失败与修复后通过日志；不等同Unity/SDK验收。
- [多倍券独立复核](coupon_independent_review.json)：资产4/4、行为9/9，无静态阻断。
- [文案独立复核](coupon_i18n_independent_review.json)：23×16、14/14客观项通过；新Text行严格19列，原文件前缀逐字保留。译文待人工润色，共享翻译库未同步。
- [官方导出文案核对](coupon_export_validation.json)：16语bytes的368个新增键值与TSV译文完全一致；证明导出，不证明游戏已加载。
- [完整功能原账本](gui-evidence.json)：含a94多倍券，不能用本次bde6六主题替代其全部状态覆盖。

## 决策与替换边界

- 结构跟P2；公共外框、Canvas、安全区、顶栏跟WineCup，兑换与券弹窗分别借现役UIActvExchange/UIConfirmPopup。橙色公共按钮、米色九宫格面板均复用现役素材，未生成新图。
- 大奖展示用104404视频及原生皮肤详情。皮肤、道具、奖励与概率读取配置；抽奖结果只读服务端Ack，不在客户端随机、重算或发奖。
- 兑换只接受同ContentID、真实开放且唯一的独立EXCHANGE；未配置或歧义显示未开放，不能拿老虎机实例向兑换接口下单。
- 多倍券选择器显示“持有”而非“可用”，因为服务端预约不随背包同步；SDK成功或任意通用领奖通知不能证明本券加成到账。
- 购买前预览快照必须覆盖玩家实际看见的状态。仅比较Prepare→Ack期间的首充次数会漏掉开窗后、请求前发生的变化；当前变化时重建后要求再次确认，Ack校验请求/展示/实时三者一致。
- JSON为布局真源；Editor Builder和离线YAML工具共用它。离线工具冻结旧原型commit，不能将本轮生成页当下轮原型；确认窗嵌套PrefabInstance及stripped引用必须完整保留。

## 本地导表

按11-03用户新规，使用 `python C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\tools\takeover_offline_checks.py export --repo C:\x3p-wt-bf-week3-mech-20261030 --out D:\CodexEvidence\bf-slot-gui-20261103\config-coupon-reviewed`，内部在该WT的 `gdconfig/Tools/table_exporter` 调用官方ExportTable.export_tables。输入与最终a94c02f00a1配置tree一致，exit0、无ERROR。347条警告=342条既有protoc unused import＋5条素材WARN（4个既有会所皮肤101705/102205/104204/103603，不含104404）。日志 `D:\CodexEvidence\bf-slot-gui-20261103_local_export_reviewed.log`。本轮仅新增界面两表文案，未动业务数值；没有触发或排入Jenkins任务。


## 历史记录边界

R1/R2均为中断、无最终六主题，不再作为当前验收结论。R2回执及其AccountGuard缺原快照说明保留于D:/X3SlotGuiAcceptance_20261103_R2/handoff_to_leader.json；不能用R3较完整备份反推旧记录。R3已还原且交窗，所有旧清单不可用来覆盖后续现场。
