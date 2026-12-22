---
name: p2-city-skin-assets
description: P2 主城皮肤美术资源结构（CityBuildingNew 路径/标准目录/2D展示图位置/皮肤vs功能建筑分类/图库HTML），P2 主城皮肤找资源先读
metadata: 
  node_type: memory
  type: reference
  originSessionId: 42ce653e-2e7b-416e-a7f6-25cb4ac83e33
---

P2 主城皮肤 3D 资源全在本机 E 盘 P2 仓：`E:\P2\client\client\Assets\P2\Res\Map\CityBuildingNew\`（⚠️ 路径里嵌两层 client）。2026-07-09 实地扫描（bugfix 分支）：72 个文件夹 = **61 款主城皮肤 + 11 个非皮肤**（功能建筑/基底）。

## ⚠️ 分支真源（先确认再扫）
**P2 client 活跃美术真源 = `bugfix` 分支**（每日更新）；`dev` 分支 2026-05-13 起停更（GitLab default_branch 仍标 dev，是死的）；`master` 美术比 dev 还旧。找不到新资源先 `git log -1` 看快照日期 + 切 bugfix。远程 GitLab API 可用 `$env:GITLAB_TAP4FUN_TOKEN`（项目 `p2%2Fclient`，仓内路径前缀 `client/`）；美术文件走 **Git LFS**（API raw 只给 130B 指针，要发 `info/lfs/objects/batch` 换下载 URL，Basic auth=oauth2:token）。

## 标准结构（新式皮肤，约 2024 起）
```
CityBuildingNew/{SkinName}/
├─ Common/        Fbx + 共用贴图(Normal等) + 2D展示图PNG(见下)
├─ High/          {SkinName}Lv1~Lv3.prefab ×2~5档(含Lv1.5/2.5半档) + Material/Texture(_High)
├─ Low/           同名 prefab + _Low 贴图
└─ Ui{SkinName}LvX.prefab   UI 3D展示prefab(部分用DK数字命名如 Ui151104627)
```
- 贴图命名 `P2_{SkinName}{编号}_Diffuse/_Light/_Normal(_High/_Low).tga`，全 TGA，单皮肤 80~640MB
- **老式皮肤（约2023前）单模型无等级分档**（High/Low 各 1 个 prefab）
- ⚠️ **克隆残留命名坑**：prefab 名可能是克隆源节日残留（实锤：ChristmasSkin2024 文件夹里 prefab 全叫 ThanksGiveSkin2024Lv*.prefab）——找资源认文件夹名，别信 prefab 名

## 2D 道具图标（皮肤选择/详情界面用图）——查图标的权威姿势
**不是 RenderTexture 实时渲染**，每款皮肤有官方道具 ICON，走 DK 系统。**权威反查法**（别在文件夹里瞎搜）：
1. `Assets\P2\Res\DisplayKey\Path_Prefab.asset`（`- key: N` + `objPath:` 纯文本）按 objPath 含 `CityBuildingNew/<皮肤>` 拿到该皮肤全部 DK key；
2. 同目录 `Path_Icon.asset` 用同 key 查图标路径。**主模型 Prefab 型 DK 没注册时别急着判"无图标"**：皮肤文件夹根下的 `Ui<数字>.prefab` 文件名就是 DK key，拿它去 Path_Icon 查往往已有图标（拓荒2026/JuneSkin2026 都是这样找到的）。图标散落三类位置：皮肤自己目录 `Common/Texture/`、`UI/Sprite/ItemIcon/<key>.png`、**各 Gacha 活动 UI 目录**（老皮肤，如 `UI/Sprite/Activity/SandGacha/`、`OctAct/`、`ValentineGacha/`）。
3. `Editor\DisplayKey\Display_Prefab.asset` 的 desc 是中文官方名（unicode-escape 编码，`txt.encode('latin-1').decode('unicode_escape')` 解），例：151105384/386=「2026深海节（6月）主城皮肤」=PirateSkin2026 海盗启航。
脚本已固化：`C:\ADHD_agent\skills\blender-fbx-render\map_dk_icons.py`。61 款中 57 款有图标；DK 未注册的待上线款用 Blender 渲模型兜底（坑已修全：alpha CHANNEL_PACKED / Cycles CPU / ASCII FBX 走 FBX2glTF / 跳过 @aim 动画 fbx 和 *Shadow.fbx*）。

## 拼装套装族（X3 主城套装的搬运源，2026-09-04 补）
（10-22 补：P2 city_suit 表实际 5 套＝tech_2025 科技节 / sea_2025 **鲸鱼船 JuneSkin2025** / anni3_2025 / planet_2025 / 13891005 坦克；X3 已搬=科技节(星际穿越)、鲸鱼船(10-22 模型已搬)、巨龙(只有模型且 P2 本身没接套装系统)；搬法见 [[workflow-p2-to-x3-asset-port]] 末节）
**6 款**：科技节 `ScienceSkin2025` / 星球 `PlanetSkin2025` / 周年悟空 `MonkeyKingSkin` / 坦克 `MarchCitySkin2026` / 巨龙 `Mayskin2026` / 爆裂鼓手 `AugustSkin2026`（模型未拼装）。
☠**关键坑：资源结构 ≠ 界面部位数**。这 6 款**每款只有 3 个 prefab**（`Lv1` 初级 / `Lv2` 高级 / `All` 拼装完成态），
但 P2 套装界面显示的是**「集齐下方五个部位」＝城市 2 格（基础/高级主城）＋ 组件 3 格（组件1/组件2/**第3格圆形＝地面光圈特效**）**。
⇒ 组件 1/2 与地面光圈**要么烘进 All 态、要么是另挂的装饰/特效件**，搬到 X3 前必须先拆清这层，否则套装系统的数据结构会照 3 档建、和界面 5 格对不上。
（实证：X3 10 月万圣套装美需按 5 部位写，源图读出来就是这个界面。）

## 节日源款速查（找搬运源用）
- **万圣 4 款**：`HalloweenSkin`(早期单模型) / `PumpkinFortress`(南瓜堡垒·单模型) / `HalloweenSkin2024`(2档 Lv1~2) / `HalloweenSkin2025`(2档 Lv1~2)
- **圣诞 3 款**：`CitySkinXmas`(早期3档) / `ChristmasSkin2024`(5档 Lv1~3，⚠️prefab 全叫 `ThanksGiveSkin2024Lv*` 感恩节残留) / **`ChristmasSkin2025`(5档＝Lv1/1染/2/2染/3璀璨，最新且带染色档，优先选这款)**
- **钓鱼**：`FishingSkin2025`（＝钓鱼 2026）

## 非皮肤文件夹（勿当皮肤处理）
MaincitySkin(默认主城本体 CityShuttleHall lv1/6/12/18/30，皮肤替换的基底)、CityHallLV6、DrillGround、ResourceStation、SurvivorCamp、TreasureChest、SecurityBox(Map)、MonkeyNest(大地图资源点)、WonderCity、Animation。判据：主城皮肤有 Lv 档 prefab 或 CityHall 变体命名。

## 文件夹名↔官方名对号表（⚠️文件夹名一半是克隆残留，以 Display_Prefab desc 为准）
- 深海节2025=`JuneSkin2025`(鲸鱼船拼装套装) · 深海节2026=`PirateSkin2026`(海盗启航,低级木船/高级黑金,icon=ItemIcon/151105558&560)
- 春节2026=`IceTiger2025` · 登月节2025=`MidAutumnSkin`(不是中秋!) · 登月节2026(7月)=`PioneeringFestival2026Skin`(低/高级)+`MachCitySkin2026`(不是拓荒/机甲!)
- 音乐节2026(9月)=`SeptemberSkin2026` · 复活节2026大富翁=`MonopolySkin2026` · 钓鱼2026=`FishingSkin2025`
- 拼装套装外显族(初级/高级/拼装完成三态)：坦克=`MarchCitySkin2026`、巨龙=`Mayskin2026`、爆裂鼓手=`AugustSkin2026`、周年悟空=`MonkeyKingSkin`、科技节=`ScienceSkin2025`、星球25.10=`PlanetSkin2025`
- **非主城皮肤别收**：`HandofCreation`(创世之手=装饰)、`JuneSkin2026`(深海节2026装饰Ui容器;沙堡/章鱼海盗装饰本体路径**记错了**——2026-09-04 实查 `Res\Map\Decorations\` 下**只有 Atlas/Materials/Vegetation/Watertower**，没有 `BeachDeco2026`/`OctopusDeco2026`。装饰物真实位置待重新定位，要搬 P2 装饰先在客户端里按名字搜或走 GitLab LFS，**别照这条老路径找**)

## 产出
59 款皮肤图库（15 主题分组·DK官方名校正 + 道具ICON统一表现 + prefab/贴图/体量明细）：`C:\ADHD_agent\KB\产出-本地化与美术\P2\主城皮肤图库\P2主城皮肤图库_资源结构全集.html`（生成脚本在 skills\blender-fbx-render\）

关联 [[x2-city-skin]]（X2 是另一套 X2_T_Shop 结构，勿混）

## ★搬 X3 前的风格评估（2026-10-23，用户：「P2 皮肤搬过来都要评估是否改模型，要匹配 X3 的风格」）
产出=`KB\产出-本地化与美术\X3\P2主城皮肤_X3风格评估_20261023\P2主城皮肤_X3风格评估.html`（59 款逐张评级，数据在同目录 grade.py，改评级重跑 build_style_html.py）。
- X3 风格三判据：①**岛座**——X3 每款都坐在岛/礁石上带水，P2 全部只有建筑 ⇒ 搬任何一款都要补岛座卡片（马戏团做法，见 [[workflow-p2-to-x3-asset-port]]）②**题材**——X3=航海/海岛/奇幻/西式节日，P2 科幻机甲+中式（春节/端午/中秋/悟空）对不上 ③**材质**——X3 暖色手绘，P2 灰色金属硬表面最突兀，彩色玩具感的问题不大。
- 结论 A 直接搬 24 / B 局部改 16 / C 不建议 19。已搬的星际穿越(43)、苍龙引雷(47)都是 C ⇒ 巨龙「有问题」的根因。鲸鱼船(21)=A，钓鱼船屋(20)=A 钓鱼活动首选。

- 11-03 X3 圣诞主城套装候选页（图库抽 8 款：圣诞 3 + 拼装套装族 5）：`KB\产出-数值设计\X3_12月圣诞节\P2主城套装候选_20261103.html`；从图库按 `<b>文件夹名</b>` 抽卡片即可复用。
