这份 WIP 将原 `D:/X3Worktrees/bf-slot-df-b776-20261105` 的客户端、服务端、数值配置、协议生成和 DK 资产一起提交为共同基座，使 linkang-ed 能从同一个提交继续改界面，避免两个 MR 各自重放同一批源码。

按用户经 leader 20:39 更正的分工，先提交完整基座，再由 ed 从此提交建立界面分支，初期以本基座分支为目标。当前只作可取用的冻结基点；目标仍为 dev_festival，保持 WIP，未合并、未部署、未运行验收。

## 冻结基点与内容

- 分支：`feature/bf-slot-v1-df-20261105`。
- 提交：`f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87`，父提交 `b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e`。
- 实际目录展开共179个文件：client 123、server 19、gdconfig 37。文件集合及 SHA 与此前 `review_snapshot_box_v1.json` 冻结清单完全一致，暂存 blob 与 `0aec46ef2d0d6afaf8f601b0eec282cfecbd36c8` 的同179路径逐一相同；本次没有编辑源码或配置。
- 包含老虎机/每日/兑换/累计/排名及3740多倍券、客户端UI及Prefab/Layout/Builder、服务器扣发和券回执、满级纪念卡兑换保护、协议及生成代码、DK与资源。冻结清单原有的城效编辑工具/资源及入口屏蔽也原样保留，不声称全部仅属老虎机。
- 本次直接在原WT暂存并提交，不采用 TSV cherry-pick、stash、整表覆盖目标分支或选择任意一侧解决冲突。

## 复用已有验证，未重新跑

依用户指令引用既有回执，并在提交前重新核实当前179个源文件的 SHA、已有日志SHA与冻结内容一致：

- 官方完整 ExportTable exit0，`数值配置_v1_1502/export_attempt9.log`，含 protoc、localization、MD5 三签名；输出 `D:/X3Export/slot-df-20261105/numeric_v1_1558_exchange_chest_attempt9/official_export`。
- 服务端编译0错误，已有回执日志 `数值配置_v1_1502/纪念卡返场补充/server_compile_cards.log`。
- 客户端离线编译0错误，已有回执日志 `数值配置_v1_1502/纪念卡返场补充/client_offline/GameMainLogic/compile.log`。
- 单测44通过、0失败、0跳过，`数值配置_v1_1502/slot_tests.log`。
- 对照与复用依据：`verification_numeric_v1.json`、`compiled_vs_final_actual_CSharp_sources.json`、`server_sources_unchanged_after_export4.json`；新鲜源核对与提交记录位于 `完整基座MR_2039更正/提交前源文件与验证回执.json`、`本地完整基座提交.json`。
- 正常 commit/push hooks 仍执行；没有以这些历史结果声称“与最新目标合并后的组合已经重新编译或实测”。GUI与连续录屏由后续界面分支完成，不以这次提交代替验收。

## 合入前必须协调的目标差异

目标核对为 `origin/dev_festival@114838bf63f053cd85c0c309568e237bb3b5aada`。本地合并探测已明确有真实冲突，清单见 `完整基座MR_2039更正/local_conflict_check.log`，包含 DK、ActivityConst、VersionControl、协议源/生成文件、DeliveryModule及PostProcessData等。没有在原WT执行合并或自动选边。

- 冻结R6仍采用旧老虎机类型504/505；目标504/505/506已有其它功能占用。老虎机正式登记是主507、每日508，代码/配置/导表及协议必须作为一个组合对齐，不能单改配置后宣称已经集成。
- 目标 `activity.proto` 的 tag81 已被服务器团购使用，旧 `slotMachineData=81` 不能照搬。需由 leader 指定单一代码owner选空tag、以目标协议为底统一生成。
- 本基座没有追加BP/专属累充两套尚待用户选定的配置，也没有并入独立配置MR !5229后续的获取路线修正。新方案及其9/10独立数值复查和回收修复证据在 `外部供币_BP与累充_2039/`；不把它们标成此冻结基座已包含。
- !5229 与 !4876 目前仍保留，不允许把平行版本不经整合各自合入；去向由 leader 在新基座/界面分支就绪后统一协调。

这些不是通过简单点击合并可解决的“无影响冲突”。当前 MR 不能直接用于部署，完整ROI、目标服分布与资源/支付/跨服/回收运行验证也未放行。

## 分工与后续提交

- ed 从 `f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87` 建自己的分支，改界面Layout JSON、Builder、UISlotMachine、Prefab、大奖记录及UI文案，初期目标为本基座分支；基座合到 dev_festival 后再改目标。
- 数值与配置TSV继续由本窗口负责。用户明确允许后续配置在本分支追加提交；每次追加记录新SHA与数值/导表证据，不以最初冻结SHA冒充最新tip。
- 推送后凡需改 `.cs`、Prefab、协议、Layout，先向 leader 报告并由其与 ed 协调；此MR创建后本窗口未自行修改这些文件。
- Text：配置道具/活动/规则等 `TXT_`字段文案归数值窗口；界面 key 归 ed。最终文案前缀与相同Text表的行级整合仍需协调。

## 发布方式

- **服务端**：本基座包含 `server/GameServer/Entity/ServerPlayer.GiftCoupon.cs`、`Model/GiftCouponReceipt*.cs` 主程序集新增类型及Hotfix调用，不能只热载Hotfix；最终需匹配主程序集部署/重启，具体环境与操作尚未执行。
- **客户端**：工具按本次父提交→基座静态分类为44热更代码、37 DLC资源，没有列出强制整包项，日志 `DLC静态边界.log`；这不是对真实上一整包基线的发布放行，协议与最终组合完成后再确认实际DLC/整包方案。
- **版本兼容**：冻结基座 MESSAGE_VERSION 从父2653到2654；当前目标亦为2654但协议内容不同。不能只凭同号判断兼容；合并协议后必须统一版本/MD5及生成代码，“是否阻挡旧包”尚未核实，不在本MR上擅自下结论。

没有触发jolt/Jenkins，没有连接共享Unity、3080或beta，没有部署/合并。用户可取的是代码分支与冻结SHA，尚不是可玩环境。

<!-- slot-art-dk-2120 -->
## 21:20 追加：星璃定稿图标/背景，强依赖ed界面资源MR

**本MR与Claude linkang-ed的v5界面/美术MR必须配套合入。五个DK的Display/Path/图片资源由ed注册，不在本配置增量内。不能只合配置或只发配置，必须两边齐全后在集成版本统一导表、生成资源依赖清单、打包与实载验收。** 配套MR编号/注册SHA待leader转交；此依赖未解除前保持WIP且不发布。

21:20配置追加提交：`b774acaed823c813b74f1c8769de4ba2e05b662e`，父`f005f073b23d3ca072503f3a48b070d2a89648e7`；同源分支也包含此前四列schema提交`f005f073`。本次只改2张TSV、5个单元格，不改数值、限购、奖池概率、字段schema、界面代码或资源注册。

|行ID|真实TSV字段|新DK|
|---|---|---|
|3791001|DK_Icon|DK_icon_global_bf_celeste_slotcoin|
|3791002|DK_Icon|DK_icon_global_bf_celeste_medal|
|3791003|DK_Icon|DK_icon_item_bf_celeste_medalbox|
|3791004|DK_Icon|DK_icon_global_bf_celeste_winecoupon|
|103791|ActvImg|DK_img_Activity_slot_bg_celeste|

Item图标字段是`DK_Icon`（0基20/第21列；生成属性`DKIcon`）；另有`DK_MiniIcon`、`DK_Prefab`、`DK_Background`，本次均未改，四行品质底板仍为`DK_Bg_CM_Item4`，没有名为IconBg的列。活动背景是`ActvImg`（0基22/第23列），不是`ActvIcon`；AO103792/103793未换图。

本轮本人WT官方全量ExportTable exit0，真实Item/ActvOnline bytes已反查五键一致，tableResInfo生成输出已包含五键。仅数据变更，不重生成协议/CfgProtos；没有把导表exit0当图片加载通过。基座尚无五个新DK注册，图片实载及连续录屏仍待ed资源与共享窗口。父提交代码编译/44单测证据只证明代码，不能替代这些GUI验收。

标准独审按同一冻结tree`c8b8e912c51aea621fbebed8e2f4315d30f16028`进行，最新台账/verify及原基座遗留冲突以KB `接手_20261105/图标背景DK_2120/`为准；不因本次五处引用正确就放行原504/505及协议tag81整合冲突。
<!-- /slot-art-dk-2120 -->

<!-- slot-symbol-dks-2128 -->
## 21:28 用户更正：仅三种新道具用专属转轮图，系统道具空则回落

**此节替代此前“六张全专属图、11DK依赖”的方案。** 用户定：“系统内已有的道具不用改”。最新提交`7b9ae802ab0faf25ede8147715f56a0000836746`（父`74e274cc5f61acee9473a0a96d2b6db87765d40e`）仅改103791.SymbolDKs一个数据单元格；第2/3/5位设为空串，第1/4/6位保留专属图。六个位置仍与SymbolItems逐项一致，schema/tag16/CfgProtos及原有系统道具图标均不变。

|符号序号 / 数组下标|对应实际道具|SymbolDKs或空值回落|
|---|---|---|
|1 / 0|星璃兑换币宝箱（3791003）|DK_img_Activity_slot_symbol_celeste_medalbox|
|2 / 1|传奇技能书（19003）|空串 → DK_icon_Skill_Book_1_3|
|3 / 2|1小时通用加速（11004）|空串 → DK_Icon_speedup_normal|
|4 / 3|星璃纪念勋章（3791002）|DK_img_Activity_slot_symbol_celeste_medal|
|5 / 4|万能传奇信物（52003）|空串 → DK_Icon_Yingxiaong_Suipianbai4|
|6 / 5|星璃老虎机币（3791001）|DK_img_Activity_slot_symbol_celeste_moonsigil|

TSV原值为（连续逗号保留空项，不填减号或字面双引号）：
```text
DK_img_Activity_slot_symbol_celeste_medalbox,,,DK_img_Activity_slot_symbol_celeste_medal,,DK_img_Activity_slot_symbol_celeste_moonsigil
```

官方FieldTypes.List(Str)实测保留空元素，register_depend_res跳过空项；本轮本人WT全量ExportTable exit0，**真实bytes反查Count=6且第2/3/5位仍为空串**。旧生成类case130逐个ReadString无条件Add，不过滤空项；schema/代码无差量，本次未重新编译，父提交双端0错/44单测证据对应相同代码，不能冒称新跑。

**给ed的读取契约：按SymbolItems原下标读SymbolDKs；null/empty时回落该位置Item.DKIcon；禁止Where/RemoveAll等过滤空元素，防止第4/6图错位。** 主转轮、结果、规则页都要核对。此约定已通过dispatch报leader转ed，ed接入/实机回落仍未验。

资源需求由11降为**8个DK**：21:20的四道具图标＋活动背景5个，以及本节宝箱/勋章/老虎机币转轮图3个。系统道具19003/11004/52003不用专属转轮资源；此前五图标/背景、既有系统道具和品质底板不回退。**仍须与Claude linkang-ed界面资源MR配套合入，齐全后集成导表/打包/实载，不允许单发配置。** 配套MR号/注册SHA待leader转交。

标准独审现439条，新增“空位保序与回落”清单项；最终证据/台账见KB `接手_20261105/SymbolDKs_三图回落更正_2128/`。原基座整合冲突与GUI缺证仍未放行；本MR保持WIP，不合并、不部署。
<!-- /slot-symbol-dks-2128 -->
