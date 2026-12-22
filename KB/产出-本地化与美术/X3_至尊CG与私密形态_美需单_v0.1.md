---
tags: [kind/美术清单, domain/外显, proj/X3, year/2026-09]
updated: 2026-09-10
status: 草稿 v0.1（未提单、未并台账）
---

# X3「至尊专属 CG」＋「私密时刻（内衣形态皮肤）」· 美需单 v0.1

> **状态：草稿，尚未提单、尚未并入台账。** 拍完 §四待拍板项再走过单流程。
> 需求源＝`KB\产出-交互原型\X3_英雄系统\周年限定品质方案\X3_私密时刻_系统设计方案_v0.1.md` §二（私密形态）／§6.1（至尊 CG）
> 上位决策＝同目录 `私密时刻_决策记录_20260910.md`
> 台账归口＝`KB\产出-本地化与美术\X3_9-12月美需缺口盘点_20260904.md`（本单建议并入方式见 §六）

## 结论先行（三句）

1. **本单 9 个资源项里没有一件要提给美术组** —— 全部是 `[自产]`（AI 管线：视频／人物主稿／背景／图标），不占美术组排期，只占我们自己的产能。
2. **真要出的图只有 6 件**（＋1 件待确认要不要做），另 2 件是复用现役、不出图。私密形态的「立绘／英雄卡／头像」三件走 `hero_skin_derive.py` 从主稿派生，**不单独开单**。
3. **最贵的一件是至尊 CG**（25–35s 叙事短片，要拆分镜逐段生成再拼）。建议**先做一支验证工时**，别一上来写进「每月一支」的常态清单。

---

## 一、单子总表（过单用 · 一行一个资源项）

> 归属：`[自产]`＝AI 管线自己出，不进美术组排期 · `[美术]`＝提给美术组
> 状态：⬜未排 · ⏳在产 · ✅完成 · ♻️复用现役不出图 · ⏸待确认

| # | 资源项 | 归属模块 | 主题／角色 | 规格 | 数量 | 优先级 | 状态 |
|---|---|---|---|---|---|---|---|
| **A1** | **至尊专属 CG 正片** | 至尊 CG | 试点＝凌霜·鎏金纪年至尊（**待确认**，见 §三） | 1000×1600 实底 mp4，25–35s | 1 支／款 | **P0** | ⬜未排 `[自产]` |
| **A2** | **CG 收尾定格帧（主视觉／分享图）** | 至尊 CG | 同 A1 | 1000×1600 RGB PNG | 1 张／款 | **P0** | ⬜未排 `[自产]` |
| A3 | CG 回放入口图标 | 至尊 CG | 通用（不按皮出） | 待确认 | 1 张 | P2 ○建议 | ⏸ 待确认要不要做 `[自产]` |
| **B1** | **基础私密 · 内衣版人物主稿** | 私密形态 | 试点皮待定（万圣新皮／传说返场） | 透明底主稿 1152×2048 | 1 张／款 | **P0** | ⬜未排 `[自产]` |
| B2 | 至尊私密 · 内衣版人物主稿 | 私密形态 | 至尊档（试点跑通后） | 同 B1 | 1 张／款 | P1 | ⬜未排 `[自产]` |
| B3 | 至尊私密 · 独立界面背景 | 私密形态 | 至尊档 | 1080×1713 RGB PNG | 1 张／款 | P1 | ⬜未排 `[自产]` |
| **B4** | **「私密钥匙」道具图标** | 私密形态 | 通用道具，一次出全款复用 | 256×256 RGBA ≤100KB | 1 张（全局） | **P0** | ⬜未排 `[自产]` |
| B5 | 私密形态 · 皮肤列表边框 | 私密形态 | — | 271×340 RGBA | 0 | — | ♻️ 复用本体品质框，不出图（待确认） |
| B6 | 私密形态 · 典藏标签 | 私密形态 | — | 198×72 RGBA | 0 | — | ♻️ 复用本体标签，不出图（待确认） |

**合计 9 项＝6 件确定要出图 ＋ 1 件待确认 ＋ 2 件复用不出图。全部 `[自产]`。**

---

## 二、逐条展开（给执行看）

### A1 · 至尊专属 CG 正片

| 项 | 内容 |
|---|---|
| **是什么** | 有剧情的叙事短片，撑至尊档的「值这个价」的观感。**不是**入场演出、**不是**互动反馈——现役 `HeroSkin[20] DK_皮肤视频` 是几秒的入场 SBS，装不下叙事 |
| **尺寸** | **1000×1600**（竖屏定尺）。依据＝现役互动**非 SBS** 原片实测：`RoleF1043_104303_interact_drink.mp4` ＝1000×1600 / 12.04s、`RoleF1014_101402_interact_drink.mp4` ＝1000×1600 / 8.04s。⚠️ 同名 `_sbs` 版是 1216×1080（左右拼 RGB+Alpha），**CG 走非 SBS 那一版的规格** |
| **格式** | **H.264 实底 mp4，无 Alpha，不做 SBS**。叙事 CG 有完整背景，做 SBS ＝白白翻倍体积与渲染开销 |
| **时长／结构** | 25–35s，3–5 个分镜：**空镜起 → 人物戏 → 主题定格收**。收尾定格帧即 A2 |
| **码率／体积上限** | **建议 ≤3 Mbps ⇒ 30s 成片 ≤12MB**（待程序确认，见 §四.5）。两个现役锚：海妖剧情 CG `Res/Video/DownloadVideo/SirenDungeonVideo/Kraken_Asteria_CG_*.mp4` ＝720×960 / 8–12s / **0.9–1.5 Mbps**；互动非 SBS 原片 104303 ＝**6.0 Mbps**（9.0MB/12s）、101402 ＝**1.4 Mbps**（1.4MB/8s）。⚠️ 若照 104303 的 6 Mbps 出，30s 就是 **22MB 一支**，一月一支会很快撑爆包体 |
| **命名** | `RoleF<英雄ID>_<皮肤ID>_supremecg.mp4` ⇒ 试点件＝**`RoleF1043_104303_supremecg.mp4`**。<br>⚠️**前缀必须保持 `RoleF<英雄ID>_<皮肤ID>_`**：`AssetBundleCollect.cs`（L114/L126/L182-185）对 `Assets/Res/Video/HeroClubVideo` 目录按「**第 2 个下划线之前的前缀**」分 AB，命名 `x3.video.{prefix}.ab`。沿用前缀 ⇒ 与该皮的互动视频进同一个 `x3.video.RoleF1043_104303.ab`，按需下载；改名就会另起一个 bundle |
| **落点** | 首选 `C:\x3-project\client\Assets\Res\Video\HeroClubVideo\`（跟随上面的 AB 分组）。<br>备选 `Res\Video\DownloadVideo\`（海妖剧情 CG 的落点，纯下载资源）。**二选一待程序拍**，见 §四.5 |
| **DK** | 需程序在 `Hero__HeroSkin.tsv` **新增一列 `DK_至尊CG`**（现表 32 列，无此列，已实查）。DK 名建议 **`DK_video_frost_skin03_supremecg`**，体例对齐现役 `DK_video_frost_skin03_entrance_sbs`（该皮 `[20] DK_Video` 的实值）。<br>☠ **DK 两处都要写**（`Display_*` 不带 `DK_` 前缀 ＋ `Path_*` 带前缀），只写 Path 会被 Unity「生成dk」静默清掉。注册走 `KB\方法论\tools\x3_dk_register.py` |
| **参考图** | ①`_references\竞品_恋与深空_CG空镜分镜_20260910.png` —— 证明是**分镜叙事**（红雾城市俯瞰空镜）不是立绘转场，空镜段照这个密度做<br>②`_references\竞品_恋与深空_角色CG回放页_20260910.png` —— 回放页形态（NEW 角标／星级／皮肤名／播放控制条／分享钮）<br>③风格锚＝该皮现役件：`Res\UI\Spirits\Skin\img_heroclub_frost_104303_interact_frame_bg.png`（1000×1600 RGB）与三张 `..._interact_{drink,whisper,intimate}_locked_firstframe.png` |
| **降本手法（照做）** | **背景固定，只让人物与镜头动** —— 一张背景主稿撑一个分镜，比全场景运镜省得多。竞品那条也是固定背景板＋人物戏 |
| **验收要点** | ①分辨率精确 1000×1600，**不出多分辨率版**（播放层＝定尺居中播＋四周黑边，不做全屏自适应）<br>②实底、无 Alpha 通道<br>③时长落在 25–35s、分镜 3–5 段、末帧是可当分享图的定格<br>④体积在上限内<br>⑤分镜之间的人物形象／服饰／配色一致（拆段生成最容易在这里穿帮） |
| **☠ 避坑** | **`reference_x3_hero_skin_video_production` 那套「半透明只看源片幕布饱和度 ≥80%／色键禁并发」的规律在这里不适用** —— 那是给 SBS 抠像用的，本单实底不抠像，省掉一整道工序。<br>同理：实底资产**禁跑 `remove_background` / `verify_transparency`**，派 media-worker 时要在 notes 里写死，否则 worker 按透明硬规则把背景抠坏 |

### A2 · CG 收尾定格帧（主视觉／分享图）

| 项 | 内容 |
|---|---|
| **是什么** | CG 末帧的定格画，同时是该皮的主视觉，直接当分享图用 |
| **尺寸／格式** | **1000×1600 RGB 实底 PNG**。锚＝`img_heroclub_frost_104303_interact_frame_bg.png`（1000×1600 RGB / 2149KB）、`img_heroclub_frost_104303_interact_drink_locked_firstframe.png`（1000×1600 RGB / 1817KB） |
| **命名** | `img_heroclub_<角色>_<皮肤ID>_cg_poster.png` ⇒ 试点件＝**`img_heroclub_frost_104303_cg_poster.png`**（体例照现役 `img_heroclub_frost_104303_interact_frame_bg.png`） |
| **落点** | `C:\x3-project\client\Assets\Res\UI\Spirits\Skin\` |
| **DK** | `DK_img_heroclub_frost_104303_cg_poster`，ns＝**UI**（同目录现役件全走 UI ns） |
| **验收要点** | ①与 A1 末帧逐像素同构（不是另画一张）②主体居中、四周留安全边（分享图会被各平台裁）③体积对齐现役件量级（≤2.5MB） |

### A3 · CG 回放入口图标 ⏸待确认

| 项 | 内容 |
|---|---|
| **是什么** | 英雄界面里那个「重看 CG」的常驻入口。方案 §6.1 建议**入口做成竞品那种可重播的回放页，并且天然也是私密形态与互动的统一收纳位，别为 CG 单开页面** |
| **为什么标待确认** | 播放器本身＝视频组件＋黑底＋跳过钮，**无自研**；但「入口长什么样」还没有交互稿，规格（尺寸／落点／是否复用现有互动入口按钮）无从落。**等交互定了再开这一条**，现在开＝返工 |
| **参考图** | `_references\竞品_恋与深空_角色CG回放页_20260910.png` |

### B1 · 基础私密 · 内衣版人物主稿

| 项 | 内容 |
|---|---|
| **是什么** | 一张内衣版白底／透明底人物主稿。**这是唯一要画的一张** —— 立绘／英雄卡／头像三件由 `hero_skin_derive.py` 从它派生，不单独开单 |
| **尺寸／格式** | 主稿 **1152×2048 透明底 PNG**（AI 出图默认白底，先过 `remove_background` 抠真透明）。★**人物要尽量占满画幅、别留大片白边** —— 头像 256×256 是脸部裁切后放大的，脸在主稿里的原始像素直接决定糊不糊。人物占画幅 ~95%（bbox 高 ≈1947/2048）时脸够清晰、免超分 |
| **派生产物（脚本自动，不占美术工）** | `hero_skin_derive.py`（`C:\ADHD_agent\_global_backup\claude-snapshot\skills\x3-media\scripts\hero_skin_derive.py`）出三件，实测规格与现役件一致：<br>· 立绘 `Role_F_<hero>_Skin<n>.png` **1024×1536 RGBA** → `Res\UI\Spirits\Role\FullLength\`（锚：`Role_F_43_Skin03.png` 1024×1536 / 1444KB）<br>· 英雄卡 `Role_C_<hero>_Skin<n>.png` **308×420 RGBA** → `Res\UI\Spirits\Role\HeroCard\`（锚：`Role_C_43_Skin03.png` 308×420 / 274KB）<br>· 头像 `Img_C_H_<hero>_Skin<n>.png` **256×256 RGBA** → `Res\UI\Spirits\Role\Character Portraits\`（锚：`Img_C_H_43_Skin03.png` 256×256 / 117KB）<br>⚠️ `<hero>` 是**英雄短号**不是四位 ID（凌霜 Group=1043 → 资产名用 `43`）；`Skin<n>` 序号**随皮肤 ID 编号规则定，见 §四.4，未拍前命名不能落** |
| **参考图** | ①本体皮的现役立绘（同英雄同姿态，保证是「同一个人换了身」）②尺度锚＝现有互动第二／三层（耳语、亲昵）的既有线 |
| **验收要点** | ①真透明（`Image.getchannel('A').getextrema()[0] < 255`；gpt「透明底」常是假透明＝RGB 画浅灰／棋盘底）②人物占画幅 ≥93%③与本体皮同一角色识别度（发型／五官／配饰延续）④**尺度不越现有互动第二／三层的线，出图前先过一次内部确认**（涉及商店审核） |
| **☠ 避坑** | 派生脚本的两个已知调参坑：头顶有大件（帽子／高发饰）的角色 `--head-ratio` 默认 0.155 会切到下巴以下，**按 0.19 起步再目检**；英雄卡 `--card-body-ratio` 默认 0.42 偏大会左右留白并把伸出的手切成悬空碎片，**0.34 才对齐现役卡** |

### B2 · 至尊私密 · 内衣版人物主稿

规格／落点／验收**与 B1 完全相同**，区别只在「挂在至尊档、与基础私密是两款不同的画」。
至尊私密＝ B2 ＋ B3 共 **2 张主稿**，基础私密＝ B1 共 **1 张**；定价规则 ≈2 倍就是从这个 2:1 来的。

### B3 · 至尊私密 · 独立界面背景

| 项 | 内容 |
|---|---|
| **是什么** | 皮肤界面的固定背景（`HeroSkin[24] DK_Background`）。用户要求**与至尊主题主页背景是两张图**，不共用 |
| **尺寸／格式** | **1080×1713**（⚠️**不是** 1000×1600）。实测两件现役全一致：`img_heros_card_skin_bg_frost_104303.png` 1080×1713 **RGB** / 2284KB、`img_heros_card_skin_bg_liuliu_101402.png` 1080×1713 **RGBA** / 3753KB。⇒ 尺寸统一、通道两件不一致，**按 RGB 实底出即可**（背景不需要透明） |
| **命名** | `img_heros_card_skin_bg_<角色>_<私密皮肤ID>.png`（体例照上面两件现役） |
| **落点** | `C:\x3-project\client\Assets\Res\UI\Spirits\Skin\` |
| **DK** | `DK_img_heros_card_skin_bg_<角色>_<私密皮肤ID>`，ns＝UI |
| **参考图** | ①格式／构图锚＝`img_heros_card_skin_bg_frost_104303.png`（现役至尊背景）②主题锚＝该皮的至尊主背景（要「同一世界观的另一个房间」，不是换配色） |
| **验收要点** | ①1080×1713 精确②**中央区够干净**——立绘会压在上面，中间不能有强对比装饰（判据是「叠前景读不读得出」，不是绝对明度）③体积 ≤3.8MB（对齐现役量级） |

### B4 ·「私密钥匙」道具图标

| 项 | 内容 |
|---|---|
| **是什么** | 解锁私密形态的通用道具图标。**一次出，全款复用**（钥匙是通用道具，不按皮出） |
| **尺寸／格式** | **256×256 RGBA ≤100KB**。锚＝`Res\UI\Spirits\ItemIcons\icon_global_anniv_interact_token.png`（256×256 RGBA / 101KB，金绳月桂环＋珐琅盘心＋底部缎带） |
| **命名** | `icon_global_<主题>_intimate_key.png`（⚠️「私密钥匙」是暂名，本地化定稿前不进 Text 表；文件名主题词等命名定稿再落） |
| **落点** | `C:\x3-project\client\Assets\Res\UI\Spirits\ItemIcons\` |
| **DK** | 配 `Item.DK_Icon`。☠**道具图标走 `Path_Item`，活动图标走 `Path_Activity`**，两套独立 namespace，填错整个不显示。<br>☠**配 Item 时同步确认图标 DK 真存在** —— 月影华裳踩过：`DK_Icon` 写了名字但 Display/Path 两处都是 0、png 从没做，锁浮层道具行图标位空白，**不报错不白屏只显示空白，导表也不拦** |
| **参考图** | ①`icon_global_anniv_interact_token.png`（周年互动信物，最近的同位件）②`icon_global_moonveil_token_whisper.png` / `icon_global_moonveil_token_intimate.png`（月影华裳两件，同族） |
| **验收要点** | ①256×256 真透明②**必须过小尺寸可读性检查**：出 100%／50%／33% 三档并排（256→128→85），**最小档下主体剪影读不出＝作废重来**。钥匙这种细长件最容易在小尺寸糊成一根棍，宁少而清楚别多而糊 |

### B5 / B6 · 复用件，不出图

| # | 件 | 现役锚 | 说明 |
|---|---|---|---|
| B5 | 皮肤列表边框 `HeroSkin[19]` | `img_heros_card_skin_frame_frost_104303.png` 271×340 RGBA / 47KB；通用件 `img_heros_card_skin_bg2.png` 271×340 / 69KB | 方案 §2.1 定：私密形态**复用本体品质框**，不出新图。若后续要给私密单独一个框，规格照 271×340 RGBA |
| B6 | 典藏标签 `HeroSkin[17]` | `img_heros_card_skin_title_supreme_frost.png` 198×72 RGBA / 27KB；通用件 `img_heros_card_skin_title1~7.png` | 同上，建议复用本体标签。**待确认**是否要一个「私密」专属标签 |

---

## 三、首批范围建议

### 至尊 CG 试点 —— 建议挂 **凌霜·鎏金纪年至尊 104303**（与用户口径一致，仍标待确认）

**支持的事实（全部实查）**：

| 判据 | 凌霜 104303 |
|---|---|
| 是否已上线 | ✅ 已随 W1 跨服榜 2010 跑通（`AdvanceFromSkinID=104302`、`AdvanceCost=5304311\|5304312\|82012`、`IsHide=1`） |
| 至尊三件套资产是否齐 | ✅ 齐：专属列表框 `img_heros_card_skin_frame_frost_104303.png`、专属背景 `img_heros_card_skin_bg_frost_104303.png`、专属典藏标签 `img_heros_card_skin_title_supreme_frost.png`、专属头像框 `Img_Player_AvatarFrame_anniv_frost_supreme.png` |
| 有没有可直接对照的画风锚 | ✅ 有：互动背板＋三张锁定首帧全是 1000×1600 RGB，**和 CG 同尺寸同实底**，出 CG 时的构图／配色可 1:1 对齐 |
| 有没有同尺寸的现役视频可对码率 | ✅ 有：`RoleF1043_104303_interact_{drink,whisper,intimate}.mp4` 三支非 SBS 原片，全 1000×1600 |
| 派生三件在不在 | ✅ 在：`Role_F_43_Skin03` / `Role_C_43_Skin03` / `Img_C_H_43_Skin03` |

**另外两个候选，各自的问题（**不替用户拍板**，供对比）**：

| 候选 | 优点 | 问题 |
|---|---|---|
| 柳柳·盛宴礼服至尊 101402 | 资产同样齐（背景／框／标签／三层互动视频全在），且 **W3 09-18 才开**，CG 可以「随皮同时上」而不是补发 | 09-18 开，**CG 排不进去**（25–35s 分镜片从零到成片不是一周的事）；赶工＝质量赌博 |
| 万圣至尊（阿迪娜 1022／夜玫瑰 1042） | 10-13 才上线，时间上「新皮＋新 CG 同时亮相」最漂亮 | 🔴 **资产还没齐**：阿迪娜只有首帧 FINAL，尾帧／转身视频／派生三件全未开工；夜玫瑰首帧还要按体型口径重出。CG 依赖人物定稿，**上游未定＝下游一定返工**（见 `_剩余美术清单_20260910.md` A／B 两节） |

**⇒ 建议**：凌霜 104303 作试点，**理由是它是唯一"上游全部冻结"的一款** —— 试点的目的是核实际工时，不是赶上线；挂一款还在改的皮，测出来的工时不作数。**但挂哪款皮是商业决定（已上线皮补 CG＝无新增付费点），标为待确认，请用户拍。**

### 私密形态首批

方案 §3.1 定的试点结构是「本体 $99.99 ＋ 专属私密解锁 $99.99」，**试点挂哪款皮（10 月万圣新皮／传说返场）尚未拍**（决策记录 §6.1）。
⇒ 美术侧首批 ＝ **B4 私密钥匙图标（与挂哪款皮无关，可立即开工）** ＋ **B1 一张基础私密主稿（等试点皮拍板）**。
B2／B3 属至尊档，按方案「试点跑通后再做」排在 P1。

---

## 四、待拍板项（**未填死，等拍**）

| # | 待拍 | 挡着什么 | 本单倾向 |
|---|---|---|---|
| 1 | **至尊 CG 试点挂哪款皮** | A1／A2 无法开工 | 建议凌霜 104303（理由见 §三），**不替用户定** |
| 2 | **CG 定尺分辨率是否就用 1000×1600** | A1／A2 的规格 | 建议就用 1000×1600（＝现役互动非 SBS 原片实测值，全机型定尺居中＋黑边） |
| 3 | **节奏：每月一个至尊坑 ＝ 每月一支 CG？** | 要不要写进常态清单 | 建议**先做完第一支核实际工时再定**，别提前承诺月更 |
| 4 | **私密形态皮肤 ID 编号规则**（本体+50 如 104352／还是组内顺延 104304） | 🔴 **卡住 B1 派生三件的文件名** —— 现役命名是 `Role_F_43_Skin03` 这种 `Skin<n>` 序号，ID 规则不定就不知道该叫 `Skin04` 还是别的；名字错了要连 DK 一起返工 | 建议组内顺延（104303→104304 ⇒ `Skin04`），与现役 `104302→Skin02 / 104303→Skin03` 的对应关系一致；**需程序确认无冲突** |
| 5 | **CG 落点目录与体积上限** | A1 落库 | 落点：`HeroClubVideo/`（跟随该皮 AB 分组，`AssetBundleCollect.cs` 按前缀分 `x3.video.{prefix}.ab`）vs `DownloadVideo/`（海妖剧情 CG 的落点）。上限：建议 ≤3 Mbps／30s ≤12MB —— 照 104303 现役的 6 Mbps 出，一支就 22MB。**需程序拍** |
| 6 | **CG 回放入口要不要单独出图**（A3） | A3 开不开 | 等交互稿；方案倾向「入口＝私密／互动／CG 的统一收纳位」，那就不是单独一张图的事 |
| 7 | **私密形态的列表边框／典藏标签复用还是新出**（B5／B6） | 两条要不要转成出图单 | 建议复用本体，先不出 |
| 8 | **「私密钥匙」正式命名** | B4 的文件名主题词 | 暂名，**本地化定稿前不进 Text 表**；图可以先出，落库文件名等定稿 |

---

## 五、本单未包含

| 项 | 为什么不在本单 |
|---|---|
| **至尊技能／套装作战效果**（方案 §6.2） | 🔴 前置＝战斗与数值评估未过。X3 至今没有任何外显改过技能行为，方案本身建议先走「两层都只给数值」的退一步版本 ⇒ **未过评估不出美需** |
| **私密形态的立绘／英雄卡／头像三件** | 走 `hero_skin_derive.py` 从 B1／B2 主稿派生，脚本自动，不占美术工时（规格已写在 B1 条目里） |
| **三层互动首帧／互动背板／三层互动视频** | 至尊档现役已有（凌霜／柳柳／哈妮三套齐）。私密形态**不新增互动件** —— 方案 §5「私密时刻做多热区／多层互动」已被否决，它就是一张皮肤形态 |
| **专属头像框／专属头衔／至尊套装组件图标×3** | 属「英雄皮配套外显」这一类，台账已有对位单：附录3 **M35「黑五英雄皮 配套外显」**（专属头像框／专属头衔／专属纪念卡／至尊套装组件图标×3／至尊互动界面背景 1000×1600／展示视频＋SBS）。**新皮的配套件按 M35 那条的清单开，本单不重复** |
| **入场展示视频（`[20] DK_Video`）** | 现役每款皮已有（如 `DK_video_frost_skin03_entrance_sbs`），且属 20 类清单第 10 类「展示视频＋SBS」，随皮走不随 CG 走 |
| **私密钥匙以外的解锁物图标** | 方案只需要一件碎片（钥匙），比至尊那套三件简单 |

---

## 六、建议并入台账的方式

台账＝`KB\产出-本地化与美术\X3_9-12月美需缺口盘点_20260904.md`，过单唯一入口是它的**附录3「10–12 月美术单总表（M01–M38）」**，列结构＝`# | 单名 | 主题一句话 | 归属 | 状态`。

**建议**：
1. 在附录3 末尾**新开一节「至尊线专项（跨月）· M39–M45」** —— 因为本单跨月（CG 试点可能落 9／10 月，私密试点跟着万圣或传说返场走），塞进任一个月份的表都会失真。
2. 编号续用 **M39 起**（M01–M38 已占满，含已关闭的 M22／M23／M24／M38）。映射：A1→M39 · A2→M40 · A3→M41(○) · B1→M42 · B2→M43 · B3→M44 · B4→M45；B5／B6 是复用件不占编号，在备注里带一句。
3. 归属列全部填 **`[自产]`** —— 本单不产生任何提给美术组的单，附录3 的「要提美术组的 5 个 3D 单」结论**不受影响**。
4. 同步改看板生成器数据：`KB\方法论\tools\x3_art_ticket_board_gen.py` 的 DATA（改完重跑一条命令）。
5. 本单的**逐条规格**留在本文件，台账只放「资源项＋主题＋状态」三列颗粒度，别把规格塞回台账。

> ⚠️ 本草稿**未改台账原文件**。以上是建议动作，等 §四拍完再执行。

---

## 附：本单的事实来源（全部实查，可回指）

**配置**
- `C:\x3\gdconfig\tsv\Hero__HeroSkin.tsv` —— 32 列，**无 `DK_至尊CG` 列**（需新增）；104303 行实读：`AdvanceFromSkinID=104302` / `AdvanceCost=5304311|5304312|82012` / `IsHide=1` / `DK_Video=DK_video_frost_skin03_entrance_sbs` / `DK_Background=DK_img_heros_card_skin_bg_frost_104303`；101402 行同构

**视频（ffprobe 实测）**
- `C:\x3-project\client\Assets\Res\Video\HeroClubVideo\RoleF1043_104303_interact_drink.mp4` → **1000×1600**，12.04s，6.0 Mbps，9.0MB
- 同目录 `RoleF1014_101402_interact_drink.mp4` → **1000×1600**，8.04s，1.4 Mbps，1.4MB
- 同目录 `RoleF1043_104303_interact_intimate.mp4` → **1000×1600**，15.0s，6.1 Mbps
- `C:\x3-project\client\Assets\Res\Video\DownloadVideo\SirenDungeonVideo\Kraken_Asteria_CG_*.mp4` → **720×960**，8–12s，0.9–1.5 Mbps（X3 现役唯一的叙事 CG 先例）

**图片（PIL 实测）**
- `Res\UI\Spirits\Skin\img_heros_card_skin_bg_frost_104303.png` → 1080×1713 RGB 2284KB
- `Res\UI\Spirits\Skin\img_heros_card_skin_bg_liuliu_101402.png` → 1080×1713 RGBA 3753KB
- `Res\UI\Spirits\Skin\img_heroclub_frost_104303_interact_frame_bg.png` → 1000×1600 RGB 2149KB
- `Res\UI\Spirits\Skin\img_heroclub_frost_104303_interact_drink_locked_firstframe.png` → 1000×1600 RGB 1817KB
- `Res\UI\Spirits\Skin\img_heros_card_skin_frame_frost_104303.png` → 271×340 RGBA 47KB
- `Res\UI\Spirits\Skin\img_heros_card_skin_title_supreme_frost.png` → 198×72 RGBA 27KB
- `Res\UI\Spirits\Role\FullLength\Role_F_43_Skin03.png` → 1024×1536 RGBA 1444KB
- `Res\UI\Spirits\Role\HeroCard\Role_C_43_Skin03.png` → 308×420 RGBA 274KB
- `Res\UI\Spirits\Role\Character Portraits\Img_C_H_43_Skin03.png` → 256×256 RGBA 117KB
- `Res\UI\Spirits\ItemIcons\icon_global_anniv_interact_token.png` → 256×256 RGBA 101KB

**代码**
- `C:\x3-project\client\Assets\GameMainLogicEditor\Build\AssetBundleCollect\AssetBundleCollect.cs` L114/L126/L182-185 —— `HeroClubVideo` 按「第 2 个下划线之前的前缀」分 AB，命名 `x3.video.{prefix}.ab`
- `C:\x3-project\client\Assets\Scripts\UI\Club\UIHeroClub.InteractLayer.cs` L1105/L1133 —— 互动视频路径回退拼法 `{HeroClubVideoRoot}RoleF{heroID}_{dressCfgID}_interact_{name}_sbs.mp4`

**脚本**
- `C:\ADHD_agent\_global_backup\claude-snapshot\skills\x3-media\scripts\hero_skin_derive.py` —— 派生三件规格与调参坑

**参考图（已归档）**
- `KB\产出-交互原型\X3_英雄系统\周年限定品质方案\_references\竞品_恋与深空_角色CG回放页_20260910.png`
- 同目录 `竞品_恋与深空_CG空镜分镜_20260910.png`
- 同目录 `竞品_恋与深空_套装作战效果分层_20260910.png`（对应至尊技能，本单未包含）

**规范／教训**
- [[reference_x3_art_resource_spec]]（出图后四项核验／尺寸跟复用源对齐）
- [[reference_x3_festival_art_type_checklist]]（20 类清单／规格陷阱／小尺寸可读性）
- [[reference_x3_cosmetic_attribute_chains]]（女仆俱乐部互动全套资产清单与命名规范；HeroSkin 进阶机制）
- [[feedback_pm_artbrief_granularity]]（PM 稿只写资源项＋主题＋状态）
- [[workflow_x3_dk_registration]]（DK 两处都要写）
- ⚠️[[reference_x3_hero_skin_video_production]] —— 那套半透明／色键规律是给 SBS 抠像的，**本单实底 CG 不适用**
</content>
</invoke>
