# 星璃老虎机：定稿图标与背景配置引用

<!-- superseded-by-three-art-fallback -->
**当前方案已更正：SymbolDKs第2/3/5位为空串，只有1/4/6三张专属图；总配套DK为8个。** 最新远端`7b9ae802ab0faf25ede8147715f56a0000836746`，[当前读取契约/证据](../SymbolDKs_三图回落更正_2128/README.md)。下方旧“六专属图/11依赖”属于已替代的显示方案，仅保留当时加列/编译等历史证据，勿据此继续制作三张系统道具专属图；资源/GUI仍未放行。

<!-- superseded-by-symbol-dks -->
后续SymbolDKs追加提交`74e274cc5f61acee9473a0a96d2b6db87765d40e`已推送并包含本目录改动；当前最新基座/配套依赖以[转轮图案接管入口](../转轮图案SymbolDKs_2128/README.md)为准。本目录原始回执保留当时状态，资源/GUI仍未放行。

leader/ed关心：哪个提交可接、改哪列、配套资源齐不齐、能否单独发布。

基座分支`feature/bf-slot-v1-df-20261105`已推至 **`b774acaed823c813b74f1c8769de4ba2e05b662e`**，父`f005f073b23d3ca072503f3a48b070d2a89648e7`。`git ls-remote`逐SHA等于本地，工作区干净。此前四列提交`f005f073`也随同推到远端。[WIP MR !5230](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5230)目标dev_festival，仍opened/WIP；描述已回读核对包含五键和配套依赖，**未合并、未部署**。

## 五个单元格与真实列名

|行ID|TSV字段|索引：0基/第几列|旧值|新值|
|---|---|---|---|---|
|3791001|DK_Icon|20/21|DK_icon_global_luckycoin|DK_icon_global_bf_celeste_slotcoin|
|3791002|DK_Icon|20/21|DK_icon_global_bf_medal|DK_icon_global_bf_celeste_medal|
|3791003|DK_Icon|20/21|DK_icon_item_growthbox_select|DK_icon_item_bf_celeste_medalbox|
|3791004|DK_Icon|20/21|DK_icon_global_luckycoin|DK_icon_global_bf_celeste_winecoupon|
|103791|ActvImg|22/23|DK_img_Activity_halloween_marble_bg|DK_img_Activity_slot_bg_celeste|

Item表图标列确切叫`DK_Icon`（生成属性`DKIcon`），没有名为IconBg的列；`DK_MiniIcon`、`DK_Prefab`保持空，`DK_Background`四行仍`DK_Bg_CM_Item4`。活动背景列确切叫`ActvImg`；`ActvIcon`保持原值，103792/103793也没顺手改背景。其余单元格逐记录对照父提交完全不变，数值、品质、概率、限购、文案及schema均未动。

## 与ed界面资源MR的强依赖

本冻结tree的Display/Path对五个新键均零命中，也没有对应新图片；**这份配置不能单独合后发布**。资源由Claude linkang-ed注册（Display/Path/图片/meta以及必要资源依赖清单），配套MR号/注册SHA待leader转交。两份MR须配套合入，齐全后从集成版本统一导表、生成资源依赖清单、打包和实载验收。没有为凑导表通过伪造占位DK，也没有复制改写ed拥有的资源文件。

现有UISlotMachine主窗从Prefab加载，并非单凭AO.ActvImg渲染整屏；本次配置值不能证明实机背景已换，ed需按v5界面实现验证。四个道具需要在背包、奖池/抽奖按钮、兑换与礼包等实际使用页检查图标；主界面还要验证背景、对比度和遮挡。

## 导表、bytes与编译边界

- 本人WT官方全量ExportTable **exit0**，日志有三条成功签名且无Traceback；[导表回执](导表回执.json)登记输入/输出/cwd/命令/源码与日志SHA。
- 实际Item.bytes/ActvOnline.bytes反序列化，四个`DKIcon`及`ActvImg`五键均与派单一致；tableResInfo生成输出也含五键。资源owner可参考[本轮生成依赖清单](生成tableResInfo_配套重导参考.txt)，最后仍须按两MR集成结果重新导出。
- 纯字符串数据变更，不改C#/schema/协议，所以未重跑代码编译或GenCSharp；client/server整树与已编译父提交逐字节相同。父版本双端0错、44单测只是代码证据，**图片实载/GUI/连续录屏仍未验**。
- 不提交忽略的bytes、temp_dev或复制生成表到共享主仓；未使用共享Unity、3080、beta或Jenkins。

## 标准独立审查与未决项

范围3AO（103791/103792/103793），438条/4片。**通过113／不通过或未核112／不适用213；verify✅只表示台账完整，不是发布验收通过。** [台账](配置审查/)与[主会话差量复核](主会话差量复核证据.json)按同一tree`c8b8e912c51aea621fbebed8e2f4315d30f16028`。

去重后本次新增只有一个根因：**五DK资源未配套**；涉及多份清单的条目包括PC-008, must-check-021, must-check-033, must-check-053, must-check-057, must-check-061, must-check-069, must-check-097, precheck-list-018, precheck-list-022, precheck-list-034, must-check-050, must-check-058, must-check-062, precheck-list-023, precheck-list-031, precheck-list-043, bug-lib-008, must-check-055, must-check-059, must-check-063, precheck-list-032, must-check-056, must-check-148, precheck-list-017, precheck-list-033, bug-index-032。保留不通过，待ed配套注册后再复查，不把它重复报成多个不同BUG。

原基座问题仍有：Type505/协议tag81与目标撞号（已报14处整合冲突的一部分，must-check-100）；勋章获取965208跳到消耗入口103793（bug-lib-009）；Shop/Daily仍按ContentID遍历而非宿主绑定（must-check-072）；兑换Sort与清单价格顺序不符（PC-014、bug-lib-019）。本次没有动这些源码/数值，详见[前一轮独审结论](../UI配置列_2105/独立审查与交付结论.md)。私密皮ShowReq、预购408h文案/真实窗口、卡限购与榜门槛、完整价值及人口/余额敞口、iGame服表/提单与同批版本、真实购买/结算、卡册及皮肤资源和交互继续待核。机检扩到组168的28AO，组外3735问题不冒作本次五个引用引入。

历史索引本轮未完成复验25条，其中8条明确缺修复commit/继承证据：bug-index-001, bug-index-025, bug-index-061, bug-index-062, bug-index-110, bug-index-079, bug-index-016, bug-index-112。这些是待研发/QA补证，不等于已复现全部历史BUG。

## 接管下一步

ed可从远端`b774acaed823c813b74f1c8769de4ba2e05b662e`接续。注册五个精确DK后把MR号和注册SHA交leader；两份齐全后按集成提交重导并核Display→Path→GUID/meta→图片→tableResInfo，再做受影响页实载与连续录屏。普通皮SBS新DK仍另等ed转交，本次未改DKLegendVideo的空值。

本单只交配置引用及WIP MR描述；活动整体、资源配套和GUI实机均未放行。返场纪念卡五项GUI验收仍在原manifest中保留未验，见[GUI待验交接](../数值配置_v1_1502/纪念卡返场补充/GUI待验_交接说明.md)。
