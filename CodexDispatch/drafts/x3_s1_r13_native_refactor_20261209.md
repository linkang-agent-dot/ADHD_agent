# X3 圣诞 S1 鉴藏册 · R13 整改派单（2026-12-09）

> **目标仓**：`C:\x3-project`（当前分支 `local/df-20261118`）。**严禁 `git commit` / `git push` / 合并 MR / 去 Draft**。
> **多 Agent 排队锁**：父 Agent `agy-s1-r13` 已持有 `main_repo`、`server3080`、`unity` 锁，你无需重新抢锁，也不要 release 锁。
> **前置已完成**：回收分新 ICON 已替换为极具辨识度的候选 C（绿色循环箭头+星卡，`client\Assets\Resources\CollectCard\UI\icon_points.png`）。
> **严禁自评**：录屏右侧边栏与回报里禁止出现「【通过】」「验收通过」「符合预期」等自评词。
> **数值冻结**：本轮纯改 UI，严禁改动数值、价格、至尊轨获取逻辑。

---

## 一、本轮用户原话清单（逐字，漏一条不许收工）

1. **P01 入口曝光弹窗（12-09 09:47 拍板）**：
   - 「R11这个曝光弹窗可以不改，但是改为弹窗，前往改为绿色按钮+字体即可」
   - 「卡面上压着的"声望 +6,000"飘字，录屏前清掉。」
2. **P02 鉴藏册主页（12-08 18:32）**：
   - 「这个界面不原生，不需要详情，雪夜S1的字体不太对」
3. **P03 鉴藏令 BP + M01 道具格 Tips（12-08 18:33 & 12-09 02:40）**：
   - 「这个界面明显有问题。。你看看为啥不复用老代码呢」（指点道具格弹自创「奖励详情 / 钻石 ×1,250」）
   - 必须删掉自创 `FestivalRewardInfo`，恢复原生 `UIBubbleTip`；同时清掉 `OpenPassUnlock` 点价格误弹 `Text_ErrCodeActivityIsNotOpened`（`UICollectCardHost.Festival.cs:1002`）。
4. **P04 开卡包（12-09 02:40 & 09:48 & 09:52 & 09:53 拍板）**：
   - 「开卡包那里 L4至尊盒和持有保持跟原来一直的字体大小的字体即可」
   - 「开卡包页："活动加速预览"弹出的 BP 三列对比弹窗是自创的，删掉。」
   - 「M04可以不改，还好」「M09可以不改」→ **保留 `OpenStagePityPreview`（M04）和 `OpenProbability`（M09）不动！**
5. **P05 开包结果（12-09 09:48 拍板）**：
   - 「开包结果页可以，不用改，按钮看看可以改为圆形那种样式」
6. **P06 特惠礼包 + M03 24h 触发礼包弹窗（P0 最高优先级，12-09 02:40 & 09:50）**：
   - 「特惠礼包页是错的最厉害的，yaogai」
   - 「特惠礼包：没有用 UICardBookDailyPack 整页，缺了顶部横幅；"24h"和"赛季常驻"两类礼包混在一个列表里。」
   - 「"圣诞初遇特惠礼"：这个弹窗是自创的，改用现役触发礼包的弹窗。」
7. **P07 圣夜换装 + M02 皮肤预览（12-09 02:34 & 02:40）**：
   - 「圣夜换装：点开后的大图弹窗和礼包说明弹窗都是自创的，改用黑金皮肤礼包原本的预览和详情。」
   - 底部加赠栏多塞了一个偏左的「皮肤 ×1」假格（用户红框圈出），必须删除，只居中排 3 格加赠（`至尊盒 L4 ×5`、`钻石 ×25,000`、`VIP 点 ×25,000`）。
8. **P08 回收商店（12-09 02:40 & 09:53 拍板）**：
   - 「回收商店：中间一大片空白；兑换页底下的主按钮却是跳去开卡包；回收分的新 ICON 也还没换。」
   - 「M08也可以不改」→ **保留 `OpenExchangeRules`（M08）和 `OpenFestivalRules`（M08）不动！**
9. **P10 获取途径（12-09 02:40）**：
   - 删掉点价格键弹出的自创二次确认窗 `OpenFestivalAnchorOffer`（`FestivalAnchorConfirmation`）。
10. **P11 单卡详情 + C01 典藏海报（12-09 02:40 & 09:53 拍板）**：
    - 「卡详情："重复已回收 / 还差 12 张"那段文字又出现了，12-03 已经说过不要，是改回去了。"分享卡片"和"前往"两个按钮上下叠着。」
    - 「典藏海报：把属性、战力那一行和"隐藏战力"开关删掉，分享页只留图片。」
    - 「C01可以把外面那个框体UI删掉，最外层的那个金框」

---

## 二、逐项精确改造要求（改哪里、怎么改、禁手画）

### 1. P01 活动入口曝光弹窗（`UICollectCardHost.Festival.cs:223 DrawFestivalPoster`）
- 保留 R11 曝光海报的视觉布局内容不推翻，但改为**居中弹窗形态**：
  - 全屏半透暗幕（`rgba(0,0,0,0.72)`，点击空白处关闭或保留右上角原生关闭键 `×`）；
  - 居中弹窗容器（参考 `940×1600` 带圣诞深色底板与细金边，右上角带原生关闭按钮，与活动中心/登录弹窗手感一致）；
  - 底部 `ActvGoSeriesBtn`（「前往」/「Los」）必须改为 **X3 原生绿色按钮**（复用 `mNativeOfferButtonGreen` 或 `UI/btn_cm_green`，配白色/暖金粗体原生字体 + 深色描边，对齐 `UIActvCardBookFestivalEntry` 的绿按钮观感）。
- 录屏/截图脚本打开 P01 前，先清掉或等散顶部「声望 +6,000」飘字，保证卡面上无任何飘字遮挡。

### 2. P02 鉴藏册主页（`UICollectCardHost.Festival.cs:415 DrawFestivalAlbum`）
- **删除**第 424 行 `ButtonAt(mDesign, "AlbumProgressDetails", L("详情", "Details"), ...)`；
- 修复第 419–421 行 `AlbumTitle`（「雪夜童话 · S1」）：对齐 `UIActvMainPanel` 官方顶栏标题样式——暖金色粗体（`Gold` / `#FFE7A3`，`FontStyle.Bold`，字号 `38~42`，深棕描边+阴影），放在圣诞顶栏左侧合适位置，彻底告别发细发白的伪标题；右侧「收集 X/15」紧跟其后排版整齐，德语不超框。

### 3. P03 鉴藏令 BP + M01 道具格原生 Tips（`UICollectCardHost.Festival.cs:816-856, 1001-1002, 1133-1141, 1246-1292`）
- **彻底删除** `OpenFestivalRewardInfo` 函数（不再有任何 `FestivalRewardInfo` 弹窗代码！）；如果 `DrawFestivalRewards` / `DrawFestivalReward` 已无调用方，一并删除！
- 恢复原生 `UIBubbleTip`：
  - 在 `BindFestivalPassReward`、`BindFestivalPassItem`、`DrawNativeOfferItem` 中，点击道具格（含已加锁的 BP 奖励格）时**不得弹出自创大窗**；
  - 对标准 `CItem` 道具（`ResID.GEM`、`ResID.VIP_EXP`、`LegendTokenItem`、`GrowthGiftIconItem` 等），开启 `item.showTips = true` 或直接调用官方 `UIBubbleTip.ShowItemTips` / `UIHelper.ShowUIBubbleTip`；
  - 对活动自定义预览道具（L1~L4 卡盒、`PointReward` 回收分），走官方 `UIBubbleTip` 文本气泡接口（`UIHelper.ShowUIBubbleTip` / `UIBubbleTip` 通用气泡），让所有道具点击弹出统一、克制的 X3 原生小气泡。
- 修复 `OpenPassUnlock`（L1001–1002）：删掉 `UIHelper.PopTips("Text_ErrCodeActivityIsNotOpened")`，改为关闭弹窗或走平滑预览提示，禁止弹出「该活动尚未开启」报错。

### 4. P04 开卡包（`UICollectCardHost.Festival.cs:498-537` & `UICollectCardHost.ActivityExposure.cs:55-95`）
- **彻底删除** `OpenBattlePassModal`（`CollectBpModal`）及其所有调用入口；
- 保留 R11 开卡舞台、4 槽原生 `UIItemTemplate`、`DrawStageSkipToggle`、`DrawStagePity`、`OpenStagePityPreview`（M04 不动）与 `OpenProbability`（M09 不动）；
- 按用户 Q68 要求，查 `Assets/Res/UI/Prefab/CardBook/UICardPackFestival.prefab` 原件里盒名与持有数的字体/字号/配色，将 `StageTitleRibbon`（「L4 · 至尊盒」）与 `StageBoxInventory`（「持有 ×0」）的字体、字号与样式对齐原件（去掉突兀的大块红底或过大字号反差，保持跟原件一致的字体大小与原生观感）。

### 5. P05 开包结果（`UICollectCardHost.Presentation.cs:1046 DrawOpenResult`）
- 按用户 Q69 要求：**保留 R11 上 1 下 5 对称开包结果页主体布局与内容不改**；
- 仅将底部操作按钮（「再开 5 个」/「前往」等）的按钮样式改为 **圆形 / 圆润胶囊原生按钮样式**（先搜 `Assets/Res/UI/` 现有圆角/圆形按钮图，如 `UIGetReward.prefab`、`UIFirstGetCard.prefab` 或 `Common/Button/` 下的圆润按钮 sprite，优先复用现成圆润原生按钮图）。

### 6. P06 特惠礼包 + M03 24h 触发礼包弹窗（P0 最高优先级！）
- **P06 特惠礼包（`UICollectCardHost.Festival.cs:1339 DrawFestivalDailyOffers`）**：
  - 彻底删除 `foreach (Transform child in root) child.gameObject.SetActive(child.name == "Middle");` 这种把整页原件阉割成光秃秃列表的写法！
  - **1:1 整棵保留挂载 `Assets/Res/UI/Prefab/CardBook/UICardBookDailyPack.prefab`** 的 `Root` 主视觉结构（保留顶部大横幅 `Top` / 背景 / 标题「雪夜特惠礼包」/ 倒计时 `Time` / 副标题 `Desc` + `Middle/LoopScroll` 列表框架；仅隐藏其自带 `BottomUI`、`Return` 和不适用的 `BuyAll` 节点以免与节日主底栏冲突）。
  - **顶部横幅换圣诞包装（0 黑五枫叶残留）**：把原件顶部黑五枫叶宝箱底图替换为官方圣诞图 `Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_Christmas_bg_7.png`（圣诞壁炉+礼盒+金杯+圣诞树，或 `img_Activity_Christmas_bg_3.png`），做到既保留 `UICardBookDailyPack` 完整的上横幅下列表骨架，又 100% 是圣诞包装无枫叶残留！
  - **彻底拆分常驻与 24h 触发礼**：
    - `UICardBookDailyPack` 列表内**只放赛季常驻/每日卡盒礼包（`AnchorOffers`）**，严禁再把 24h 触发礼包混排进列表！
    - 点击价格按钮直接调用 `RequestOffer(...)`（不再弹自创确认窗）；点击道具格走原生 `UIBubbleTip`。
    - 可在顶部横幅右侧保留一个克制的原生活动小挂件入口（或由开包触发）用于打开 24h 触发礼包弹窗（M03），方便录屏展示 M03。
- **M03 24h 触发礼包弹窗（`UICollectCardHost.ActivityExposure.cs:116 OpenTriggerPackModal`）**：
  - **彻底删除**手画羊皮纸 `TriggerPackModal`；
  - 改为异步/预加载并整棵实例化 **`Assets/Res/UI/Prefab/Package/UIPackCommonPop.prefab`**（保留其 `Mask` / `Animation` / 标题 / 倒计时 / 描述 / 中部奖励 `UIItemTemplate` 格 / 限购提示 / 底部 `UIBtnPurchase` / 右上关闭键；单档隐藏底部 `Pools` 切换条；背景图替换为圣诞素材如 `img_Activity_Christmas_bg_7.png` 或 `img_Activity_Christmas_bg_13.png`，去掉占位菜板图标换成对应 L2/L3/L4 礼盒大图；点价格键直调 `RequestOffer(stage)`）。

### 7. P07 圣夜换装 + M02 皮肤预览（`UICollectCardHost.Festival.cs:1143-1244, 1327-1337` & `ActivityExposure.cs:20-50`）
- **彻底删除** `OpenFestivalSkinPreview`（`SkinVisualPreview`）与 `OpenSkinBundleModal`（`SkinBundleModal`）！
- **删掉偏左假皮肤格**：删掉 `DrawFestivalSkinOffer` L1197–1202 的 `SkinMainProduct`（`皮肤 ×1` 假格 + `SkinBadge`），按黑金原件 `BlackGoldSkinPackLayout.PlaceBonus` 把 **`BonusL4`（×5）、`BonusGems`（×25,000）、`BonusVIP`（×25,000）这 3 格居中排布**在 `BonusItems` 中，且点击道具格走原生 `UIBubbleTip`！
- **点大图 / 预览走官方皮肤预览**：参考 `Assets/Res/UI/Prefab/Role/UIHeroSkinPreview.prefab` 及 `UIBlackGoldSkinPack.cs` 的 `UIHelper.ShowHeroSkinPreview`（若本地 S1 皮肤 ID 尚未进表，可实例化官方 `Role/UIHeroSkinPreview.prefab` 视觉树并喂入 `柳柳 · 冰宫星铃` 全身图 `skin_liuliu_icebell_full` 与标题，绝不许用自创羊皮纸 `SkinVisualPreview`！）；同时保留或显示黑金原件左下/原位预览触发区，点击海报一样触发。
- **点 `$49.99` 价格键**：直接走 `RequestOffer(CollectCardCatalog.SKIN_BUNDLE_OFFER_ID)` 标准直购流程（已领显示已领取），不再弹自创 `SkinBundleModal`！

### 8. P08 回收商店（`UICollectCardHost.Pages.cs:925 DrawExchange`）
- 彻底废弃手画暗棕面板 `DrawExchange` + `DrawNativeShopUnit` + 底部错位跳开卡包按钮 `前往`！
- 改为 **整棵挂载现役官方兑换商店 `Assets/Res/UI/Prefab/Activity/UIActvExchange.prefab`**（并在需要时复用其原生 `ExchangeItem` / `UIExchangeUnit` 卡片布局）：
  - 顶部横幅使用圣诞素材（如 `img_Activity_Christmas_bg_4.png` 或 `festival_shop_banner`）+ 标题「雪夜童话 · 回收商店」+ 副标题「重复卡片自动转化为回收分，可兑换系列卡包与典藏礼盒」+ 右上原生 `i` / `!` 按钮（点开保留现有的 M08 `OpenExchangeRules` 弹窗不改！）；
  - 下方原生深棕金边容器内整齐排布 4 个兑换商品（补给卡包×1、补给卡包×5、典藏礼盒×1、至尊盒×1），紧凑充实，**消除中间大片空白**，**彻底删除底部错位的「前往开包」按钮**；
  - 余额与单价统一展示已更新的候选 C 新回收分图标（`UI/icon_points`，绿色循环箭头+星卡）；点击商品按原逻辑完成兑换并刷新余额。

### 9. P10 获取途径（`UICollectCardHost.Festival.cs:1424 OpenFestivalAnchorOffer`）
- **彻底删除** `OpenFestivalAnchorOffer`（`FestivalAnchorConfirmation`）；所有获取途径锚点礼包按钮直接触发 `RequestOffer`，不加二次自创确认窗。

### 10. P11 单卡详情 + C01 典藏分享海报（`UICollectCardHost.Presentation.cs:511 DrawDetail & 834 DrawShare`）
- **P11 单卡详情（`DrawDetail`）**：
  - 彻底删除回退出来的「重复已回收 / 还差 12 张」之类文案（12-03 Q56 与 12-09 五·4 明确禁止）；
  - 检查并修复「分享卡片」与「前往」按钮布局，保证二者水平并排或有充足间距，**绝对禁止上下叠压**，中德双语均不超框。
- **C01 典藏分享海报（`DrawShare`）**：
  - **彻底删除最外层包住整张画布的双线金色大框体 UI**（Q74 拍板）；
  - **彻底删除底部属性/战力行**（`所有水手攻击 +1.5% · 战力 4,500`）与**顶部「隐藏战力」开关**（Q59 拍板）；
  - 只保留干净的海报主体（标题、卡面 + 编号、拥有者铭牌 + 柳柳手写签名）与底部「保存海报图片」单按钮。

### 11. 硬指标铁律
- 删除上述 7 个禁用自创弹窗函数与废弃手画函数（`OpenSkinBundleModal`、`OpenBattlePassModal`、`OpenFestivalRewardInfo`、`OpenFestivalSkinPreview`、`OpenFestivalAnchorOffer`、`OpenAlbumMilestones`、`DrawFestivalRewards`、`DrawFestivalReward`、废弃手画商店盒等），使 `UICollectCardHost*.cs` 里的手画函数数量**显著低于基线 87**；
- 严禁新增 `Draw*` / `Open*Modal` / `LightPanel` / `GlassFrame` / `FestivalWoodPlate` 风格的手画弹窗；
- 所有新增/修改文案必须出自原件或用户台账，严禁编造内部 ID 或测试说明文案。

---

## 三、验证与实机交付要求（缺一不可）

1. **单元测试**：运行 `dotnet test` 验证 `Tests.CollectCard` 全绿（39/39 通过）。
2. **Unity 编译**：通过 Unity Bridge 刷新编译，确保 **0 CS 编译错误**。
3. **3080 本地服实机截图 + 录屏**（全部输出到 `E:\KB_录屏过程稿_fromD\产出-数值设计\X3_12月圣诞节\集卡册×纪念卡_球星卡化_20261118\s1_xmas_r13\`）：
   - 先清掉顶部飘字，再拍 P01！
   - `shots/` 目录产出全部关键实机真图（1080×1920 PNG，中+德核心页）：
     - `01_entry_poster_zh.png`（P01 弹窗态 + 绿按钮前往 + 无声望飘字）
     - `03_hall_album_zh.png`（P02 无详情按钮 + 官方顶栏暖金粗体标题）
     - `05_tab_bp.png` + `05k_bp_native_tip.png`（P03 BP + 点击道具格弹出原生 `UIBubbleTip`）
     - `06_tab_openpack_stage.png`（P04 对齐原件字体/字号的盒名与持有）
     - `11_open_result_6card_pity.png`（P05 保留布局 + 圆形/圆润底部按钮）
     - `07b_tab_packs_daily.png`（P06 整页 `UICardBookDailyPack` + 圣诞顶部横幅 + 纯常驻礼）
     - `07c_trigger_pack_pop.png`（M03 `UIPackCommonPop` 24h 触发礼包弹窗）
     - `07_tab_packs_skin.png` + `07g_skin_preview_modal.png`（P07 居中 3 格加赠无假皮肤格 + 原生皮肤预览）
     - `08_tab_recycle.png`（P08 `UIActvExchange` 回收商店 + 候选 C 新图标 + 无大片空白 + 无底部前往开包）
     - `09_tab_rank.png`（P09 跨服榜）
     - `10c_generic_item_obtain_skin.png`（P10 获取途径）
     - `11b_owned_card_detail.png` + `11c_share_poster.png`（P11 无重复回收文案无按钮叠压 + C01 无最外层金框无战力行无隐藏战力开关）
     - 德语关键页截图（`de_01_poster.png`、`de_03_album.png`、`de_06_openpack.png`、`de_07_skin.png`、`de_07b_daily.png`、`de_08_recycle.png`、`de_11b_detail.png`、`de_11c_share.png`）
   - 产出完整实机录屏 `S1_圣诞包装与通用UI_R13实机记录_20261209.mp4` + `recording-steps.json`（左游戏右客观步骤说明，**严禁写「【通过】」或任何自评语**）。
4. **收工回报**：列出改动文件清单、删掉的自创/手画函数清单、实机截图与录屏路径、测试结果，并退出 PlayMode。
