# X3 圣诞阶段3 · 「英雄换装」方案 B 客户端效果图（交审拍板稿）

> 对应需求草案：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_按黑金表现_20261117\需求草案.md`
> 角色概念基准：冰雪女王·爱莉希雅（1040）至尊换装前后概念图（`圣诞英雄皮肤效果图_20261120\冰雪女王_至尊_换装前.png` / `换装后.png`）
> 快速看图：直接打开同目录单文件 **`效果图预览.html`**（所有 7 张 9:16 效果图已 base64 内嵌，支持「三态切换」「买前原装/装扮原地对比切换」，断网可独立打开）

---

## 一、给用户拍板的 4 个待定项（附本版推荐）

本版效果图已按推荐项先行出图，避免抽象文字选型；如需改用备选，只在对应节点切配置或样式：

| # | 待拍板项 | 本版效果图采用（推荐） | 备选方案 | 影响面 |
|---|---|---|---|---|
| 1 | **方案选型（B vs A）** | **方案 B「同一皮肤多套装扮」**：原皮卡下出「装扮」切换条 + 4.2s 游戏内换装过场 + 买前对比预览 + 俱乐部回退到原皮 | 方案 A（照抄黑金单建平级皮肤行，无装扮页签与过场，1~2 人天保底） | 程序 6~8 人天（与打飞艇排期协调）；未赶上可平滑降级 A |
| 2 | **装扮给不给属性** | **建议 +0（纯外观装扮，不与原皮叠加）**；效果图属性栏明确标注「待拍板（建议 +0）」 | 给小额叠加属性（或照黑金复刻原皮属性） | 仅填 `HeroSkin` 配置表，服务端零改动 |
| 3 | **要不要先拥有原皮（至尊皮）** | **建议要求先拥有至尊皮**（呼应「给深度付费皮肤加新权益」）；礼包弹窗购买钮上方已预留带锁提示位 | 不设门槛（照黑五哈妮黑金，任何玩家可直购） | 具体走 `ShowReq` / `ActvOnline` 还是 `Pack` 购买条件：**待 Codex 查** |
| 4 | **价位 & 底皮选型** | 暂照黑五黑金 **$49.99 单包（限购 1）**，底皮示例用圣诞至尊「冰雪女王·爱莉希雅」 | $19.99~$29.99 权益附加价，或选覆盖广的史诗皮拉人数 | 礼包加赠数量另走 `x3-numerical-design` 数值重算 |

> **布局备选说明**：英雄详情-皮肤页中，「装扮」条本版推荐摆在**皮肤卡列表正上方（与顶部现役「传说/至尊」页签解耦）**，好处是不遮角色头冠、未来扩到 3~4 套装扮不拥挤、视觉直连下方选中的皮肤卡；备选摆法为紧贴顶部「传说/至尊」下方做双层胶囊。

---

## 二、真机打底来源与缺失说明

严格遵守「X3 真机截图打底、仓内真机 Sprite 拼装、不脑补控件与数值」口径：

| 页面 | 使用的 X3 真机底图 / 仓内原生素材 | 缺失说明 |
|---|---|---|
| **英雄详情-皮肤页** (`01a/01b/01c`) | 真机实拍 `节日黑金皮肤礼包_20261031\Unity接入验收_20261031\实机证据\final_skin_selection.jpg`（1080×1920，顶栏/藏UI钮/底栏/取消钮/使用钮框架）；仓内原生 Sprite：`HeroNew\img_heros_tab_advance_*`（传说/至尊胶囊）、`Common\Shared\img_cm_lock.png`、爱莉希雅现役实卡 `Role_C_40_Skin02/03/04.png`、`Skin\img_heros_card_skin_bg3/title3`、`Skin\img_heros_card_skin_frame_liuliu_101402` & `title_supreme_liuliu`；红底斗士兵种旗取自 `UI-05` 实图 | **缺 1 张真机图**：KB 中未找到「`UIHeroInfo` 皮肤选择页同时展开 `传说/至尊` AdvanceTab」的现役真机截图（仅找到等级主页带 AdvanceTab 的 `UI-05` 与皮肤页无 AdvanceTab 的 `final_skin_selection.jpg`）。已按 `UIHeroInfo.Skin.cs:836-848` 代码实值与仓内原生 Sprite 精确还原位置与色值 |
| **换装过场分镜** (`02`) | 格 1 / 格 5 直接使用定稿概念图 `冰雪女王_至尊_换装前.png` & `换装后.png`；格 2 / 格 3 / 格 4 由 **GRFal Gemini (`model=gemini`)** 锚定换装前后双参考图生成，无文字直出后叠加 PIL 真字与时间轴 | 属方案 B 新增表现资产，现役无同款 3~5s 游戏内过场截图 |
| **装扮直购礼包弹窗** (`03`) | 真机实拍 `节日黑金皮肤礼包_20261031\交付_头像预览紧凑品质底_20261031\popup_cn_end.jpg`（1080×1920，完整保留现役黑金卷轴框、关闭钮、倒计时条、额外加赠区、`$49.99` 购买钮）；换装视频主体关键帧由 **GRFal Gemini (`model=gemini`)** 延用黑金手办展台叙事生成 | 「额外加赠」3 格图标沿用黑金实机图占位，正式加赠道具与数量待数值表定稿；「需先拥有至尊皮」提示条为方案 B 新增控件位 |
| **买前预览对比** (`04a/04b`) | 真机实拍 `节日黑金皮肤礼包_20261031\Unity接入验收_20261031\实机证据\preview_final_preflight.jpg`（1080×1920，完整保留顶栏/虚化地图底/属性加成区/绿色确认钮）；换装前后立绘经 GRFal `remove_background` 抠图后同像素坐标对齐；顶部原装/装扮胶囊复用仓内 `img_heros_tab_advance_*` | 现役 `UIHeroSkinPreview` 无切换页签，本版新增的「原装（至尊）/ 圣诞装扮」胶囊与对比提示为方案 B 新增控件 |

---

## 三、交付效果图清单与逐张还原说明（含现役 Prefab / 控件对应）

所有最终成图位于 `frames\`（统一 1080×1920，9:16 竖屏）；过程稿（GRFal 原图、抠图、合成脚本、任务状态）统一存 `D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\英雄换装_效果图_20261124\`。

### 1. 英雄详情-皮肤页（三态：`01a` / `01b` / `01c`）
- `frames/01a_英雄皮肤页_装扮未拥有.png`
- `frames/01b_英雄皮肤页_装扮已拥有.png`
- `frames/01c_英雄皮肤页_装扮穿戴中.png`

**还原说明（对应现役 Prefab 与代码）**：
- **现役 Prefab**：`Assets/Res/UI/Prefab/Role/UIHeroInfo.prefab` + 子卡 `Assets/Res/UI/Prefab/Role/UIHeroSkinTemplate.prefab`
- **现役代码**：`UIHeroInfo.Skin.cs`（`RefreshSelectHeroSkinView` `:357`、`RefreshSkinAdvanceTab` `:481`、`OnBtnSkinChooseTrigger` `:749`、`OnBtnSkinGetTrigger` `:778`）+ `UIHeroSkinUnit.cs`（`Refresh` `:53`、`RefreshOnUse` `:109`、`RefreshLocked` `:114`、`RefreshSelected` `:119`）
- **真机原样保留**：顶栏 `英雄信息`+资源条、左上藏 UI 钮 `BtnHideUI`、顶部两档进阶页签 `Root/Animation/AdvanceTab`（`传说`/`至尊`，沿用 `img_heros_tab_advance_*` 与 `SkinTabTextSelectedColor(48,26,6)` / `SkinTabTextNormalColor(205,214,224)`）、右侧属性条 `SkinInfo`（`mTextSkinName` + `mUICommonAttribute`）、底部横向列表 `SkinList`（`mLoopScrollSkin`）、底部 `BtnCancel`（取消）与返回底栏。
- **方案 B 新增改动**：
  1. **客户端关系小表**：新增 `HeroSkinOutfit`（仿 `HeroSkinRankCard`，禁往 `HeroSkin` 表尾加列），记录装扮 ID → 原皮 ID / 排序 / 装扮名 / 过场视频 DK。
  2. **卡片聚合与角标**（`UIHeroSkinTemplate`）：装扮行配 `IsHide=1` 不独立成卡，在所属原皮卡左上挂「`2套装扮`」角标；预览或穿戴某套装扮时，复用现役 `UIHeroSkinUnit.Refresh(cfgID, displaySkinCfgID)` 机制更新卡面与 `OnUse`（「使用中」绿条）。
  3. **独立装扮条 `OutfitTab`**：建议挂在 `HeroSkin` 下位于 `SkinList` 上方，复刻 `TabGroupController` + `img_heros_tab_advance_*` 胶囊样式，支持 N 套装扮横向扩展，与顶部 `AdvanceTab` 完全解耦；当前实际穿戴的装扮显示绿点，未拥有装扮挂现役锁图 `img_cm_lock.png`。
  4. **三态按钮切换**：
     - 未拥有（`01a`）：`mBtnSkinGet` 显示「获取」（点击跳转直购换装礼包；具体按钮换色 Sprite 与跳转入参 **待 Codex 查**）。
     - 已拥有未穿戴（`01b`）：`mBtnSkinChoose` 显示现役绿「使用」，点击发 `HeroChangeDressReq` 并播 4.2s 换装过场。
     - 穿戴中（`01c`）：卡片亮 `mGoOnUse`「使用中」，建议将右下按钮置灰为「使用中」防重复播过场（现役仍显示绿「使用」，是否改置灰可随开发定）。

### 2. 换装过场分镜（`02_换装过场分镜_4.2s.png`）
- `frames/02_换装过场分镜_4.2s.png`

**还原说明（对应现役 Prefab 与代码）**：
- **5 格时间分配（总 4.2s）**：格 1 原装起势 `0.6s`（0.0–0.6s）→ 格 2 霜星启阵 `0.8s`（0.6–1.4s）→ 格 3 织锦重塑 `1.0s`（1.4–2.4s）→ 格 4 冰棱落定 `1.0s`（2.4–3.4s）→ 格 5 圣诞装扮定格 `0.8s`（3.4–4.2s）。
- **现役播放链复用**：`UIHeroInfo.Skin.cs` 在 `OnBtnSkinChooseTrigger`（`:749`）成功切换至新装扮时，在现有立绘承载位（`mGoClubVideoRoot` 或新增 `OutfitTransitionVideoRoot`）调用 `RVideoPlayer.PlayEmbedVideo`（复用 `UIBlackGoldSkinPack.cs:245-257` 写法，但 `m_IsLoop = false`），播完或点击跳过后自动回落 `UIHelper.ShowHeroSpine` 播放圣诞装扮 7.7s SBS 循环。
- **视频承载节点精确层级与跳过遮罩冲突检查**：**待 Codex 查**。

### 3. 装扮直购礼包弹窗（`03_装扮直购礼包弹窗.png`）
- `frames/03_装扮直购礼包弹窗.png`

**还原说明（对应现役 Prefab 与代码）**：
- **现役 Prefab**：`Assets/Res/UI/Prefab/Package/UIBlackGoldSkinPack.prefab`（弹窗与节日页签共用）
- **现役代码**：`UIBlackGoldSkinPack.cs`（`Pack.UIType = 8`，`BlackGoldSkinPackLayout.Apply` `:426`）
- **现役节点一一对应**：
  - 标题卷轴 `Root/Top/Title` + `TitleBg`（改文案「圣夜冰雪换装礼包」）
  - 关闭钮 `Root/Return`、倒计时通栏 `Root/Top/Time/text_time`
  - 9:16 换装视频窗 `Root/VideoRoot` + `Root/VideoPoster` + `Root/VideoHitArea`（配 `Pack.RoleImg` = 20~28s 换装视频 DK、`Pack.MainBg` = 首帧封面 DK）
  - 左上角标 `DyeBg`：文案改「换装」（延续黑金样式，不做成打折角标）
  - 左下圆形头像 `Root/BtnPreviewSkin/Avatar`（点击进 `UIHeroSkinPreview` 对比模式，文案改「预览对比」）
  - 右下加赠区 `Root/BonusItems`（复用 `ItemUnitView`；图示道具为黑金实机占位，正式数量另走数值）
  - 底部购买钮 `Root/Btn/UIBtnPurchase`（暂照 `$49.99` + 500 累充积分展示）
- **方案 B 新增改动**：
  - 在 `BonusItems` 与 `UIBtnPurchase` 之间上移视频区/加赠区约 44px，腾出 `50px` 高的**「需先拥有至尊皮」前置提示条**（带 `img_cm_lock.png` 锁图标）。
  - 玩家未拥有原至尊皮时，礼包购买拦截/可见性应配置在 `ShowReq`、`ActvOnline` 还是 `Pack` 购买校验字段：**待 Codex 查**。

### 4. 买前预览对比（`04a` / `04b`）
- `frames/04a_预览对比_原装态.png`
- `frames/04b_预览对比_装扮态.png`

**还原说明（对应现役 Prefab 与代码）**：
- **现役 Prefab**：`Assets/Res/UI/Prefab/Role/UIHeroSkinPreview.prefab`
- **现役代码**：`UIHeroSkinPreview.cs`（`RefreshView` `:68`、`UIHelper.ShowHeroSpine` `:76`、`mAttribute.Refresh` `:81`）
- **真机原样保留**：顶栏「皮肤预览」、`mUIHeroName`（`传奇` + 斗士兵种旗 + 名称 + 称号）、虚化世界地图暗背景、底部属性加成区 `mGoSpEffect` / `mAttribute`、底中绿色确认按钮。
- **方案 B 新增改动**：
  - 在 `mUIHeroName` 正下方新增 `TabGroupController` 胶囊切换条（复用 `img_heros_tab_advance_*`），两档为「`原装（至尊）` / `圣诞装扮`」。
  - `UIHeroSkinPreviewData` 扩展可选装扮列表（或按 `HeroSkinOutfit` 反查所属原皮自动带出原装态），切换时直接重调 `UIHelper.ShowHeroSpine(targetSkinID, ...)` 原地无缝切换，并同步刷新下方属性与变更摘要。
  - `UIHeroSkinPreview.prefab` 内 `mGoHeroSkinSkill1` 与 `ObtainHeroBtn` 在带对比页签时的纵向避让坐标：**待 Codex 查**。

---

## 四、产出与过程稿路径索引

- **最终交付目录**：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_效果图_20261124\`
  - `README.md`（本说明）
  - `效果图预览.html`（单文件交互式预览，全图 base64 内嵌）
  - `frames\01a_英雄皮肤页_装扮未拥有.png`
  - `frames\01b_英雄皮肤页_装扮已拥有.png`
  - `frames\01c_英雄皮肤页_装扮穿戴中.png`
  - `frames\02_换装过场分镜_4.2s.png`
  - `frames\03_装扮直购礼包弹窗.png`
  - `frames\04a_预览对比_原装态.png`
  - `frames\04b_预览对比_装扮态.png`
- **过程稿目录**（未叠字原图、抠图、GRFal 任务记录、合成脚本）：`D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\英雄换装_效果图_20261124\`
- **合规自查**：本次仅只读查阅 X3 客户端代码与素材，未改动任何 git 仓库、未提交/推送、未上传外部服务；所有 AI 生图仅使用 GRFal `gemini` 模型（未调用 `gpt`），全部界面中文均经 PIL 真字合成并逐张目视核验。
