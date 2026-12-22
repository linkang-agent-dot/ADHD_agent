# 星璃转轮：三张专属图＋系统道具空位回落（当前方案）

leader/ed关心：空元素能不能保留、哪三项空、按哪个SHA和读取约定接。

用户更正“系统内已有的道具不用改”。**本方案替代此前六张全专属图的显示方案**：只保留第1/4/6位新道具专属转轮图，第2/3/5位为空串。仅改103791.SymbolDKs一个数据格；未改已有系统道具、任何Item图标/背景、schema、生成类、数值或文案。

当前远端基座`7b9ae802ab0faf25ede8147715f56a0000836746`（父`74e274cc5f61acee9473a0a96d2b6db87765d40e`），分支`feature/bf-slot-v1-df-20261105`，已用git ls-remote逐SHA核对相同；WT clean。[WIP MR !5230](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5230)→dev_festival，描述旧六图段已替换并GET回读一致，仍opened/WIP，未合并/未部署。

## 当前六位值与回落图标

|符号序号 / 数组下标|SymbolItems实际道具|SymbolDKs或空值回落|
|---|---|---|
|1 / 0|星璃兑换币宝箱（3791003）|DK_img_Activity_slot_symbol_celeste_medalbox|
|2 / 1|传奇技能书（19003）|空串 → DK_icon_Skill_Book_1_3|
|3 / 2|1小时通用加速（11004）|空串 → DK_Icon_speedup_normal|
|4 / 3|星璃纪念勋章（3791002）|DK_img_Activity_slot_symbol_celeste_medal|
|5 / 4|万能传奇信物（52003）|空串 → DK_Icon_Yingxiaong_Suipianbai4|
|6 / 5|星璃老虎机币（3791001）|DK_img_Activity_slot_symbol_celeste_moonsigil|

TSV只需连续逗号保留空位，不填减号或字面双引号：

```text
DK_img_Activity_slot_symbol_celeste_medalbox,,,DK_img_Activity_slot_symbol_celeste_medal,,DK_img_Activity_slot_symbol_celeste_moonsigil
```

## 官方规则与实际bytes证据

- [官方转换器实测](官方转换器空位实测.json)：从官方ExportTable入口初始化后调用FieldTypes.List(Str)，split与Str.strip保留六项和三个空串；资源登记register_depend_res跳过空串，只登记三张专属图。protobuf序列化往返也保留六项。
- [本轮全量官方导表](官方导表与真实bytes空位反查.json) **exit0**，源为本人WT TSV。反解实际ActvSlotMachine.bytes，Count=6、第2/3/5位为空串、tag16不变。生成tableResInfo包含保留的三键，取消的skillbook/speedup/herotoken三专属键已不在本轮依赖中。
- 生成类case130对每个ReadString无条件Add，最后ToArray，源码未过滤空字符串；这是对已编译源码的静态核对，不能当Unity实机结果。
- 三个系统回落图标均已命中原有Display_Item与Path_Item注册，见[注册命中证据](三个系统回落图标_注册命中.log)；没有为它们新建或替换图标，静态登记不替代实机回落验证。
- ActvSlotMachine/Reward/ConstCfg三个proto与父版本逐字节相同，client/server整树也完全相同。故本次未重新GenCSharp、编译或跑44单测；[父版本编译/测试回执](../转轮图案SymbolDKs_2128/最终交付核对回执.json)证明相同代码双端0错/44通过，不能冒称本次新跑。只有这一格TSV需新提交。

## 给ed的读取契约（已报leader转交，界面回落未验）

1. 按SymbolItems的原下标读取SymbolDKs，六位不压缩；位置2/3/5对应数组下标1/2/4。
2. 数组缺项或该值null/empty时，回落**同一下标**的Item(SymbolItems[i]).DKIcon；禁止Where/RemoveAll过滤空元素，避免勋章和老虎机币图错位。
3. 主转轮、结果、规则页都用相同选择逻辑。实际界面尚未消费SymbolDKs，需ed在其界面MR接入并实载验证；尚未取得ed回执或录屏，不写“双方已验”。

这次“系统已有道具不用改”的适用范围只有19003/11004/52003的专属转轮图；不扩大成回退3791001～4的新道具图标或103791背景。上一版三张系统专属转轮资源不再需要本配置引用，不在本任务里删除ed的资产。

## 配套、独审与未决

资源需求从11降为**8个DK**：此前四道具图标＋活动背景5个，本次宝箱/勋章/老虎机币专属转轮图3个。三张非空转轮图在基座Display/Path仍缺注册；资源与实际读取归Claude linkang-ed。两份MR须配套合入，按集成版本统一导表、资源依赖生成、打包与实载。配套MR号/注册SHA待leader转交；未单独发配置。

标准独审3AO、439条/4片（新增“空位保序与回落”规则已入must-check真源）：110通过／124不通过或未核／205不适用，verify **✅台账完整**。[台账](配置审查/)与[主会话差量复核](主会话差量复核证据.json)按tree`e3995579a8f4b27277f8b6febd80470047274cb3`；完整不等于整体活动通过。

去重后本次显示接续仍是“八DK落库＋UI按位空值回落”，与本格数据是否正确分开。原基座Type505/协议tag81撞号（14处整合冲突的一部分）、勋章获取跳兑换店、子活动ContentID遍历未用绑定、兑换Sort、ShowReq、完整价值/人口库存敞口、iGame排期服表和真实支付/结算等仍未放行。历史索引未完成复验31条，其中5条明确缺修复commit/继承证据：bug-index-001, bug-index-053, bug-index-113, bug-index-030, bug-index-078；缺证不等于旧BUG都复现。

新截图/主转轮回落/连续录屏仍未验。旧返场纪念卡五项GUI记录也保持未验，见[待验交接](../数值配置_v1_1502/纪念卡返场补充/GUI待验_交接说明.md)。本任务没有complete或重置这些GUI记录。

接续：ed从远端`7b9ae802ab0faf25ede8147715f56a0000836746`取配置，按上述6位/3空契约读取；资源齐全后在集成提交验证三个专属图与三个系统回落图都在正确位置，并保留连续录屏与源码指纹。
