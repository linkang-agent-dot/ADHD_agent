# 星璃老虎机：SymbolDKs配置与生成类交付

<!-- superseded-by-three-art-fallback -->
**当前方案已更正：SymbolDKs第2/3/5位为空串，只有1/4/6三张专属图；总配套DK为8个。** 最新远端`7b9ae802ab0faf25ede8147715f56a0000836746`，[当前读取契约/证据](../SymbolDKs_三图回落更正_2128/README.md)。下方旧“六专属图/11依赖”属于已替代的显示方案，仅保留当时加列/编译等历史证据，勿据此继续制作三张系统道具专属图；资源/GUI仍未放行。

leader与ed关心：哪个SHA可接、六图顺序、生成属性/字段号、资源和UI依赖是否放行。

当前远端基座 **`74e274cc5f61acee9473a0a96d2b6db87765d40e`**，父`b774acaed823c813b74f1c8769de4ba2e05b662e`，分支`feature/bf-slot-v1-df-20261105`；已用git ls-remote逐SHA核对相同，WT clean。[WIP MR !5230](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5230)→dev_festival，仍opened/WIP，未合并/未部署。此MR同时包含此前四个字段、必要生成类及五个图标/背景引用；本次只追加一张TSV和一个官方CfgProtos生成类。

## 字段契约与六项顺序

`ActvSlotMachine103791.SymbolDKs`：客户端`string[]`，表尾第16列（0基15），实际配置proto **tag16**，生成属性`SymbolDKs`。字段注释含DK_，官方导表按资源数组登记六项依赖；不是手拼普通字符串/不是新增网络协议。旧字段tag1～15不挪。

|符号序号 / 数组下标|SymbolItems实际道具|SymbolDKs|
|---|---|---|
|1 / 0|星璃兑换币宝箱（3791003）|DK_img_Activity_slot_symbol_celeste_medalbox|
|2 / 1|传奇技能书（19003）|DK_img_Activity_slot_symbol_celeste_skillbook|
|3 / 2|1小时通用加速（11004）|DK_img_Activity_slot_symbol_celeste_speedup|
|4 / 3|星璃纪念勋章（3791002）|DK_img_Activity_slot_symbol_celeste_medal|
|5 / 4|万能传奇信物（52003）|DK_img_Activity_slot_symbol_celeste_herotoken|
|6 / 5|星璃老虎机币（3791001）|DK_img_Activity_slot_symbol_celeste_moonsigil|

六项严格跟`SymbolItems`一致。`RuleSymbolOrder=4,6,1,2,3,5`是另一套规则展示顺序，本次未改，也不用于重排该数组。最后的moonsigil图案按派单对应老虎机币3791001，不引入月亮球兑换券或新道具。

此前`SupremeSkinID=104404`、`DKLegendVideo`空、`DKSupremeVideo=DK_video_celeste_skin04_entrance_sbs`均保留；`SReward`仍仅21880001/21880044/21880087/21880173四条true，其余212条false。旧15列逐格不变，全部概率、奖励数量、阶段、价格、限购、文案及其它表未改。

## 官方生成与新鲜验证

- 本人WT完整官方ExportTable exit0、隔离目录GenCSharp exit0；源配置/命令/cwd/日志及SHA见[导表隔离生成与bytes反查](导表隔离生成与bytes反查.json)。没有在共享主仓跑GenCSharp。
- 全564个CfgProtos中仅ActvSlotMachine.cs有差量，另563个逐字节相同，含ConstCfg.cs与ActvSlotMachineReward.cs；CfgProtoTextEx生成结果也逐字节相同。没有为“生成物一起交”制造无意义改动；同MR已包含此前SReward对应生成类。
- 实际bytes反解核六个完整DK_键与道具顺序、tag16、旧tag1～15及四真/212假，均通过。生成的tableResInfo包含六键，配套资源owner可参考[本轮依赖清单](生成tableResInfo_配套重导参考.txt)，集成后仍须重导。
- 按同一冻结tree`44b1c9e5af39df81f3583e9237b36db78ac82559`：本轮服务端编译0错、现有44单测通过/0失败；全量GameMainLogic冻结离线编译0错。编译未连接共享Unity/3080/beta，未启动或部署服务器。下层DLL只复用已证明cs/asmdef输入相同的快照，非编译proto/meta差量如实登记在[冻结输入](冻结输入.json)。
- 忽略的proto/bytes留作证据，不强制混入MR；必要TSV与官方生成类同批提交，[generated_schema](generated_schema/)存真实本轮配置proto证据。

## 必须配套的资源与界面接入

六个新图案DK在此基座Display/Path均零命中，旧五个图标/背景也仍待ed配套，合计**11个DK依赖**。`SymbolDKs`在旧UI消费点为0，只有生成类有属性；所以这次不是转轮图案已显示或已验。

Claude linkang-ed负责在界面MR注册Display/Path/图片/meta，接入v5的`cfg.SymbolDKs`，逐六种图案核对并连续录屏。配套MR号/注册SHA待leader转交。**两份MR必须配套合入，两边齐全后按集成版本统一导表、资源依赖生成、打包与实载，不能只发基座配置。** !5230描述已明确并GET回读，未擅改ed的UI业务.cs/prefab/Layout/DK资产。

## 标准独审及未决项

范围3AO（103791/103792/103793），438条/4片：通过112／不通过或未核115／不适用211，verify **✅台账完整**。[原台账](配置审查/)与[主会话差量复核](主会话差量复核证据.json)保留逐条证据；完整不等于整套活动通过。

去重后新增接续条件是“六图资源落库＋UI消费新列”，和上一轮五个DK共用配套资源依赖；缺项不伪造为通过。原基座Type505/网络proto tag81与目标撞号（已报14处整合冲突）、勋章获取跳到消耗入口、子活动按ContentID遍历未读绑定、兑换Sort不符清单、私密皮ShowReq、外部窗口/预购408h文案、完整价值/人群余额敞口与iGame部署等仍待协调；不是新字段引入的新数值问题。

历史单本轮未完成复验25条，其中8条明确缺修复commit/继承证据：bug-index-001, bug-index-025, bug-index-061, bug-index-062, bug-index-110, bug-index-079, bug-index-016, bug-index-112。交研发/QA补证，不将缺证报成历史BUG已全部复现。所有真实支付、跨服榜、卡册/皮肤属性与互动、结束补发/回收、长屏与录屏等实机项继续未验。

## 接管下一步

ed从远端`74e274cc5f61acee9473a0a96d2b6db87765d40e`接续，使用上表0～5下标读取图案；提交11键注册及实际UI消费的MR号/SHA给leader。两MR集成后重导、核DK→GUID/meta→实体→依赖清单，再验证转轮六图、奖池/大奖记录与SBS/背景，并做连续录屏。旧返场纪念卡五项GUI记录仍未验，见[待验交接](../数值配置_v1_1502/纪念卡返场补充/GUI待验_交接说明.md)。本单没有complete该GUI记录。
