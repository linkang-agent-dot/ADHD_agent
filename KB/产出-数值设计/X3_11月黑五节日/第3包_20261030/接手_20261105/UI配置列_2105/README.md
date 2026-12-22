# v5界面配置列：接管入口

<!-- superseded-by-three-art-fallback -->
**当前方案已更正：SymbolDKs第2/3/5位为空串，只有1/4/6三张专属图；总配套DK为8个。** 最新远端`7b9ae802ab0faf25ede8147715f56a0000836746`，[当前读取契约/证据](../SymbolDKs_三图回落更正_2128/README.md)。下方旧“六专属图/11依赖”属于已替代的显示方案，仅保留当时加列/编译等历史证据，勿据此继续制作三张系统道具专属图；资源/GUI仍未放行。

<!-- superseded-by-symbol-dks -->
后续SymbolDKs追加提交`74e274cc5f61acee9473a0a96d2b6db87765d40e`已推送并包含本目录改动；当前最新基座/配套依赖以[转轮图案接管入口](../转轮图案SymbolDKs_2128/README.md)为准。本目录原始回执保留当时状态，资源/GUI仍未放行。

<!-- superseded-push-status -->
后续基座`b774acaed823c813b74f1c8769de4ba2e05b662e`已推送并包含本目录的f005f073字段提交；下文“未推送”及原始JSON均指21:05交付当时状态。当前依赖/审查以[定稿DK交付入口](../图标背景DK_2120/README.md)为准，资源/GUI仍未放行。

<!-- final-ui-columns-review -->
本地交付提交：`f005f073b23d3ca072503f3a48b070d2a89648e7`，**未推送**。本轮导表/隔离生成exit0、双端编译0错、44单测通过；438条独审125通过／99未核或不通过／214不适用，verify✅台账完整。原基座4类确认问题、94条待核/接续及8条历史修复提交缺口详见[独立审查与交付结论](独立审查与交付结论.md)，整体活动未放行。[最终交付核对回执](最终交付核对回执.json)已落盘。

目标：让ed的v5界面能从生成配置类读取至尊预览、普通/至尊SBS视频及大奖记录标记；不改奖池数值或UI业务实现。

本单追加于完整基座`f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87`，WT=`D:/X3Worktrees/bf-slot-df-b776-20261105`，分支`feature/bf-slot-v1-df-20261105`。最终提交/审查状态以本目录最终交付核对回执为准；没有该回执时不要当作完成。

## 给界面的字段契约

|表/生成类|TSV尾列|生成C#属性与类型|本期值／约定|
|---|---|---|---|
|ActvSlotMachine，内容103791|SupremeSkinID|`int SupremeSkinID`，tag13，ClientOnly|104404；填HeroSkin主键，不填物品5304411|
|同上|DK_LegendVideo|`string DKLegendVideo`，tag14，ClientOnly|空；普通皮104403视频等ed补资源|
|同上|DK_SupremeVideo|`string DKSupremeVideo`，tag15，ClientOnly|`DK_video_celeste_skin04_entrance_sbs`，实际bytes保留完整DK_前缀|
|ActvSlotMachineReward|SReward|`bool SReward`，tag6，双端|仅下面4条true，其余212条false|

TSV的下划线DK命名照福箱，官方生成器导出属性不带下划线，正好对应ed要求的`DKLegendVideo`、`DKSupremeVideo`。两个DK列的中文注释带`DK_`，已进入资源字段校验。原有tag1～12、1～5未挪动。

## 四条大奖记录标记

|结果ID|Symbols|RewardID|实际物品与数量|SReward|
|---|---|---|---|---|
|21880001|1,1,1|379203|星璃兑换币宝箱（3791003）×2|1|
|21880044|2,2,2|379205|传奇技能书（19003）×3|1|
|21880087|3,3,3|379207|1小时通用加速（11004）×2|1|
|21880173|5,5,5|379211|万能传奇信物（52003）×2|1|

三同`4,4,4`（21880130）与`6,6,6`（21880216）均为0，不能按“任意三同”代替此字段。四条合计权重17000/1000000=1.7%，本次只加标记，所有216条原权重、奖励组与奖励数量逐格未改。

## 引用依据

- Item5304411.UseParameter=`104404|-1`；HeroSkin104404.CollectTxt=至尊、AdvanceFromSkinID=104403，DK_Video已有上表值；普通Item5304403→104403且HeroSkin104403.ObtainItemID=5304403。
- 至尊视频已存在Display_Video及Path_Video；后者指`Assets/Res/Video/VideoRes/HeroSkin/celeste_skin04_entrance_sbs.mp4`。未新增/替换美术或DK资产。
- 字段域/类型/注释、SReward(bool)沿用福箱ActvCrafting/ActvCraftingReward的做法；资源与HeroSkin外键随官方导表验证，不手建运行时配置proto、不手改CfgProtos。

## 验证与产物

- `加列前后逐格核对.json`：两张TSV旧单元格全部不变、四条结果与Reward实物数量匹配。
- `导表与隔离生成回执.json`：官方全量ExportTable exit0、隔离GenCSharp exit0；只生成两个CfgProtos差量，另562类完全相同。
- `生成类应用与二进制反查.json`：两份真实bytes反序列化核SupremeSkinID、空普通视频、完整至尊DK及4真/212假；ConstCfg.cs未变化且留SHA。
- `generated_schema/`：本轮自动生成的ActvSlotMachine、Reward及ConstCfg配置proto证据。运行时.proto/bytes属于仓库忽略的导表产物，不强制入库；提交其对应的必要CfgProtos C#。ConstCfg无差异，不制造无意义改动。
- `冻结输入.json`：独立临时index冻结恰好4文件；编译与审查按相同tree，实际暂存区未用于冻结。旧依赖TFWConfig全目录有5个非编译proto/meta/msgid差量，已明确记录，所有下层cs/asmdef编译输入相同，不伪称全目录一样。
- `server_compile.log`、`slot_tests.log`、`client_compile_receipt.json`：本轮编译/测试证据；导表成功不当作UI运行验证。
- `配置审查/`：x3-config-review原样清单438条/4片，真范围3AO；机检工具会扩到组168全组28AO，组外项须分清，不变成本单改动。

## 决策与边界

只追加末列，避免schema gate和旧字段号位移；只提交两张TSV与两个官方生成类。至尊复用基座已有资源，普通视频按派单留空。没有改任何数值、累计门槛、BP/累充方案、活动号或网络协议。

当前完整基座的旧504/505与目标正式507/508、协议tag81/版本等14处整合冲突仍由leader指定owner；本单不处理。实际UI消费新列、大奖记录与SBS连续录屏由ed接续；未使用共享Unity或3080/beta，不声称可玩环境已交付。

复用本单：`tools/add_slot_ui_config_columns.py`先dry-run、再apply；`export_slot_ui_columns.py`官方导表和隔离生成；`apply_slot_ui_generated.py`只拷精确差量并验bytes；`freeze_slot_ui_columns.py`隔离冻结；`compile_slot_ui_columns_client.py`只读冻结源离线编译。脚本为本次固定基座，下一次必须替换已审父SHA并重新核引用，不能绕过断言复用。
