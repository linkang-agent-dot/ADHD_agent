# 圣诞第1包：13:07代码与引用链离线补证

本报告关心：原失败项哪些可由当前分支静态证据定论，哪些还缺运行时证据或正式外显ID。

- 固定快照：`16da03cb11f9328afea3b0af350b4fa9c2a497b5`；worktree：`D:/X3Worktrees/xmas-pkg1-reuse-20261124-b`。
- 原失败表236条，本轮只复核指定7条，不代表236条已全部审完。
- 代码和TSV均读取此提交Git对象；未访问Unity、iGame、运行服、真机；未改TSV、台账或MR。
- A=静态代码/引用链；B=缺运行/部署/真实时序；C=缺正式外显ID/业务决定。
- 完整原行、配置行、16个TSV blob、43段逐行代码及28个代码blob见同目录 `code_recheck_1307.json`。

## 原条目处置建议

| 原条目 | A类结论 | 保留项 |
|---|---|---|
| PC-016 | 18个源AO数字ID全量代码扫描已完成，仅1行历史注释；BaseActvID102803静态用于同系列互斥而非跳转，不是旧AO路由硬编码。 | B：实际排期是否重叠触发同BaseActvID互斥、未拥有皮肤引导仍需运行验证。；C：HeroSkin104702.ShowReq的106911是配置条件引用，不属于本次代码扫描通过范围；正式替换皮肤/外显ID与所有权预览条件未定，不得整体通过。 |
| precheck-list-042 | 通过：manifest.ao全部20键归并18数字ID，server及client/Assets/Scripts的固定Git对象带数字边界扫描全部命中已判；0运行、0编辑器、0测试、1历史注释。 |  |
| gate-festival-007 | 通过（限定上期AO代码硬编码门禁）：唯一命中是注释，完整命中表附后。配置外显引用另列PC-016 C，不得混为运行代码命中。 |  |
| must-check-072 | 通过：服务端/跨服端按当前MainActvID动态枚举Schedule创建实际子AO；航海市场按实际实例GroupId查唯一Type13子活动；其他子活动页按实际ActivityId/CfgId读取。没有GetBoundSubActivityCfgId调用不等于写死旧ID。 | B：真实活动创建、入口显示/点击、实际状态仍未运行验证。 |
| must-check-029 | 通过（本包BP与纪念卡顺序消费者）：BP两组ID=Group×100+Level、等级完整且无全表ID冲突；导出GroupIds排序，实际消费者按该排序及公式读取。纪念卡ID=PropertyGroup×1000+Level，导出验证连续等级且max取最大值，升级按数值等级读取，TSV物理补表顺序不改变取值。 | B：导表执行产物与实际升级/奖励领取本轮未运行。；C：1085名称圣诞英雄A、图97仍为占位，正式皮肤/卡面ID另待定，与本条公式通过分开。 |
| must-check-137 | 已完成实际补发路径审计：OwnItemRecycle空则不转换且不继承宿主；155/157/158/159发原奖励邮件机制确定。156兑换触发器GetReward=null无此未领档路径，原先五个子AO一概列风险有误。 | B：155是否已过钥匙/勋章最终消费期、157..159的1057跨期最终窗口及真实EndTime/未领状态没有线上证据；仅能下条件性缺口，不能宣称已发生死道具或盲补全部映射。 |
| must-check-010 | 原“PackType11所有背景一律清空”不适用于全部实际消费者：Chain5089 mode0→UIChainPack逐项读取Pack5826521.BottomBg；另外4背景本路径不读。Chain5090 mode9→UIActvPreorderPack，Pack5826537的5背景该路径不读，按钮背景固定。静态不能以5字段非空直接判连锁图层污染。 | B：实际资源加载和最终美术外观未运行验证；BottomBg有效不等于最终主题美术已验。；C：正式圣诞资源/外显ID未给的仍保留C。 |

本报告不修改台账结论。父线程回写时应拆开已完成A检查和剩余B/C，不保留“所有代码未核”的泛写，也不把整条含B/C检查冒充通过。

## 1. 克隆源AO完整带数字边界扫描

`manifest.ao`共20键，`101049_P2/101049_P3`归并至数字AO101049，共18个数字ID。对固定提交的 `server` 与 `client/Assets/Scripts` 扫描，包含其中编辑器与测试代码；不扫另一主仓。

```text
git -C D:/X3Worktrees/xmas-pkg1-reuse-20261124-b grep --no-color -I -n -E (^|[^0-9])(100652|100653|100657|101047|101049|101357|101358|101412|101841|102267|102268|102815|103015|103911|103912|105017|106911|10071708)([^0-9]|$) 16da03cb11f9328afea3b0af350b4fa9c2a497b5 -- server client/Assets/Scripts
```

| 源AO | 全部命中行 | 运行代码 | 编辑器 | 测试 | 历史注释 |
|---|---:|---:|---:|---:|---:|
| 100652 | 0 | 0 | 0 | 0 | 0 |
| 100653 | 0 | 0 | 0 | 0 | 0 |
| 100657 | 0 | 0 | 0 | 0 | 0 |
| 101047 | 1 | 0 | 0 | 0 | 1 |
| 101049 | 0 | 0 | 0 | 0 | 0 |
| 101357 | 0 | 0 | 0 | 0 | 0 |
| 101358 | 0 | 0 | 0 | 0 | 0 |
| 101412 | 0 | 0 | 0 | 0 | 0 |
| 101841 | 0 | 0 | 0 | 0 | 0 |
| 102267 | 0 | 0 | 0 | 0 | 0 |
| 102268 | 0 | 0 | 0 | 0 | 0 |
| 102815 | 0 | 0 | 0 | 0 | 0 |
| 103015 | 0 | 0 | 0 | 0 | 0 |
| 103911 | 0 | 0 | 0 | 0 | 0 |
| 103912 | 0 | 0 | 0 | 0 | 0 |
| 105017 | 0 | 0 | 0 | 0 | 0 |
| 106911 | 1 | 0 | 0 | 0 | 1 |
| 10071708 | 0 | 0 | 0 | 0 | 0 |

完整命中表（只有以下1行，不是抽样）：

| 文件:行 | 命中ID | 原文 | 判断 |
|---|---|---|---|
| `client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.ExpiredItemReplace.cs:13` | 101047, 106911 | /// 起因（2026-10-26 黑五预购 106911）：预购 D3/D14 免费档发黑五钥匙 1242，钥匙只在第一周福箱 101047 里能用， | 历史XML文档注释，非运行代码/非编辑器/非测试；不可作为可执行语句到达 |

该文件真正的道具替换逻辑按当前AO的 `ExpiredItemReplace/ChainPackID/ItemRecycle` 动态读配置；旧AO数字只在说明历史事故的XML注释中。证据：`client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.ExpiredItemReplace.cs:69–96`。因此 `precheck-list-042/gate-festival-007` 的代码硬编码子检查已有完整通过依据。

PC-016的 `BaseActvID=102803` 属配置值，代码在 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs:513–529` 比较同系列活动互斥，不将它当航海子活动或跳转目标。是否与其他同Base组实际排期冲突仍属B。`HeroSkin104702.ShowReq=actvstart106911` 是外显配置条件，不能用代码扫描0运行命中洗掉；正式皮肤/预览条件未定仍为C。

## 2. Schedule和航海宿主实际消费者

| Schedule | 宿主AO | 子AO | 类型 | 起点/结束 |
|---|---|---|---|---|
| 12284 | 10072154 | 10072155 | 39 | StartTime=0，DurationType=2（跟随宿主结束） |
| 12285 | 10072152 | 10072156 | 13 | StartTime=0，DurationType=2（跟随宿主结束） |
| 12286 | 10072152 | 10072157 | 18 | StartTime=0，DurationType=2（跟随宿主结束） |
| 12287 | 10072152 | 10072158 | 5 | StartTime=0，DurationType=2（跟随宿主结束） |
| 12288 | 10072152 | 10072159 | 39 | StartTime=0，DurationType=2（跟随宿主结束） |

12284属于累充宿主10072154，不属于航海10072152。航海组10025只有一个Type13兑换子活动10072156。

- 单服：`server/GameServer.Hotfix/ServerActivityMeta/ServerActivityBasicMeta.cs:45–101` 以 `ContentIndexIds[Master.CfgId]` 枚举Schedule，取实际 `ActvID` 创建子活动。
- 跨服：`server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityBasicMeta.cs:350–377` 与 `server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityBasicMeta.cs:419–430` 同样按当前CfgId和实际子AO创建，时长类型2继承宿主EndTime。
- 航海客户端：`client/Assets/Scripts/UI/Actv/UIActvVoyage.cs:1103–1149` 从当前实例取GroupId，枚举实际Type13实例并按GroupId匹配，按钮也打开匹配到的实际实例ID。
- 拼图/累充/每日豪礼是同组独立页；`client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs:468–498` 使用实际ActivityId/CfgId；子页分别 `client/Assets/Scripts/UI/Actv/UIActvPuzzle.cs:34–42`、`client/Assets/Scripts/UI/Actv/UIActvCumRecharge.cs:254–261`、`client/Assets/Scripts/UI/Actv/UIActvKvkTask.cs:22–28`。
- `GetBoundSubActivityCfgId` 定义于 `client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.cs:1284–1313`，本航海市场不调用该帮助函数，但现有GroupId动态匹配已消除本条所担心的旧AO写死。不能以“没调用帮助函数”直接报错。

A已核：绑定链与实际代码消费一致。B未核：真实实例生成、入口实际显示/点击、状态同步与实际EndTime。

## 3. BP公式、导出排序与纪念卡等级消费

| 模块 | 当前配置 | 机械检查 | 真实消费者 |
|---|---|---|---|
| BP9323 | 932301..932320，Level1..20 | Group×100+Level错误0，ID全表冲突0 | GroupIds最大末项/阈值遍历，按公式构造等级行ID |
| BP9324 | 932401..932420，Level1..20 | Group×100+Level错误0，ID全表冲突0 | 同上 |
| 纪念卡1085 | PropertyGroup1131；1131001..1131006 | Group×1000+Level错误0，等级连续；消耗1/1/2/4/6/6，总20 | 按组×1000+等级查行；升级按数值等级循环 |

BP公式 `client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.cs:414–435`；导出 `gdconfig/Tools/table_exporter/def/battlepassscorereward_def.py:27–50` 明确对GroupIds排序，再输出分组。客户端 `client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.BattlePassScore.cs:341–356`、共用触发器 `client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityBattlePassScoreCondition.cs:154–189`、服务端 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.BattlePassScore.cs:412–437` 使用该已排序列表/公式。消费者确实有顺序假设，但它消费导出排序后的ID列表，不消费TSV物理插入顺序。

纪念卡 `client/Assets/Scripts/CSShared/Game/MemorialCard/MemorialCardUtils.cs:13–45` 按公式取行；导出 `gdconfig/Tools/table_exporter/def/memorialcardlevel_def.py:19–36` 验证公式和1..max连续性，max取最大等级；服务端 `server/GameServer.Hotfix/PlayerMeta/MemorialCardMeta.cs:159–185` 按等级数字处理。因此本包相关行补在表尾不构成错行。这里只声称静态链正确，未执行导表或真机升级。

1085名称“圣诞英雄A纪念卡”、图97为占位，正式美术/英雄ID仍为C，不影响上述公式检查A结论。

## 4. 未领补发与空ItemRecycle的实际含义

结束流程 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs:1072–1095`：先设 `actvFinish`，回收当时背包，再处理未领奖励。随后 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs:3956–3969` 获取已完成未领奖励，`server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs:4050–4066` 读取**子AO自己的配置**，`server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs:4093–4118` 仅在活动结束状态应用该配置的ItemRecycle。

共用转换 `client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.cs:1105–1116` 对空映射立即返回，不继承宿主。非空映射应用见 `client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.cs:1133–1167`。所以宿主结束时的背包回收不能覆盖稍后进入邮件的原币。每日重置补发 `client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityKvkTaskCondition.cs:54–77` 也走同一邮件函数；仍活跃时 `actvFinish=false`，原币补发本来合理。

| 子AO | 实际奖励与补发范围 | 静态结论/剩余边界 |
|---|---|---|
| 10072155 | 每日两任务全部完成未领：钥匙9820047×4、勋章9820048×500 | A已证空映射发原币；B须核142/144最终消费期是否早于该次补发 |
| 10072156 | 兑换，无已达未领档奖励 | `ActivityExchangeCondition.GetReward=null/TotalSubActivityCount=0`，本条不适用；兑换库存回收另核 |
| 10072157 | 拼图25格+10进度+总奖全完成未领：1057×55，另卡9820049×1、52003×2、1002×5000 | A已证原罗盘补发；B须核后续期仍可消费与最终统一回收 |
| 10072158 | 四档全完成未领：1057×(8+25+46+70)=149 | A已证原罗盘补发；B最终消费窗口 |
| 10072159 | 两任务全完成未领：1057×2、180200×1 | A已证原罗盘补发；B最终窗口；宝箱180200不是此回收货币 |

以上数量是“全部完成且一个未领”的配置上限示例，不是任何真实玩家余额。逐任务/Reward展开在JSON `child_unclaimed_rewards.reward_reference_rows`。拼图专用奖励汇总见 `client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityPuzzleCondition.cs:365–375`、`server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Puzzle.cs:14–78`；兑换无档位补发见 `client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityExchangeCondition.cs:34–41`。

邮件领取 `server/GameServer.Hotfix/PlayerMeta/MailMeta.cs:503–547` 的额外过期处理仅调用KVK赛季回收；`server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.KvkSeasonRecycle.cs:54–66` 与 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.KvkSeasonRecycle.cs:114–136` 只覆盖Type30赛季及1501/56001/56002/56003/56005/56006，不覆盖1057/9820047/9820048。所追链路未发现领邮件时对本案这些币再次换算的兜底。

因此可静态证明“空子映射会把原币发入补发邮件”的机制，尚不能证明本包已产生死道具。若155补发时已过钥匙/勋章最终消费期，才需在155自身映射或授权等价方案补齐。1057可能跨P1～P4共用，不能给157/158/159每期盲补回收导致提前清空；真实最终消费窗口、EndTime与未领时序仍为B。原证据还需纠正：156不能算未领货币来源，157不能漏算。

## 5. PackType11背景字段误报边界

| 包 | 真实链/模式/页面 | 本路径读取的5背景字段 | 判断 |
|---|---|---|---|
| 5826521 | Chain5089，CustomParameters空→mode0→UIChainPack | **BottomBg读取**；MainBg/OtherBottomBg/ContentBg/MallContentBg本路径不读 | BottomBg是逐档卡片背景，不可按“一律留空”误删 |
| 5826537 | Chain5090，mode9→UIActvPreorderPack | 五字段在该路径均不读 | 5字段非空不是该预购页面图层污染证据 |

路由 `client/Assets/Scripts/UI/Tools/UIHelper.Activity.cs:643–645`、`client/Assets/Scripts/UI/Tools/UIHelper.Activity.cs:672–676`、`client/Assets/Scripts/UI/Tools/UIHelper.Activity.cs:701–704`；自动弹窗mode9同走活动页 `client/Assets/Scripts/UI/Tools/UIHelper.Pay.cs:1417–1432`。UIChainPack按PackList逐项绑定 `client/Assets/Scripts/UI/Package/UIChainPack.cs:117–126`，`client/Assets/Scripts/UI/Package/UIChainPack.ChainItem.cs:63–86` 明确 `SetImageWithDisplayKey(mImageItemBg, packCfg.BottomBg)`。

预购页背景来自prefab `client/Assets/Scripts/UI/Activity/UIActvPreorderPack.cs:90–107`，卡片字段读取 `client/Assets/Scripts/UI/Activity/UIActvPreorderPack.cs:254–294` 不取上述五背景，按钮固定黄/绿DK `client/Assets/Scripts/UI/Activity/UIActvPreorderPack.cs:349–369`。所以原must-check-010的“5字段非空→连锁污染”判据范围过大；A消费语义已清楚，B最终美术资源加载/外观未验，正式资源缺口仍为C。

## 本轮验证与交接

- 原失败表读取236行，定位7条；未改原台账任何列。
- 固定Git对象源ID扫描：18数字ID、1完整命中行，逐命中已判。
- BP40行公式与全表ID冲突检查均0异常；纪念卡6等级公式与连续性检查无异常。
- 43段代码带逐行原文和Git blob哈希；配置16表带blob哈希，关键配置行和奖励展开保存在JSON。
- 本轮仅写本报告与对应JSON；没有线上/运行时通过声明。
- 主线程下一步：按原条目拆分回写A结论及上述B/C具体缺口；真实部署验收和正式外显决定由对应后续环节补证。

收口时观察到并行任务已推进WT HEAD至 `ddcd014adef6d06c8efe0f1eac4805b962a76b06`；本报告仍冻结上述16da03cb提交，未混入后续变更。
