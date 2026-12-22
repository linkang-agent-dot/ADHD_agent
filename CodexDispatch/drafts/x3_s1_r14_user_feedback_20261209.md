# X3 圣诞 S1 圣夜纪念册 · R14 用户实机反馈 7 项整改派单（2026-12-09）

> **目标仓**：`C:\x3-project`（当前分支 `local/df-20261118`）。**严禁 `git commit` / `git push` / 合并 MR / 去 Draft**。
> **多 Agent 排队锁**：父 Agent `agy-s1-r14` 已持有 `main_repo / server3080 / unity` 三把锁，不要抢锁也不要 release 锁。
> **新美术资源已就位**（由父 Agent 生成并核验拷贝到 `client\Assets\Resources\CollectCard\UI\Xmas\`）：
> - `UI/Xmas/xmas_openpack_calm_bg`（1080×1920 素雅暗色圣诞冬夜柔焦背景，专用于 P04 开卡包）
> - `UI/Xmas/xmas_skinpack_unified_scene`（1080×1920 无缝一体化冰雪宫殿+柳柳·冰宫星铃全身场景图，专用于 P07 圣夜换装，消除硬黄方框与柱子套柱子拼贴感）
> **硬指标守恒**：严禁新增手画自创弹窗（7 个禁用符号维持 0 残留）；手画函数总数不高于 R13 基线；数值、价格、至尊轨获取方式冻结不动；录屏右栏严禁任何自评标签。

---

## 一、本轮用户 7 条原话清单（Q75~Q81，逐条落实、零遗漏）

1. **Q78 · P01 入口弹窗改版 + 全局改名「圣夜纪念册」（12-09 13:48）**：
   - 原话：「这个日期放上面，本来的 15张卡这个文本删掉，然后应该叫做圣夜纪念册，我们这个不是鉴藏册」
2. **Q80 · P04 开卡包背景做素一点（12-09 13:49）**：
   - 原话：「这个背景做素一点」
3. **Q81 · P07 圣夜换装重构场景与中间 UI 去拼贴感（12-09 13:50）**：
   - 原话：「这个界面可以重构一下场景和中间的UI，拼贴感太重了，没有黑五自然」
4. **Q75 · P08 回收商店卡片/ICON 尺寸与左上标题位置（12-09 13:44）**：
   - 原话：「商店这个ICON的大小感觉不太对呢，太大了，左上角标题位置也不对」
5. **Q76 · P11 单卡详情卡面显示不完整（12-09 13:45）**：
   - 原话：「这个界面有问题吧，感觉卡面没显示完整」
6. **Q77 · M03 24h 触发礼包弹窗走现役触发礼包界面逻辑（12-09 13:46）**：
   - 原话：「这个界面明显有问题，看看逻辑是不是没走之前的触发礼包界面」
7. **Q79 · C01 典藏海报恢复分享到聊天频道（12-09 13:47 & 13:49）**：
   - 原话：「这里为啥没有分享到聊天频道」→「要分享到聊天，加回来」

---

## 二、7 项精确代码改造规范

### 1. P01 入口弹窗 + 全局去「鉴藏」改名「圣夜纪念册」（Q78）
- **P01 入口弹窗（`UICollectCardHost.Festival.cs DrawFestivalPoster`）**：
  - 卷轴标题 `PosterTitle` 改为 **`L("圣夜纪念册", "Weihnachtsalbum")`**；
  - **彻底删除**顶部副标题 `PosterSubtitle`（「15 张圣诞系列卡 + 3 张超凡特卡 · 限时 9 天」）；
  - 将原本在卡面下方、`前往` 上方的日期倒计时条（`PosterTimePlate` + `DrawFestivalClock`：「12月23日 – 12月31日 · 剩余 X 天 X 小时」）**上移至卷轴标题正下方原本副标题的位置**，居中对齐、清晰不贴边；
  - 下方 3 张特卡（TOP 20 / TOP 3 / 1,150 保底）与原生绿色「前往」按钮间距相应自然收紧舒展，避免原来放日期条的位置留出突兀空洞。
- **全局替换所有「鉴藏」文案（仅限这 5 处及对应注释/UI，禁止遗漏）**：
  - `UICollectCardHost.Festival.cs`:
    - 底栏页签 `"鉴藏册"` → **`"纪念册"`**、`"鉴藏令"` → **`"纪念令"`**；
    - P03 BP 标题 `"雪夜鉴藏令"` → **`"圣夜纪念令"`**；
    - P03 BP 副标题 `"参与圣诞鉴藏，解锁通行证豪华奖励！"` → **`"参与圣夜纪念册，解锁通行证豪华奖励！"`**；
  - `UICollectCardHost.Obtain.cs`:
    - 获取途径 `"雪夜鉴藏令"` → **`"圣夜纪念令"`**；
  - 扫描 `client\Assets\Scripts\UI\CollectCard\*.cs`，确认所有用户可见文案中 **`鉴藏` = 0 残留**！

### 2. P04 开卡包背景做素一点（Q80）
- **位置**：`UICollectCardHost.Festival.cs`（`DrawFestivalBackdrop` / `DrawFestivalStage`）。
- **改法**：当 `mPage == Page.BoxShop`（开卡包页）时，背景改用已安装的新素雅图 **`UI/Xmas/xmas_openpack_calm_bg`**（1080×1920 暗色柔焦冬夜圣殿背景，无繁杂石柱/绿松枝/灯笼/亮木纹），让中央宝箱、`L4 · 至尊盒`、`持有 ×1`、`跳过动画` 和底部 4 槽原生 `UIItemTemplate` 清爽聚焦；其余页面背景不受影响。

### 3. P07 圣夜换装重构无缝一体化场景 + 雕花加赠框（Q81）
- **位置**：`UICollectCardHost.Festival.cs`（`DrawFestivalSkinOffer` & `ApplyFestivalSkinArt`）。
- **彻底解决两处拼贴感**：
  1. **无缝一体全屏场景（去掉双层柱子嵌套 + 硬黄矩形框）**：
     - 全屏背景改用已安装的一体化无缝场景图 **`UI/Xmas/xmas_skinpack_unified_scene`**（1080×1920，柳柳·冰宫星铃全身已无缝融入圣诞冰雪宫殿中央光影与冰面）；
     - **隐藏硬黄矩形画框 `VideoFrame` 和独立方框贴图 `VideoPoster`**（但保留中央透明点击热区 `VideoHitArea` 覆盖人物区域，点击依旧弹出原生 `UIHeroSkinPreview`！），彻底消灭「外层一套柱子 + 黄框内又一套柱子」的生硬拼贴！
  2. **中间/底部加赠 UI 恢复黑五同等级雕花质感（去掉死板纯色蓝方块）**：
     - 取消 `ApplyFestivalSkinArt` 里把 `festival_daily_blackgold_rect` / `hb_plate_black` 设成 `sprite = null` 的纯色暗蓝块写法！
     - 为底部 `购买即得全部奖励` 加赠托盘和左上角 `赛季限 1` 铭牌**保留/复用原件带精致金色雕花角饰的原生九宫框图**（`UIBlackGoldSkinPack.prefab` 自带金色雕花框图 `festival_daily_blackgold_rect` / `hb_plate_black`，配合柔和深蓝冰晶底色或轻度冷色调润色，让金边雕花与冰宫场景浑然一体，不再像贴了一块纯色色块！）；
     - 保持托盘内部「左侧圆形金边柳柳头像+预览 + 右侧 3 格加赠（L4×5 / 钻石×25,000 / VIP×25,000）」整齐居中与 `$49.99` 购买按钮层次自然。

### 4. P08 回收商店改回原件 1.0× 卡片尺寸 + 左上标题归位（Q75）
- **位置**：`UICollectCardHost.Pages.cs`（`DrawExchange` L925–987）。
- **两处精确修复**：
  1. **恢复原件 `UIActvExchange.prefab` 1.0× 卡片与 ICON 尺寸（取消 `1.52×` 强制放大！）**：
     - 将 `cell.localScale` 恢复为 **`Vector3.one`（1.0 倍原件尺寸，`300×380`）**，按原件 `UIActvExchange.prefab` 标准 **3 列网格**排布（第 1 行 3 个商品卡、第 2 行第 1 个商品卡，行/列间距对齐原件 `GridLayoutGroup` / `LoopVerticalScrollRect` 规格，卡片内道具 ICON 尺寸与现役兑换商店 100% 一致，不再显得巨大臃肿！）。
  2. **修复左上角标题下坠（取消双倍顶距叠加）**：
     - `UIActvExchange.prefab` 的 `Animation/Top`（`txt_title`、`Time`、`txt_desc`、`btn_info`）原本就预留了顶栏高度，叠加 `mount` 的 `y=104` 后导致「雪夜童话 · 回收商店」和副标题掉到了横幅下半区；
     - 调整 `Animation/Top` 纵向偏移，让「雪夜童话 · 回收商店」、余额条、单行描述与右上角 `!` 按钮整齐位于圣诞资源顶栏正下方（对齐 `22_UIActvExchange.png` 和 P03 BP 页 `05_tab_bp.png` 的左上位置，上方不再留出大块空洞，副标题不贴撞底边！），同时保持下方 `Page` 卡片框与顶部横幅衔接紧凑自然。

### 5. P11 单卡详情卡面 100% 完整露出不裁切（Q76）
- **位置**：`UICollectCardHost.Presentation.cs`（`DrawDetail` & `FitDetailCard` L523–605）。
- **精确修法**：
  - 在**普通详情态（`!mPurePreview`）**下，严禁把卡面按 `1000×1500` 从 `y=0` 铺满导致顶栏压盖 `LUCKY EX`、底部 `y=1250` 切掉 `LiuLiu` 签名与左下角徽章！
  - 计算顶栏底缘（`y ≈ 116`）与底部分割线 `InfoRule`（`y = 1250`）之间的纯净安全区（`y = 126 ~ 1236`，净高 `1110px`），将 `mCardStage` / `mDetailArt` 按精确 **2:3 比例完整居中缩放**在安全区内（例如 `w = 720, h = 1080`，居中 `x = 140, y = 140`），确保**卡面四边画框、顶部 `LUCKY EX`、底部 `LiuLiu` 金色签名、左下 `LUCKY EX` 徽章与底框 100% 完整可见、0 遮挡、0 裁切**！
  - 只有玩家打开右上角「纯净预览」开关（`mPurePreview == true`）隐藏顶/底信息栏后，才按大尺寸全屏欣赏卡面。
  - 同时验证中德双语（`11b_owned_card_detail.png` 与 `de_11b_detail.png`）卡面均 100% 完整且顶栏单行不碰卡面。

### 6. M03 24h 触发礼包走真正 `UIPackCommonPop` 触发礼包界面与结构（Q77）
- **位置**：`UICollectCardHost.ActivityExposure.cs`（`ShowTriggerPack`）及 `UIPackCommonPop.cs`（如有必要支持 S1 触发包只读/直购数据源）。
- **核心要求**：
  - 用户明确指出 R13 的 `07c_trigger_pack_pop.png`「明显有问题，没走之前的触发礼包界面」（脱壳硬盖直角方图把拱顶和左上角绶带切出难看三角缺口、又藏掉了原件 `MainItem` 主奖励台和 `Discount` 折扣章导致中间空荡荡、宝箱悬在金杯上）。
  - **必须优先走真正的 `WndMgr.Show<UIPackCommonPop>(...)` 原生弹窗逻辑**（检查 `UIPackCommonPop.cs` 如何驱动 `RefreshContentView()`、`MainItem` 主奖励底座+右侧展示条、`LoopScrollReward` 下排奖励、`Discount` 折扣章、`PackPopupEmphasis.Play` 动效与 `UIBtnPurchase`）；
  - 若 S1 触发礼包因未落 `CPack.tsv` 需给 `UIPackCommonData` 加一个轻量 S1 预览/模拟适配器分支（不改任何现有线上触发礼包行为！），让 **`WndMgr.Show<UIPackCommonPop>` 原生类亲自打开并渲染**，且：
    1. **严禁再往 `BG/Img` 拱顶上硬盖一张直角方图切破拱顶框！** 保持 `UIPackCommonPop.prefab` 原件完整的拱顶底图与左上角金绶带，只通过原件正轨的 `mImageMainBg` / `mImageRole`（或原件 `BG/Mask` 完整无锯齿贴合）展示主题包装与主奖励，绝不出现三角橙色缺口或宝箱浮在金杯上；
    2. **保留原件 `MainItem` 主奖励底座（放本档核心大礼如 L3 珍藏盒 / L4 至尊盒）+ 右侧配套奖励排布 + 限购次数 + 原生 `UIBtnPurchase`**，杜绝中间大片米色空白！
  - **彻底删除** `UICollectCardHost.ActivityExposure.cs` 里旧的脱壳拼贴 `ShowTriggerPack` 代码！

### 7. C01 典藏海报恢复「分享到聊天」按钮（Q79）
- **位置**：`UICollectCardHost.Presentation.cs`（`DrawShare` L842–899）及现有 `UIChatMessageUnit.CollectCard.cs` / `Chat/UISharePopup` 分享链路。
- **精确修法**：
  - 保留 R13-Fix1 已经干净的海报主体（无最外层双线金色大框、无属性/战力行、无「隐藏战力」开关）；
  - 底部按钮从单个「保存海报图片」改为**左右并排双按钮**（中德均不超框）：
    - 左侧：**`L("保存海报图片", "Poster speichern")`**（维持原保存本地 PNG 逻辑）；
    - 右侧（仅已拥有卡片时可点）：**`L("分享到聊天", "Im Chat teilen")`**，点击后走 X3 现役原生聊天分享逻辑（复用 `Chat/UISharePopup.prefab` 或现役聊天频道选择弹窗——世界频道 / 联盟频道，发出的消息兼容 `UIChatMessageUnit.CollectCard.TryReadShare` 在聊天室正确渲染卡片分享卡片！）。
  - 本轮实机取证必须新增 1 张点击「分享到聊天」后的实机截图（如 `11d_share_chat_popup.png`），验证弹窗正常打开且可发至世界/联盟频道！

---

## 三、验证与实机交付要求（全部输出到 `s1_xmas_r14\`，保留 `s1_xmas_r13\` 不覆盖）

1. **输出目录**：`E:\KB_录屏过程稿_fromD\产出-数值设计\X3_12月圣诞节\集卡册×纪念卡_球星卡化_20261118\s1_xmas_r14\`（含 `shots\`、`recording-steps.json`、`S1_圣诞包装与通用UI_R14实机记录_20261209.mp4`）。
2. **测试与编译**：
   - `Tests.CollectCard` 39/39 通过；
   - Unity 编译 0 CS 错误；
   - 扫描确认 `鉴藏` 0 残留、7 个禁用自创弹窗 0 残留。
3. **实机截图覆盖（34 张 1080×1920 中德全套）**：
   - 保留 R13-Fix1 的全部 33 张文件名 + 新增 **`11d_share_chat_popup.png`**（C01 点击「分享到聊天」弹出原生聊天分享弹窗实机图）；
   - 重点像素复核本轮修改的 7 个点：`01_entry_poster_zh.png` / `de_01_poster.png`、`06_tab_openpack_stage.png` / `de_06_openpack.png`、`07_tab_packs_skin.png` / `de_07_skin.png`、`07c_trigger_pack_pop.png`、`08_tab_recycle.png` / `de_08_recycle.png`、`11b_owned_card_detail.png` / `de_11b_detail.png`、`11c_share_poster.png` / `de_11c_share.png`、`11d_share_chat_popup.png`。
4. **干净录屏**：`S1_圣诞包装与通用UI_R14实机记录_20261209.mp4`（右栏仅客观步骤说明，零自评标签）。
5. **收工纪律**：退出 PlayMode，**严禁 `git commit` / `git push`**，保留父 Agent `agy-s1-r14` 的三把锁。
