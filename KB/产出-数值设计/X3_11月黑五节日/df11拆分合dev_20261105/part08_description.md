df11→dev 拆分 第 8/8 份

本份：客户端服务端协议DK与3735专属界面资源，60个文件；SHA `dde3aee0dc787d51215bae6344e792640d9f6699`，目标dev。取自最新df11含!5099与dev的完整审定三方结果，替代!5101大单。

## 合并及生效顺序

!5114 → !5115 → !5116 → !5117 → !5118 → !5119 → !5120 → !5121。

| 份 | MR | 模块 | 文件 |
|---|---|---|---:|
|1|!5114|鲸鱼特效贴图|77|
|2|!5115|鲸鱼特效材质 1|45|
|3|!5116|鲸鱼特效材质 2|46|
|4|!5117|鲸鱼模型动画特效与船只prefab|80|
|5|!5118|鲸鱼主城资源|64|
|6|!5119|Text及16语文案|1|
|7|!5120|活动礼包奖励等10表|10|
|8|!5121|客户端服务端协议DK与3735专属界面资源|60|

所有份均以同一dev基线独立开单，文件互不重叠，避免堆叠MR累计超过80文件。第1份贴图→2/3材质→4模型/动画/船及Model DK→5主城；第6份文案→7配置→8代码/协议/DK/3735界面。

**必须同批业务发布**：资源与材质/模型互有引用；第7配置、第8代码与第6文案共同生效。可依次合并审阅，整批合齐前不要只部署某一份或据此开始实机验收。

## 验证与身份

本份导表输入变体已独立全量ExportTable exit0；代码份最终投影仅调整两Model登记的归属，导表源输入无变化，等价证明保留。
完整真实双父整合锚点 `458adecb3fa656225c1b35d721f623b4059122f0`，父dev `f17fbe42aab0c105013d9a817b5788040f4fb4df` 与df11 `f32baeb0b1d5461a36b515cbfd4b76796fe02d2d`；完整tree `6feb881ebb99a732d20fec975a513ea060d5c83a`。完整导表exit0，7427源离线编译0错，DK0阻断，L3/L4三家族0。

L1原始1仅四条既定629重复任务删重（633等价任务及奖励保留）；L2原始1仅五白名单双亲共10条并集第三值报告，无未解释丢失/覆盖。105表语义检查原五格顺序比较误判，按实际dev-first复核零异常；原始红项及解释未抹掉。

保护值：AchievePack121=108502；白名单215/210/210/210/210且含208511~208525；16key×16语深渊探宝新值保留，实际bytes1078项通过。629仅10档、633仅4档，奖励值不变。

八份383个路径的blob/mode精确等完整三方树，0漏项、0重项。小单是已审定整合结果的内容投影，不是cherry-pick，也不声称单份已把整支df11祖先历史并入dev；完整merge锚点本地保留供审计。

## 发布边界

服务端：整批含ServerCommon/协议及Hotfix，需按同版部署核验，未起服/未部署。
客户端：DLC或整包资格未核；本次只有离线编译，未连接Unity/未作GUI实机验收。
MESSAGE版本：2653，发布双端兼容策略由负责人核定。

证据唯一入口：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\df11拆分合dev_20261105\README.md`。

## 本份路径

- `client/Assets/Editor/Config/DisplayKey/Display_Activity.asset`
- `client/Assets/Editor/Config/DisplayKey/Display_Item.asset`
- `client/Assets/Editor/Config/tableResInfo.txt`
- `client/Assets/Res/Config/DisplayKey/Path_Activity.asset`
- `client/Assets/Res/Config/DisplayKey/Path_Item.asset`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_chest_hero.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_chest_hero.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_chest_ship.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_chest_ship.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_chest_siren.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_chest_siren.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_hud_hero.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_hud_hero.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_hud_ship.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_hud_ship.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_hud_siren.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_hud_siren.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_shop_bg.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_shop_bg.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_spotlight.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_spotlight.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_tier1.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_tier1.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_tier2.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_tier2.png.meta`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_tier3.png`
- `client/Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_bf_special_tier3.png.meta`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_cannon.png`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_cannon.png.meta`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_effect.png`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_effect.png.meta`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_skin1.png`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_skin1.png.meta`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_skin2.png`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_skin2.png.meta`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_suit.png`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_suit.png.meta`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_wing.png`
- `client/Assets/Res/UI/Spirits/ItemIcons/NewExtra/icon_ship_suit_whale2025_wing.png.meta`
- `client/Assets/Scripts/CSShared/Game/Const/GiftConst.cs`
- `client/Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs`
- `client/Assets/Scripts/CSSharedHotfix/Game/Gift/GiftUtils.cs`
- `client/Assets/Scripts/CSSharedHotfix/Game/Gift/TierPricePreference.cs`
- `client/Assets/Scripts/CSSharedHotfix/Game/Gift/TierPricePreference.cs.meta`
- `client/Assets/Scripts/Config/DisplayKeyConfig.cs`
- `client/Assets/Scripts/Entity/Player/Gift/GiftMeta.TierPricePreference.cs`
- `client/Assets/Scripts/Entity/Player/Gift/GiftMeta.TierPricePreference.cs.meta`
- `client/Assets/Scripts/UI/Actv/UIActvScoreTemplate.Showcase.cs`
- `client/Assets/Scripts/UI/Actv/UIActvScoreTemplate.Showcase.cs.meta`
- `client/Assets/Scripts/UI/Actv/UIActvScoreTemplate.cs`
- `client/Assets/Scripts/UI/DigKeys/UIDigKeys.cs`
- `client/Assets/Scripts/UI/Recharge/UICombinationPack.ShopScene.cs`
- `client/Assets/Scripts/UI/Recharge/UICombinationPack.ShopScene.cs.meta`
- `client/Assets/Scripts/UI/Recharge/UICombinationPack.TierSwitch.cs`
- `client/Assets/Scripts/UI/Recharge/UICombinationPack.TierSwitch.cs.meta`
- `client/Assets/Scripts/UI/Recharge/UICombinationPack.cs`
- `client/Assets/TFWConfig/Protobuf/gift.proto`
- `client/Assets/TFWConfig/Protobuf/msgid.def`
- `server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.TierPricePreference.cs`
- `server/ServerCommon/Modules/DB/DBModuleBase.ReadRawStream.cs`
