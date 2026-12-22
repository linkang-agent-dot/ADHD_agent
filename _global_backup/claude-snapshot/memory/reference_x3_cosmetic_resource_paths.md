---
name: x3-cosmetic-resource-paths
description: X3 八大节日外显模块(英雄皮肤/岛屿皮肤/家具/装饰三件套/航迹/头像框/纪念卡/聊天表情)→客户端资源类型+实际文件路径总表，配活动/出美需/判断换皮工作量时查
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9e46b124-6441-4cf7-893a-41b8c4980d42
  modified: 2026-08-07T06:04:40.018Z
---

X3 节日白皮书的 **8 大外显模块**逐一对应到「客户端要哪些资源 + 实际路径」。白皮书本身(`C:\ADHD_agent\KB\产出-数据分析\X3\x3_festival_cosmetics_whitepaper.md`)是变现复盘，**没有资源路径**——下表是交叉 `C:\x3-project\client\Assets\` 实地核对补出来的。判断换皮工作量(3D/动画贵 vs 2D 便宜)、出美需、配活动时查。所有引用都走 DK→GUID 注册(`Res\Config\DisplayKey\Path_*.asset`，配置表写 `DK_` 名不写路径，见 [[reference_x3_client_resources]])。

## ★各模块确认制作方针（2026-07-08 用户拍板）+ 美术版 demo
给美术的可视 demo（图库+制作流程双子页签，已接内网登录）：**https://demo.tap4fun.com/x3_cosmetics_art_demo_fbcc/** ；本地文件 `KB\产出-本地化与美术\X3\外显图库_表情头像框铭牌\X3外显图库_美术制作流程_demo.html`（生成=同目录 `_add_workflow_tabs.py`，基于 8 大模块全集 HTML 注入页签+流程，源图库重跑后再跑它即刷新；登录闸门带 `file:` 豁免，本地双击不受影响）。
| 模块 | 确认方式 |
|------|---------|
| ①英雄皮肤 | 🎬 直接做视频（不再做 Spine，管线见 [[reference-x3-hero-skin-video-production]]） |
| ②主城皮肤 | 🆕 除 Spine 动画岛外全可自产（整岛=低模+512烘焙贴图+水波件，见下②纠错段）；展示视频复用英雄皮肤管线 |
| ③家具 | ♻️ 直接搬运 P2/X2 模型资源（FBX+贴图+prefab 迁移） |
| ④装饰三件套 | 🆕 新做，流程参考 X2 室内场景（[[reference-x2-indoor-furniture-assets]]） |
| ⑤航迹 | ♻️ 直接用 X2/P2 美术资源 |
| ⑤行军皮肤 | 🆕 新做模型需求（FxID 绑航迹成套出） |
| ⑥头像框 | 🆕 新做（2D 规范直出） |
| ⑦纪念卡/⑧表情 | 维持现行 2D 流程 |

## ★外显载体全集 · 配置实数（2026-07-29 逐表核对，做规划/盘投放位先看这张）
| 载体 | 表 | 现有数量 | 备注 |
|---|---|---|---|
| 英雄皮肤 | `Hero__HeroSkin` | 106（**仅 48 款配了获取道具**） | 典藏标签仅 16 款 |
| 头像框 | `Personalize__PersonalizeAvatarFrameCfg` | 96 | |
| 纪念卡 | `MemorialCard__MemorialCard` | 86 | |
| 装饰（**单个**） | `FurnitureDecorate__FurnitureDecorate` | 146 | ⚠️含大量功能性家具(储物箱/小麦袋/肉桶)，真正可当节日投放位的远少于 146 |
| **门头三件套** | `FurnitureSkin__FurnitureSkin` | 44 | col2 类型＝**3横梁(门头)12 / 2墙纸13 / 1地板(底板)17**，带 `DK_门洞资源` |
| 头衔 | `PlayerTitle__PlayerTitle` | 31 | |
| 主城皮肤 | `Skin__Skin` SkinType=1 | 20 | |
| 头像 | `Personalize__PersonalizeAvatarCfg` | 15 | **与头像框是两张表两个位** |
| 航行特效（航迹） | `Skin__Skin` SkinType=2 | 14 | 几乎每节日一款，成熟投放位 |
| 家具皮肤 | `FurnitureDecorate__FurnitureDecorateSkin` | 12 | 单个家具的品质皮肤(青铜/白银/黄金阿米娜雕像)，**带属性 220001 +500/700/1000** |
| 聊天表情 | `ChatEmojyReply__ChatEmojyReply` | 11 | |
| **船只装扮** | — | **无表** | 三处都查过没有：Skin 只有主城/拖尾两型；ShipPartsModification 是养成(升级升星给属性)非外观；i18n「装扮」词条全指家具/岛屿/头衔/酒馆门头。**＝空缺位**（X3 核心视觉主体是船，却只能卖拖尾） |
| 海妖皮肤 | — | 规划中 | 9 月新建 |
- 🪤**命名易混（2026-07-29 用户纠正）**：`FurnitureSkin`(44) **是门头三件套不是家具皮肤**；家具皮肤是另一张 `FurnitureDecorateSkin`(12)。装饰＝单个，门头＝三件套（门头+墙纸+底板）。
- 💡`FurnitureDecorateSkin` 是 X3 内部已跑通的「同一外显分品质、按品质给不同属性」先例（青铜/白银/黄金三档），做"英雄皮肤分品质"提案时可引为内部依据。
- `NationFlagCfg`(745) 是国家标识，不算节日投放位。

## 资源重量速判
前 5 个模块要美术出 **3D/Spine动画/特效**(贵、周期长)，后 3 个只要 **2D PNG**(轻)。

| 模块 | 资源类型 | 重量 |
|------|---------|------|
| ①英雄皮肤 | Spine 骨骼动画立绘 + 头图 | 🔴最重(重绑动画) |
| ②岛屿/主城皮肤 | 3D 建筑模型(FBX+prefab)+场景资产 | 🔴重 |
| ③家具 | 3D 模型(FBX+prefab)+2D icon | 🟡中 |
| ④装饰三件套 | 3D 模型/贴图(横梁/地板/墙纸) | 🟡中 |
| ⑤航迹皮肤 | 拖尾粒子特效 prefab | 🟡中 |
| ⑥头像框 | 2D PNG 256×256 | 🟢轻 |
| ⑦纪念卡 | 2D PNG 卡面 | 🟢轻 |
| ⑧聊天表情 | 2D PNG(图集) | 🟢轻 |

## 逐模块路径(均在 `C:\x3-project\client\Assets\` 下，已实地验证)

### ①英雄晋升皮肤 (Hero Skin, 53xxx) — 最重
- Spine 立绘 prefab：`Res\Spine\Prefabs_Download\Role_Spine_<英雄id>_Skin<n>.prefab`(如 `Role_Spine_17_Skin01.prefab`)
- Spine 动画数据：`Res\Spine\Role_Spine_<id>_Skin<n>\` → `.skel.bytes`(骨骼)+`.png`(图集)+`_SkeletonData.asset`+`_Material.mat`
- 角色头图：`Res\UI\Spirits\Role\Character Portraits\Img_C_H_<英雄id>_Skin<n>.png`
- ⚠️皮肤=重绑骨骼动画不是换图；配置字段 `DK_Role_Spine_xx_Skinxx`

#### ★一款新皮肤要出的 4 件资产 + 规格基准（2026-07-27 马戏节阿米娜案实测反推）
> **判"皮肤做完没"看这 4 件，别只看配置行在不在**——`Hero__HeroSkin.tsv` 配置行齐全但资产全缺是常态（马戏节 102001 就是：属性/道具/名字全配好，4 个 DK 指向的文件客户端一个都没有，视频还挂着足球宝贝的 `DK_video_zuqiubaobei_sbs` 占位）。

| 资产 | HeroSkin 列 | 路径 | 规格 | 构图基准（实测现役资源反推） |
|---|---|---|---|---|
| 全身立绘 | col6 `DK_皮肤立绘` | `Spirits\Role\FullLength\Role_F_<hero>_Skin<n>.png` | 1024×1536 RGBA | 角色占高 **89~95%**（阿米娜本体89.3/霍普金斯Skin04 94.9，取92%），水平居中，**脚底锚定**底留2~4% |
| 英雄卡 | col9 `DK_皮肤英雄卡` | `Spirits\Role\HeroCard\Role_C_<hero>_Skin<n>.png` | 308×420 RGBA | **半身**(头顶~腰)，四边**出血撑满**(skin02 实测 100%×100%) |
| 头像 | col5 `DK_皮肤头像` | `Spirits\Role\Character Portraits\Img_C_H_<hero>_Skin<n>.png` | 256×256 RGBA | 脸部特写占高 88~90%，**圆形柔边+肩线平切**(半透明像素占 9.5%=柔边) |
| 展示视频 | col20 `DK_皮肤视频` | `Res\Video\VideoRes\*.mp4` | SBS 1080×1920 | 走视频化管线，见 [[reference-x3-hero-skin-video-production]] |

- 另有 col8 `DK_皮肤英雄模型`(世界地图小人，如 `DK_Role_Pirate`/`DK_Role_Bunny`)通常**复用现有形象不新做**。

##### 🔴头像必须落在内切圆内 —— 头像框是圆的，且**没有运行时 Mask 兜底**（2026-08-07 实测立规）
- **根因**：`Res\UI\Prefab\Map\HeroHeadTemplate.prefab` 只有 `Frame`+`Img_head` 两个 Image，**没挂 Mask / RectMask2D**（`m_Maskable:1` 是 Graphic 默认标志位，不是遮罩组件）→ **PNG 的 alpha 就是最终形状，超出圆的部分直接压在框外露出来**。别指望代码裁。
- **判据**：可见像素(alpha>8)落在内切圆(r=w/2)外的占比；`max_r`=最远可见像素/半径。**`max_r≈1.414(√2)` = 整张方图满幅、根本没做圆形收边**，这是最常见的入库事故形态。
- **合规基准（现网 114 张实测）**：**下半部圆外必须 0.00%**（下缘顺弧收，剪影呈蛋形）；上半部惯例允许小幅出头，老资源实测 ≤2.7%（`Img_C_H_1` 2.66%、兔耳 `34_Skin03/05` 2.2%）——兔耳/帽檐/马尾这类靠出头撑轮廓的，**别一刀切成正圆**，否则同英雄各皮之间会不一致。
- **修法**：alpha ∩ 内切圆（4× 超采样 + 半径内缩 1px + 羽化 1.5px），只乘 alpha、RGB 不动、`.meta` 不动（X3 头像 meta 默认 `textureType:8`+`alphaUsage:1`+`alphaIsTransparency:1`，新 alpha 直接生效；若某图是 alphaSource=None 才需改导入设置）。
- **改完去哪看（显示链路，2026-08-07 实查）**：`Hero__HeroSkin.tsv` col5 `DKHeadIcon` → `UIHelper.SetHeroSkinBasicInfo(heroSkinID, heroHeadImage:…)`（`Assets\Scripts\UI\Tools\UIHelper.Hero.cs:606`）**一个口子供全部界面**，调用方 8 处；**带圆框、最能看出超框的三处**＝大地图行军部队头像(`UIMapTroopHead`→`Res\UI\Prefab\Map\HeroHeadTemplate.prefab`) / HUD 行军气泡(`UIHUDTroopPopup`) / 编队方阵格(`UIHeroSquareUnit`)。其余：部队战力列表、挂机主界面英雄列表、英雄技能条目、解锁部队位任务项；`UIGetHeroShow` 没传 heroHeadImage **实际不显示头像**。
  - ✅ **已实机验过（2026-08-07）**：HUD 的**部队 / 行军条**那个圆框头像就是这条链路，换上琥珀皮(100901)后裁切生效、金环外无方角残留。⚠️但该位头像实机只有 ~26px，**只能证伪「方图满幅」这种粗粒度问题，1~2px 边缘细节看不出来**——要抠细节去大地图行军头或编队格（框更大），或直接看外部棋盘格对比图。
  - ⚠️ 前提是账号**拥有且已穿上**该皮肤，否则显示英雄本体头像（`CHero.DKHeadIcon`），看了白看 → 先 GM 加皮肤 + 换装。
  - 🚀 不起服的快验法：Project 面板选中 PNG 看 Inspector 预览（透明区是棋盘格）；或开 `HeroHeadTemplate.prefab` 把 `Img_head` 的 Sprite 临时换成目标图对着 `Frame` 目视，**看完 Ctrl+Z 别保存**。
- **成品工具**：`C:\ADHD_agent\KB\方法论\tools\avatar_circle_fit.py`（`check` 全量体检 / `apply` 原地修复带备份 / `sheet` 出红圈目检图；`--upper-relax 0.02` 保上半出头）。任何走圆框的方形图标通用。
- 🪤**这些 PNG 走 Git LFS**：`git show <ref>:<path>` 只会拿到 **130B 指针文件**（不报错、PIL 直接打不开），必须 `git show <ref>:<path> | git lfs smudge > out.png` 才是真图。想对比「上游新版 vs 本地版」时必踩。
- 🔴**动美术资源前先 `git fetch` 比对上游有没有重做**（2026-08-07 实踩）：我基于 08-04 的本地 HEAD 裁了 4 张，结果美术当天已用 commit `10ceb8122a1`「取景修正（8 张，同名替换）」重做并推到 dev+master，本地改动差点把美术新图盖掉。**判据＝改任何美术资源前跑一次 `git log -1 <ref> -- <文件>` 看上游时间戳**；发现被重做就 `git restore` 掉自己的改动、以美术版为准（美术重做版实测 maxR 统一 1.014、下半圆外 0.53~1.40%，是正经圆形收弧，只比内切圆大约 2px）。
- **踩坑记录**：2026-08-04 `X3NEW-2716 四期皮肤版晋升之路`一次性入库的 4 张皮肤头像(`40_Skin02`/`44_Skin01`/`45_Skin01`/`51_Skin01`)全是方图满幅，下半圆外 11~19%；同期 `X3NEW-2194` 的 `60`/`61` 本体、`9_Skin01`(马戏节琥珀)也一样 → **美术批量入库后必跑一次 check，别等实机目检**。

##### 🖼️批量取皮肤图的命名规律（2026-07-29 实测，做图鉴/对比页用）
- 文件名＝`Role_C_<英雄短号>_Skin<nn>.png`(英雄卡) / `Img_C_H_<英雄短号>_Skin<nn>.png`(头像)，**英雄短号 = heroId − 1000**（1035→35），`<nn>` = skin_id 去掉 heroId 前缀后**补零两位**（103501→01、10202→02）。
- 🪤**大小写不统一**（`Skin01` / `skin02` / `skin01` 混用）→ 建索引时一律 `.lower()` 匹配，否则漏一半。
- 🔴**覆盖率实数：48 款可获取皮肤里只有 25 款有专属英雄卡，23 款复用本体卡 `Role_C_<短号>.png`**——即近一半皮肤在列表里显示的还是英雄本体形象。判"皮肤美术做完没"要查专属卡在不在，别只看配置行。
- 成品脚本：`skills\p2-festival-monitor\x3_skin_report_gen.py`（自动找图→WebP→base64 内嵌出图鉴页，带缓存）。

#### 🪤 克隆皮肤行必查四处「抄了没改」（2026-07-28 马戏节阿米娜实证，一次踩全）
新皮肤行常从别的皮肤整行复制，**下游四处极易漏改**，且都不报错、只在游戏里出洋相：

| 漏改处 | 症状 | 本案实例 |
|---|---|---|
| **col12 属性 + col16 描述文案** | 属性与英雄**兵种不匹配**，白给一个用不上的加成 | 102001 阿米娜(兵种=1猎人)抄了 104001 足球宝贝的 `220003 斗士攻击`，连描述文案「斗士攻击」都照抄。改对=`220011 猎人防御` |
| **col14 虚战力** | 与属性数值不成比例 | 属性数值与虚战力的现役比例 = **10~12 倍**（5000→50000 / 15000→150000 / 3000→36000）。同英雄同数值优先直接对齐（本案对齐 10202 红绸剑姬 15000→150000） |
| **i18n `TXT_HeroSkin_CollectTxt_<id>`** | **典藏标签图标上没有文字**（图在、字空） | 该 key 独独缺 102001；配置表里写的「限定」只是源文，运行时读 i18n |
| **i18n 皮肤名与道具名是两行** | 英雄界面叫新名、背包里还是旧名 | `TXT_HeroSkin_Name_<皮肤id>` 与 `TXT_Item_Name_<道具id>` **分开两行**，改名必须两行都改 |

- **典藏标签图标 `col17` 与文案 `col18` 的对应**（现役 7 款）：title1=1周年 / title2=传说 / title3=史诗 / **title4=限定** / title5=至尊 / **title6=夏日** / title7=黑金。
  → **标签可以是品质，也可以是节日名**（title6「夏日」即先例）；要节日专属标签需美术新出一张 title 图。沿用「限定」则零美术，但会与 103901/104001 共用。
- 🔑**三张 2D 可从一张主稿程序化派生**，不用美术分别出图：工具=`~\.claude\skills\x3-media\scripts\hero_skin_derive.py`（主稿→remove_background→三件规格图，含调参指引）。
- ★**边缘遮罩复用手法**：头像/英雄卡的柔边形状**直接取该英雄现役皮肤的 alpha 通道当 mask**（脚本已实现自动找 skin02→skin01→Lv1），别自己画圆——保证新皮肤边缘与游戏内其它皮肤 100% 同形，避免"这张边缘不一样"的违和。
- ⚠️主稿脸部在 1152×2048 里只占 ~100×130px，直接裁 256×256 头像会糊；糊了就补一步超分再裁。

### ②岛屿/主城皮肤 (Island/City Skin, Item_81xxx) — 带战力buff
- ⚠️**纠错(2026-07-08 实地核对)**：早前写的 `Res\Unit\City\Buildings\Building_<itemid>_Lock.prefab` 是**功能建筑**(酒馆/巢穴等 14xxxxx)，不是岛屿皮肤本体，别再抄。
- **真路径**：`Res\Unit\WorldMap\Homeland\Homeland_<名>.prefab` + 资源目录 `Homeland_<名>\`(Fbx/Texture/Material)，共 17 套。
- **一套的完整构成（历套标准范式，比想象轻）**：整岛 1 个一体低模 FBX + 1 张 **512×512 烘焙漫反射贴图**(整岛就一张图，无法线/自发光) + 岸边水波 ripple FBX + 256×128 贴图 + 材质 + 顶层 prefab；个别带 idle 动画(愚人节 `Anim/Homeland_Joker_idle.anim`)。
- **Spine 特例**：情人节「柔情海湾」主体=Spine 动画岛(`Homeland_Spine_Valentine\daochu\lover.skel.bytes`+atlas 1213×1213)，全 17 套里唯一一个——**除它这种形态外全部组件可自产**(2026-07-08 用户确认)。
- **接线**：DK 注册在 `Path_Model.asset`(`DK_Homeland_*`) → `Skin__Skin`(SkinType=1) 的 DK_Prefab(本体)+DK_Head(图标) + `Item_81xxx` 道具行。

### ③家具 (Furniture)
- 模型 FBX：`Res\Furniture\Model\<子目录>\Fbx\`
- prefab：`Res\Furniture\Prefabs\`
- 图标：`Res\UI\Spirits\Furniture\Actv\icon_jiaju_*.png`(如 `icon_jiaju_Egypt01.png`)

### ④装饰三件套 (横梁/地板/墙纸, FurnitureSkin)
- 地板 Floor：prefab `Res\Furniture\Prefabs\Floor\FurnitureFloor_Actv_<节日>.prefab` + 贴图 `…\Floor\Textures\Furniture_Floor_<节日>.png`
- 墙纸 Wallpaper：prefab `Res\Furniture\Prefabs\Wallpaper\Wallpaper_<节日>.prefab` + 贴图 `…\Wallpaper\Textures\`
- 横梁 Door/Column：模型 `Res\Furniture\Model\Furniture_Door_Wall_Column_Skin<n>\` → `Furniture_Door_Skin01.fbx`/`_Column_`/`_Wall_`；prefab `Res\Furniture\Prefabs\Door\Skin<n>\`(现有 Skin01~11)

### ⑤航迹皮肤 (Trail/Route, Skin 30xx) — 纯特效无属性
- 船拖尾特效：`Res\Effect\Prefabs\Ship\Fx_At_<节日>_ship_Trail.prefab`
- Route UI 图：`Res\UI\Spirits\Route\img_route_*.png`

### ⑥头像框 (Avatar Frame, 80xxx)
- `Res\UI\Spirits\Personalise\AvatarFrame\Img_Player_AvatarFrame_<id>.png`(256×256，如 `_Egypt.png`)

### ⑦纪念卡 (Memorial Card, 1800xx)
- V1：`Res\UI\Spirits\MemorialCard\img_card_image_<n>.png`
- V2 新集卡：`Res\UI\Spirits\CardCollectionV2\img_card_v2_<系列>_<n>.png`
- **规格＝384×523 竖版**（近 20 张统一；老卡有 768×1044 二倍图）。
- 🔑**一张卡只有两个图字段**：`MemorialCard.col4 DK_卡片小图` / `col5 DK_卡片大图`，客户端 `UIMemorialCardTemplate.cs:53` 只读这两个。**`col6 DK_背景框` 全表 84 行全空且客户端不读**（表注释写"该字段未使用"）→ **边框只能画进卡面 PNG**，除非让程序补一行读 col6。
- **边框惯例（2026-07-28 实物核对）**：节日**主推卡带金框**（79绿茵之星＝金线框+四角卷草；80远航之歌＝金线框+四角卷草+**蓝色内衬**），非主推卡是无框出血图（81海妖低语/82深渊回响）。**"内衬色"是现成的品质分层抓手**。
- ⚠️**别跟炫彩卡混**：`CMemory`（`Date\UIMemoryList` 等）才有 Rarity/7星/品质框/整图动化视频，那是约会回忆卡系统，与节日纪念卡两套表两套 UI。
- **一张纪念卡要出的是两件资产，DK 注册在两套不同的表**（2026-07-28 马戏节实操固化）：

| 资产 | 规格 | 客户端路径 | Display 注册 | Path 注册 | 配置引用处 |
|---|---|---|---|---|---|
| 卡面 | 384×523 不透明 | `Res\UI\Spirits\MemorialCard\img_card_image_<n>.png` | `Display_Memory.asset`(type: Memory) | `Path_Memory.asset` | `MemorialCard.col4/col5` |
| 道具图标 | **256×256 透明底** | `Res\UI\Spirits\ItemIcons\icon_card_image_<n>.png` | `Display_Item.asset`(type: Item) | `Path_Item.asset` | `Item.col20 DK_图标` |

- 💡**道具图标不用另画＝卡面程序化派生**（跟卡面永远一致，卡面改了重跑即可）：卡面缩到画布 **80% 高** → 旋转 **-4°**（expand）→ 取旋转后 alpha 作形状、`GaussianBlur(5)`、alpha×0.55 当投影、右下偏移 `(+5,+7)` → 合成到 256×256 透明画布居中。观感对齐现役 `icon_card_image_80`。
  - ☠**跳过这套标准法的翻车形态＝道具图标超框**（2026-09-08 玛琳娜91实证，用户在游戏里一眼看出）：新增 `icon_card_image_91` 时把 680×1024 卡面**直接等比缩到高 256**，得到 bbox `170×256 / 上下边距 0 / 无旋转 / 无投影` → 在方形道具格里**上下顶穿金框**。走标准法则是 `155×221 / T21 B14 / 带 -4° 倾斜+投影`，和 84 号卡一模一样。
  - **验收判据（新卡图标必查，别只看画布 256×256）**：① 量 `alpha.point(lambda v:255 if v>16 else 0).getbbox()` 拿画面真实 bbox ② 高应 ≈215~229、**上下边距都 ≥14px** ③ **必须有倾斜和投影**——正着放、没投影 = 没走标准法，即使尺寸缩对了也和同族不一致。全表横扫脚本一次能把所有偏差件筛出来。
  - **同族现状横比（90 张全扫，2026-09-08）**：主流 1~78 号＝`188×216 / 上下 20`；79-80＝`183×211 / T21 B24`；81-82 深海＝`177×236 / T10 B10`（偏大）；84＝`168×221 / T21 B14`（标准法基准）；**85/87/90 周年批＝`172×229 / T21 B6`，底边只剩 6px、也偏贴边**（已上线，要不要顺待定）。
- **拼图(BINGO)底图**＝`804×804` 正方形角色场景图，放 `Res\UI\Spirits\ActivityImg\`，注册 `Display_Activity`/`Path_Activity`，配置引用 `ActvPuzzle.col3 DK_拼图`。图会被 5×5 格逐格揭开，**四角必须有内容不能大片留空**。
- 🪤**换皮克隆卡常连图带属性组一起继承**（83欢乐颂歌 clone 80远航之歌 → 小图大图都还指着 `DK_img_card_image_80`、属性组也共用 1012）。**判"新卡做完没"看 DK 指向自己没有，别只看行在不在。**

### ⑧聊天表情 (Chat Emoji, 154xx)
- `Res\UI\Spirits\Chat\img_cm_emoji_*.png`(图集 `AtlasChat.spriteatlas`)
- 富文本库：`Res\UI\RichText\Emoji\emoji_standard.png`+`.asset`

## x3-media / GRFal 对各模块的可落地度（2026-06 逐工具核实）
判断"某外显能不能让 AI 跑图省美术"时查。x3-media/GRFal 只能产**静态2D图 / 视频 / 3D mesh模型 / 序列帧 / 音频**，**产不了 Spine 2D骨骼动画、也产不了可直接进游戏的特效prefab**。

| 模块 | AI 可落地度 | 说明 |
|------|-----------|------|
| ⑥头像框 / ⑦纪念卡 / ⑧聊天表情 | ✅ **端到端**(纯2D PNG) | 一个 worker 出成品 PNG + DK注册即进游戏 |
| 活动图标/banner/家具icon等2D图 | ✅ 端到端 | 同上 |
| ①英雄皮肤(Spine) | ❌ **只能做上游** | 见下「GRFal ✗ Spine」 |
| ②岛屿/主城皮肤 ③家具 ④装饰三件套(3D模型) | 🟡 只能做上游 | generate_3d 出 FBX mesh 是**毛坯**，游戏要的带绑点/LOD/规范命名的 prefab 仍靠美术；只能当参考/快速概念 |
| ⑤航迹(特效prefab) | ❌ 只能做上游 | 粒子特效 prefab 是引擎里搭的，AI 出不了 |

### 🔴 GRFal ✗ Spine（53工具核实，0 命中）
英雄皮肤核心=Spine骨骼动画(`.skel.bytes`+atlas+SkeletonData+绑骨/蒙皮/K帧)，**GRFal 无任何工具产出**。
- 三个"沾边但顶替不了"的：`creative_workflow/sprite_sheet`=**逐帧序列帧**(和Spine骨骼动画两套不兼容体系，导不进Role_Spine prefab)；`generate_motion`=**3D**人形动作(非2D Spine)；`generate_video`=MP4视频(非可换肤循环立绘)。
- GRFal **能帮的只有上游两步**：`generate_image`(出静态全身原画，注入英雄现有立绘锚形象) + `image_layered`(AI自动分层，辅助Spine拆件)。
- **搭骨骼+蒙皮+K动作+导出.skel/atlas/prefab 这步绕不过去**，仍是美术在 Spine 软件做。
- 落地分工流程见对话(原画→美术Spine→Unity prefab+DK→生头图→配表)。
- ⚠️ 但白皮书第七章：**夏日恋歌英雄皮肤=复用情人节赛米拉+海泽尔现成皮肤**，零美术零生成、只配置引用 DK——换皮场景优先「找现成」(见 [[reference_x3_art_resource_spec]] 维度D)，不是生成。

## 三个轻量2D外显的配置表 + 发放机制（2026-06-14 实地核实）
做「聊天表情/头像框/铭牌」一波时直接用，完整生产链路见 KB `产出-本地化与美术\X3\X3_外显生产链路_聊天表情+头像框+铭牌.md`。
| 模块 | tsv 真源 | 尺寸 | 发放方式 |
|------|----------|------|----------|
| 聊天表情(快捷回复) | `ChatEmojyReply__ChatEmojyReply.tsv`(仅9个 ID/Name/DK_icon) | **72×72** | 全员内置不售卖 |
| ⚠️聊天表情其实5套 | 见下「表情5系统」 | — | 做新表情别只盯9个快捷回复 |
| 头像框 | `Personalize__PersonalizeAvatarFrameCfg.tsv`(定义框+Buff) **+** `Item__Item.tsv` 80xxx(包成道具) | **256×256** | 双表：定义表定框，Item_80xxx 参数=`框ID|时长` 包成可发道具，活动发 Item / 自选礼包 1080。⚠️**框定义表 ID=10xxx**(如mermaid10019/Egypt10026,2026-06 max10075)，**80xxx 是 Item 道具 ID 不是框 ID**(2026-06 max80347)；新头像框礼包抄 Egypt 框10026+道具80110模板，9.99礼包价格档=PackPrice **107**，DK_Background 用 `DK_Bg_CM_Item4`。实例:深海印记礼包(框10076/道具80348/Pack211019) |
| 铭牌=头衔 | `PlayerTitle__PlayerTitle.tsv`(Quality 0蓝1紫2橙3+站位Buff+Reimburse钻石补偿) | title板 **752×192**(ActvKvk/Activity `*_icon_title.png`)+小图标(ItemIcons) | 活动表直接挂(ActvKvk.PlayerTitleID/PlayerTitleID2)，KvK/世界征服头衔 |
- ⚠️ **X3 无独立"铭牌"系统**，铭牌就是 PlayerTitle(头衔)；白皮书8模块没单列铭牌。
- 🎯 **头像框标准尺寸限制(自产强制)**：256×256 透明PNG；头像透空内径标准 Ø165(容差150–180,必须真透空且<头像本体176让环压边)；单边环厚标准45(容差40–55,简洁取40华丽取50–64)；环外径~248留2~4px边；装饰顶满256不出血；左右对称。换尺寸=内径0.62–0.68×边长/环厚0.16–0.20×边长。明细+复测脚本见 KB 同目录图库（`_measure_frame_geometry.py`）。**内径量出来偏小的修法=整图中心等比放大再裁回**（2026-07-27 寻宝之环实证：148→×1.05→155 进带，外径别超~248；验收加一步「176 圆头像垫底合成戴框图」目检压边，与现役框并排比）。
- 🔑 **X3 表情共 5 套系统**（做"一波聊天表情"先认准走哪套，全集可视化见 KB 同目录 `表情全系统.html`）：
  1. 快捷回复 `ChatEmojyReply`(9个, `Chat/img_cm_emoji_*` 72×72, 内置不卖)
  2. ⭐**可售卖聊天表情 `Emoticons`**(22个,ID100-240, 主表`Emoticons__Emoticons.tsv`字段ID/Res/Pack/Name/ShowType/备注) — **节日通行证/礼包卖的就是这套**；解锁=Item **154xx表情包道具(ItemType24,"使用后获得聊天表情",param=Emoticons.ID)**进奖励 或 Emoticons.Pack绑包；UIChatEmojiPanel发,SocialMeta.Emoji.cs管,ShowType=1买了才显示。**做可卖表情走这套**
     - ⚠️**双DK结构(2026-06-15实测,现有22个清一色动图零静态)**:① `Res`字段=`DK_{名}`→**动图** `Res/UI/Gif/{名}.bytes`(+`.gif`源,~100-270KB)=**发到聊天里会动的GIF** ② `DK_icon_global_{名}`→静态PNG `Spirits/Emoticons/Icon/icon_global_*.png`**256×256**=**仅表情面板缩略图**。气泡底`Spirits/Emoticons/ui_chat_memebg_*`。Path_Emoticons.asset注册两套DK。→**做新表情要出动图GIF(Res)+静态icon(面板)两份**;只有静态会是这套里唯一不动的(快捷回复ChatEmojyReply那9个才是纯静态72×72,另一套)。
     - ⚠️**GIF .bytes 透明铁律(2026-06-17 世界杯48表情聊天里显灰底/白框踩坑)**:游戏端 `UniGifDecoder.cs` 解码第0帧时 disposal 被强制为2→**整张贴图先用 `bgColor` 填满,之后透明像素不再覆盖**;`bgColor` 是否透明只看 line126 `背景色索引==透明色索引`。**所以 GIF 的 LSD 背景色索引必须==GCE 透明色索引**,否则透明区被填成不透明 `palette[bgIndex]`(默认 palette[0]=白)→角色背后一块实底(被聊天面板叠色显灰)。**文件用 PIL/Read 看是透明的也会中招**(PIL 认 alpha,这个解码器走索引填充,光看文件透明会误判)。正例 Bella01/2026:bgIndex==transIndex==127→白透明。修复=存 GIF 时 `background=transparency`(并把透明调色板项设白,对齐现役表情避免双线性过滤黑边渗色);48张就地批改范式:`Image.open→getpalette改t项=白→putpalette→save(format=GIF,transparency=t,background=t,disposal=2)`。~~`_gen_emote_gif.py`(动效版)~~**已废弃(2026-07-27 用户裁决:GIF 一律=先出视频→切帧→合成,静态假动效/sprite-sheet 路线全部打回,正路=x3-media video-model-routing.md §3.5)**。.bytes 是运行时加载资源→**改完必须重建 client 资源包/AssetBundle 并更新 dev 服才生效**(同 march-emoji/[[project-x3-worldcup-activity]] line238 "DK配置在但运行时not found":dev跑的是旧包)。
  3. 自制内联表情 `custom_emoji1`(31个 EmojiFace黄脸, 图集`RichText/Emoji/custom_emoji1.png`1024×512, 单格~117×121) — 通用打字插文本(rich text)非主题
  4. 标准 EmojiOne `emoji_standard`(1638个,1024×2048)/TMP EmojiOne — 第三方开源**别动**
  5. 角色头顶 `CuteEmotes`(6656×2560图集+PopupEmote prefab驱动) — 世界内冒泡,非聊天文本
- ⚠️ **`HeroStickers`(英雄羁绊贴纸 icon_bond_* 512×512, 27个) 名字带Sticker但不是聊天表情**，是**英雄羁绊收集册**(养成+外显,"相册-羁绊"红点,关联DateMemory约会回忆)：
  - 投放=跟英雄绑定常驻系统(ShowConditionGroup: TimeCycle/活动时间内/拥有英雄 控制贴纸何时显示)，新英雄/CP上线配套出
  - 获取=**点亮**(非购买): LightConditionGroup(拥有英雄/皮肤/英雄星级)满足自动点亮→给积分+永久Buff(StickerBuff万分比)+道具；本质英雄/皮肤拥有度衍生奖励,间接绑gacha
  - 积分档位LightPointsLevel(25铜/50银/75金/100/150钻)领道具；使用=UIHeroStickers收集册看,点亮给永久数值Buff,可摆StickerBoard
  - 5表真源: `HeroStickers__{HeroStickers/LightConditionGroup/ShowConditionGroup/LightPointsLevel/StickerBuff}.tsv`；服务端`HeroStickerMeta.cs`；详见 KB `X3_外显生产链路…md` §1.4

## 📷 8 模块实物图库（已建，2026-06-17）
白皮书 8 大模块每件外显的实际美术资源，已做成可视 HTML（162 件，按白皮书 §1~§8 排序），并从白皮书顶部「配套图库」块索引进去：
- 图库：`KB\产出-本地化与美术\X3\外显图库_表情头像框铭牌\X3节日外显图库_8大模块全集.html`
- 生成脚本：同目录 `_gen_festival_cosmetics.py`（配置/资源更新后重跑刷新）
- 白皮书入口：`KB\产出-数据分析\X3\x3_festival_cosmetics_whitepaper.md` 顶部 "📷 配套图库" + #m1~#m8 锚点
- **DK_Icon→PNG 解析配方**（脚本已固化，复用查图标用）：各模块道具的 2D 图标 = `Item__Item.tsv` col21 `DK_Icon`（去 `DK_` 前缀→同名 `.png`）；英雄皮肤立绘=`Hero__HeroSkin.tsv` col10 `DK_HeroCard`→`Role/HeroCard/Role_C_*`；家具按 `FurnitureDecorate__FurnitureDecorate.tsv` col7 Icon + col29 来源描述自动分组；行军船=`Ship__ShipSkin.tsv` `DK_Icon`+FxID 绑航迹。图标散落 `Res/UI/Spirits/{ItemIcons,Furniture,Personalise/AvatarFrame,Emoticons/Icon,Role/HeroCard}`，递归 glob 找。⚠️文件名大小写可能与 DK 不一致（如 `Role_C_20_skin02` 小写），Windows 不敏感但 `find -name` 敏感。

## 📄 非节日外显投放梳理（已建，2026-06-18）
白皮书只展开了节日外显110件，把非节日外显187件只列了分类。这份补集HTML逐模块梳理「内容/属性/投放来源活动」（全来自当前tsv实地核对）：
- **图鉴版(主用)**：`KB\产出-数据分析\X3\X3非节日外显投放图鉴.html`（生成脚本 `_gen_nonfestival_cosmetics.py`，~78MB图内嵌）——253件每件贴实物图(DK→PNG)+具体礼包/活动来源(橙字)+**投放D天/解锁条件(绿字,如"D8起·获得斯隆后2天")**；顶部分类页签筛模块 + **双时间轴切换(绝对时间=版本2024→2026 / 服务器时间=玩家生命周期D0→D60+)**，全部外显都落轴。
  - 🔑**投放时间权威源=GSheet `16Halv5vTyyL3E60Uyc2ZON_2GOnFjXpxa0rMT45rFts`（X3前期计划/排期）多页签**，已全部存档进KB同目录tsv：
    - 「英雄投放节奏」gid=2047950082 → `_hero_deploy_days.tsv`：英雄/皮肤首投day1-56 + 解锁条件(如艾丽丝海域开放16天=D16/克里斯塔尔D12/自由柳柳D13)
    - 「活动排期」gid=1842549936 → `_actv_schedule.tsv`：**系统活动服务器D天**(俘获芳心D1/舞娘助力D2/知识进修D5/伟大航道D8/异域盛典D15/永恒之岛D18/永恒之主D23)
    - 「运营日历」gid=1943216471 → `_op_calendar.tsv`：**节庆活动绝对真实日历**(万圣2024-10→春节2026-02)，每节庆产哪些外显(家具/船/英雄皮肤/头像框/表情/纪念卡列)
    - 「跨服战」gid=120652022：KvK首次D天(公会争霸D7循环/世界入侵~D35/风暴逐鹿~D42/魔海回声~D49)
    - 「建筑等级」gid=1055752070：建筑等级↔D天曲线(酒馆lv15≈D13)
  - 🕐**时间填充原则(用户确认)**：系统活动→活动排期服务器D天；节庆活动→运营日历真实月份(服务器D天因开服而异=SF「随节庆」桶)；建筑解锁→随建筑升级；**查不到排期的才标"不确定"(SX)，不臆测D天**。技能皮肤具体出处=跨表追530xxx道具(Pack18xxx道具礼包$29-49.99为主力)。
- 文字版：`KB\产出-数据分析\X3\x3_nonfestival_cosmetics_whitepaper.html`（不带图速览版，与节日白皮书同目录）
- **核心结论**：非节日外显≠付费视觉，而是**养成/PvP引擎**——几乎全带数值Buff（纪念卡10组战斗buff/头像框攻防/头衔站位buff/船皮肤声望buff/羁绊贴纸永久+1.5%/技能皮肤解锁技能），靠数值驱动收集；付费点只有3处且浅（家具内购礼包$2.99-49.99×10、表情礼包$4.99×3、战役终结礼包仅1款技能皮肤）。
- **实测件数（修白皮书估计口径）**：技能皮肤22款(非25,许愿池不直接发英雄皮肤)/纪念卡79张(MemorialCard ID1-79,180074-78属另一系统)/基础家具99条(纯装修~70)/基础装饰13件(白皮书24把横梁三件套重复计)/基础表情25(快捷回复9+Emoticons16)/头衔4件(非7,白皮书把头衔+同名头像框混算)/非节日头像框15/船皮肤8套+航迹7/羁绊贴纸27枚。

## 关联
- DK→GUID 注册机制：[[reference_x3_client_resources]]
- 出美需颗粒度/尺寸规范：[[reference_x3_art_resource_spec]]
- 主城皮肤换皮链路(X2参照)：[[reference_x2_city_skin_chain]]
- 白皮书变现侧调整方案：见白皮书第四章


## ☠☠ 2026-09-17：**一款「至尊/进阶」皮肤要 13 个美术位，别只按「立绘/英雄卡/头像/视频」四件算**

做万圣两款至尊皮时，我按「首帧／立绘／英雄卡／头像／视频」组织缺口清单，
**把至尊档专属的一整套排场件和互动件全漏了**，是 👤 问「还有一个资源是那个预览icon」才查出来的。
判据＝直接对 `Hero__HeroSkin.tsv` 表头点名，别凭印象。

### 现役唯一范本：`104303 鎏金纪年·凌霜·至尊`（另一款 `101402 柳柳`），**13 个位全填**

| col | 字段 | 规格 | 现役文件名范式（`Res\UI\Spirits\Skin\`） |
|---|---|---|---|
| 5 | DK_皮肤头像 | 256×256 RGBA | `Role\Character Portraits\Img_C_H_<短号>_Skin<nn>.png` |
| 6 | DK_皮肤立绘 | 1024×1536 RGBA | `Role\FullLength\Role_F_<短号>_Skin<nn>.png` |
| 8 | DK_皮肤英雄模型 | — | `DK_Role_M_<短号>`，**通常复用本体不新做** |
| 9 | DK_皮肤英雄卡 | 308×420 RGBA | `Role\HeroCard\Role_C_<短号>_Skin<nn>.png` |
| **17** | **DK_典藏图标** | **198×72 RGBA** | `img_heros_card_skin_title_supreme_<代号>.png` |
| 18 | TXT_典藏标签 | 文案 | ＝「至尊」 |
| **19** | **DK_皮肤卡片边框** | **271×340 RGBA** | `img_heros_card_skin_frame_<代号>_<skinID>.png` |
| 20 | DK_皮肤视频 | SBS 1080×1920 | `Res\Video\VideoRes\*.mp4` |
| **24** | **DK_英雄界面背景** | **1080×1713** | `img_heros_card_skin_bg_<代号>_<skinID>.png` |
| **25/26/27** | **共饮/耳语/亲昵 互动未解锁首帧** | **1000×1600 不透明** | `img_heroclub_<代号>_<skinID>_interact_{drink,whisper,intimate}_locked_firstframe.png` |
| **28** | **DK_互动界面背景** | **1000×1600 不透明** | `img_heroclub_<代号>_<skinID>_interact_frame_bg.png` |
| 29/30/31 | 三个互动视频 | — | 凌霜/柳柳均未填，但**互动视频是会做的**（👤 2026-09-17） |

`<代号>` ＝ 英雄英文代号（frost=凌霜 / liuliu=柳柳），`<skinID>` ＝ 皮肤 ID。

### 各件长什么样（开图实看，2026-09-17）
- **典藏图标**＝华丽**空标签牌**（巴洛克卷草＋宝石，中间留一块平板给程序写「至尊」二字）。**按皮肤配色定制**（凌霜金+红宝石／柳柳金银+蓝宝石）。
- **皮肤卡片边框**＝**细线角框**，四角有花饰、底边中央一个小motif，**中间全透明**（立绘从中间透出来）。不是厚重画框。
- **英雄界面背景**＝纯装饰竖版底图，**中央大片留空**放立绘，四周主题化帷幔/星芒/光纹。
- **互动未解锁首帧**＝**带角色的完整场景插画**（凌霜那张＝她在烛光房间举香槟、窗外月亮）。**每款 3 张，这是这套里工作量最大的。**

### 通则
**判「一款皮肤的美术做完没有」，去点 `Hero__HeroSkin.tsv` 的列，不要凭印象列清单。**
不同品质档要填的位数不同——至尊/进阶档比普通档多出「典藏图标／卡片边框／英雄界面背景／互动四件」这一整块。
