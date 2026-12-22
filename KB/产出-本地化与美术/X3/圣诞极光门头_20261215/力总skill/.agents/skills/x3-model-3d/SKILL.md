---
name: x3-model-3d
description: X3 3D 模型通用产线：概念效果图 → 审查（用户拍板方向）→ 混元 3D 3.6 高模 → 低模重拓扑 → 绑骨与动作 → 光照烘焙 → 补特效 → 入 Unity。开工先量一个同类现网参照 prefab，填「资产类型卡」（shader、面数、贴图、动作段、亮度、DK 与配置表），后面各段按卡里的数走。已跑通的类型是船皮（行军皮肤 / 节庆船 / 至尊船 / 生物船，FestivalHeroShipBuilder 装配）；大地图怪物、联盟建筑、奇观等其它 3D 单位，前 5 段直接适用，入 Unity 按参照 prefab 搭（未实证）。凡是要出一个新的 3D 模型、出 3D 资产的概念图 / 效果图、把概念图转 3D、给模型减面 / 重拓扑 / 绑骨 / 做动画 / 烘焙贴图、给模型加自发光或粒子特效、把模型装进 Unity 或登记模型 DK，都先用本技能；用户只说「参考 X 船出个圣诞船」「这个怪用混元出个模型」「这模型减个面」「船再补点特效」「这模型进 Unity」也适用。原名 x3-ship-skin-3d。不用于：配表上架（走 x3-config-edit）、UI 特效（fx-prefab-headless）、2D 立绘主城皮肤（city-skin-video-shader）、2D 出图（x3-media）。
---

# 3D 模型产线

一个新的 3D 资产从概念图到游戏里能用的 prefab，按下面 8 段走。每段都有**可看的审阅物**，用户点头才进下一段；
**设计方向由用户拍板**，执行细节（同一设计挑最好的一张、参数微调、自检）自己做完再汇报。

## 开工第一步：资产类型卡

同一条产线，不同类型的资产在面数、贴图、动作段、shader、亮度上差别很大（下表样例）。开工前找一个**同类现网参照 prefab**，
把下面各项量出来写进 `AIDocs/<功能>/README.md` 顶部；后面每段的目标值都从这张卡取，不沿用船皮的数。

| 项 | 怎么量 | 后面哪段用 |
|---|---|---|
| 参照 prefab | 在 `client/Assets/Res/Unit/` 按分类找同类资产（`WorldMap/Ship`、`WorldMap/Monster`、`WorldMap/GuildBuilding`、`WorldMap/Wonder` …） | 全程 |
| 运行时 shader、渲染队列 | `python scripts/ref/probe_ref.py <参照 prefab>` 的「材质与 shader」 | 5 烘焙要不要做、6 特效落点 |
| 面数预算 | 对 probe 列出的模型文件跑 `NORENDER=1 blender -b -P scripts/model3d/remesh_check.py -- <模型文件> <临时目录>`，看 `CHECK game_tris` | 4 重拓扑选档 |
| 贴图尺寸 | probe 的「贴图」 | 5 烘焙分辨率 |
| 动作段（名字、帧数、是否循环） | probe 的「动画」 | 4.5 绑骨做哪几段 |
| 真实尺寸 | 同一条 `remesh_check` 的 `size_xyz` × prefab 里模型节点的缩放 | 2 审体量、7 Unity 缩放 |
| 亮度参照 | `python scripts/bake/brighten_atlas.py --measure <参照主贴图>`（p10/25/50/75/90/99） | 5 提亮目标 |
| 游戏里怎么看 | 机位（大地图俯视约 50°、界面预览…）与显示大小；进游戏截一张同类资产 | 1 概念图机位、2/4.5 审阅机位 |
| DK 与配置表 | probe 的「DK 与配置表」：DK 在哪个 `Path_<类别>.asset`、被哪张 tsv 引用 | 7 登记 DK、下游配表 |
| 入 Unity 路线 | 船皮走 `FestivalHeroShipBuilder`；其它类型按参照 prefab 的结构搭 | 7 |

样例（2026-12-10 用上面的命令量；复跑即可得到当前值）：

| 项 | 船皮 `Ship_Xmas26Penguin` | 大地图怪物 `Monster_HermitCrab_Black` |
|---|---|---|
| shader | `X3/World/PixelPhong_SRP_FestivalFx`（队列 3103），另有 6 个粒子材质 | `X3/World/VertexPhong`（队列 3001） |
| 面数 | 9024 三角 | 8616 三角 |
| 贴图 | 图集 2048 + 发光遮罩 1024 ×2 + 粒子面片 128 | 1024 TGA |
| 动作段 | idle 60 循环 / walk 40 循环 / attack 36（30 fps） | idle 180 循环 / attack 270 / born 465 / exit 200 等（30 fps） |
| 主贴图亮度中位 | 0.338 | 0.138 |
| DK ← 配置表 | `DK_Ship_Xmas26Penguin`（Path_Model）← `UnitTroop__UnitConfigTroop.tsv` | `DK_Monster_HermitCrab_Black`（Path_Model）← `UnitMonster__UnitConfigMonster.tsv` |

### 各类型的验证状态

| 类型 | 状态 | 记录 |
|---|---|---|
| 船皮 | 8 段全部跑过，多艘已进工程 | 见下方「完整范例」 |
| 其它 3D 单位 | **未实证**：1~5 段的脚本已按尺寸 / 动作表参数化，与类型无关；6 补特效、7 入 Unity 没在船以外的类型上跑过 | — |

非船类型第一次走完后，把它的资产类型卡、入 Unity 做法和踩到的坑补进本技能（7 段写进 [07](references/07-unity.md) §非船类型）。

## 产线总览

| # | 阶段 | 主要产物 | 谁拍板 | 细节 |
|---|---|---|---|---|
| 1 | 概念效果图 | `concept/v<N>/<key>.png` 每批 4~6 款 | — | [01](references/01-concept-review.md) |
| 2 | 审查 | 自查表 + 逐张贴原图 | **用户选方向**（选前不送 3D） | [01](references/01-concept-review.md) §审查 |
| 3 | 混元 3.6 高模 | 约 99 万面 GLB + 4K PBR 贴图、对比 sheet | 用户看 sheet | [02](references/02-highpoly-hunyuan.md) |
| 4 | 低模重拓扑 | 按类型卡面数预算的低模、单面露缝检查 | 用户看对比图 | [03](references/03-retopo-lowpoly.md) |
| 4.5 | 绑骨 + 动作 | `<K>_rig.blend`、带骨骼 / 各段动作 / `FX_*` 挂点的 FBX、动作审阅页 | 用户看审阅页 | [04](references/04-rig-anim.md) |
| 5 | 光照烘焙 | `<前缀>_lit_2048.png`（光照 + 金属光泽 + 法线烘进底色）+ 亮度对齐 | 用户看对比图 | [05](references/05-light-bake.md) |
| 6 | 补特效 | 补点清单 → Blender 特效预览审阅页 | **用户定做哪些**、看预览 | [06](references/06-fx.md) |
| 7 | 入 Unity | prefab + 材质 + 粒子 + DK + 自检截图 | 用户看实机截图 | [07](references/07-unity.md)（船皮：[07-unity-ship](references/07-unity-ship.md)） |

4.5 绑骨在用户最早给的产线里没有，是插进去的：进 Unity 要按类型卡的动作段出动作，烘焙也在绑好骨的 blend 上做，缺了接不上。
静态资产（不动的建筑、摆件）没有动作段时，4.5 只做摆正（`prep_rig.py`），后续脚本照样读 `Ship` 网格。
用户只要其中一段（例如「这个模型帮我减面」）时，直接从那段开始，但先确认上游产物齐全。
已上架的船要整船重做时，新船从第 1 段重走，配表切换与删旧船见 [07-unity-ship](references/07-unity-ship.md) §9。

完整范例（全部是船皮）：`AIDocs/Christmas2026-ShipSkin-B/README.md`（2026-12-03 鮟鱇巨兽 / 海象堡垒，全 8 段跑通）、
`AIDocs/Christmas2026-ShipSkin-C/README.md`（2026-12-04 ~ 12-07 发条玩具舰 / 白天鹅彩舟 / 企鹅玩具舰：刚体转动件绑骨、真实烟雾、鼓肚船吃水、整船重做替换已上架的船）；
更早的同产线记录：`AIDocs/December-NoReplace-Raffle/ship_concept/README.md`（金树星辉号：天马底 + 圣诞件，含航迹 / 命中特效）、
`AIDocs/BlackFriday-MarchSkin/unity_hero/README.md`（铜羽战扇 / 午夜黑豹：发光 shader 产线的起源、水线浪花、装扮页预览大小）。

## 目录约定

- `AIDocs/<功能>/`：`README.md`（顶部资产类型卡，往下按阶段写流水账：做法、用户原话、结论、产物路径）+ 各阶段脚本 + 小图（jpg 对比图、审阅页）+ GRFal 参数 / 返回 json。
  建议子目录：`concept/`、`3d/`、`rig/`、`anim_<K>/`、`fx_<K>/`、`unity/<Prefix>/`（装配读的参数表）+ `unity/shots/`。
- 仓库外大文件目录（例 `D:/X3/tmp/<功能>/`）：GLB / FBX / blend / 逐帧 PNG / 2048 贴图，不入库。README 里写清楚它们在哪、怎么重建。
- 每段的**按模型定制脚本**（骨骼与权重、特效、导出、参数表）不通用：从范例目录复制到新功能目录再改；通用的检查 / 渲染 / 烘焙 / 落工程脚本直接用本技能 `scripts/`。

## Blender 约定（所有类型共用）

- Blender 5.2 无头：`blender -b … -P <脚本> -- <参数>`。**输出目录一律绝对路径**：相对路径时帧会静默写不出（日志照样 RENDERED、退出码 0），跑完先数文件再信日志。
- 摆正后网格物体固定叫 `Ship`、骨架叫 `ShipRig`（历史命名，非船资产也照用：`render_check` / `render_anim` / `bake_*` / `export_fbx` 都按这两个名字找）。
- 正面朝 +Y、上 +Z、底贴 z=0；**Blender 工作尺度缩放到 7 m**（`prep_rig.py` 的 `len` 缺省 7.0）：渲染脚本的固定机位按这个尺度调好，游戏里的真实大小在 Unity 侧用缩放对齐参照。
  高过长的（塔、建筑）传 `fit=max`；形状和 7 m 船差得多时，渲染脚本加环境变量 `FRAME=auto` 按包围盒取景。
- 动作段不是船皮的 idle / walk / attack 时：`render_anim.py` 用 `ACTS="idle:180:1,attack:270:0,…"`、`render_check.py poses` 用 `PICKS="idle:0,attack:90,…"`，名字与 blend 里的 action 一致。
- 棚拍 HDRI 随 Blender 安装位置解析，环境变量 `SHIP3D_HDRI` 可覆盖。

## 全程规矩（每条都踩过）

- **方向选择交给用户**：新资产「做成什么样」只摆候选 + 各自优缺点（可以写推荐），用户点名前不提交混元——GRFal 任务提交后撤不回。作废的结果留档、README 记一笔，不删。
- **对标只抄被点名的那一维**：用户说「参考 X」没点名时，只取档位 / 质感 / 精致度 / 发光强度，造型必须一眼看出不同；参考图仍要照传来锁画风。
- **概念图只画模型**：不画烟、火、粒子、光晕、发光窗；发光与特效到第 6 段在引擎里做。
- **用户在审阅时的口味是这个资产的定稿条件**（例：「不要火元素」「不是呼吸光」「攻击不做特效」），写进 README 往下游照搬，不外推成普适规则。
- **给用户看图一律贴原图**（Read 原图进会话 + 一句说明），不要只给文件名；拼图只给自己检查用。审阅页（html）用 Edge 打开 `file:///…`。
- **不覆盖已确认的产物**：新一轮出图 / 新版本另存 `v<N+1>` 或带后缀；进工程的已有资源重跑时保留 guid。
- **图片入工程前必须压缩**（`stage_model.py` 内置 pngquant），对照同类资源的 KB/MP 判断压够没。
- **亮度要对齐同类现网资产**：按类型卡量的参照分位提亮（`brighten_atlas.py --target`，缺省只抬不压）；船皮还要登记材质观感参数 `FxLook`。
  只做烘焙不提亮，船皮进游戏两次被说「偏黑」；参照类型不同时亮度差别很大（上面样例中位 0.338 对 0.138），不要拿船皮的目标套别的类型。
- **Unity**：只在 Unity 打开的工作区装配；每次发 Editor 命令前单独查 `isPlaying`，Play 里不编译；代码全改完只编一次；不关 Unity；进 Play 前不在 Play 的，看完要退出。
- **git 提交由用户做**；破坏性 git 命令先问。共享装配代码（船皮是 `FestivalHeroShipBuilder*.cs`）有改动时，汇报里点明回归面（已上线的同类资产）。

## 脚本清单（`scripts/`，路径相对本技能目录）

| 阶段 | 脚本 | 用法要点 |
|---|---|---|
| 公共 | `_grfal.py` | 定位 `call_grfal.py`（`GRFAL_CALL_SCRIPT` 或用户级 grfal-api / grfal-api-full 技能）、同步调用、收 URL |
| 类型卡 | `ref/probe_ref.py <参照 prefab> [--scan <目录>] [--no-dk]` | 纯读文件：组件、材质与 shader、贴图尺寸、模型文件、动画片段（帧数 / 循环）、DK 与引用它的 tsv |
| 1 | `concept/gen_concepts.py <spec.json> <输出目录> [key…]` | seedream 批量出概念图；spec 写法见 01（款式表键名 `items`，旧 `ships` 也认） |
| 3 | `model3d/run3d.py <概念图> <前缀> <大文件目录> <记录目录> [face_limit]` | 去背景 + 混元 3.6 |
| 3 | `model3d/render_preview.py`（blender，只读 GLB）+ `make_sheet.py` | 8 方位 + 大地图俯 50° 预览、对比 sheet（按包围盒取景，与尺寸无关） |
| 4 | `model3d/remesh.py <记录目录> <大文件目录> <前缀…> [-v h3d12k,auto,tri12k,h3d<N>k] [--dry-run]` | 缺省只跑 Hyper3D 12000 一档（省额度）；面数预算不同按 `h3d<N>k` 点档；`--dry-run` 只打印参数 |
| 4 | `model3d/remesh_check.py`、`remesh_sheet.py`、`edge_probe.py`、`cull_check.py`（blender） | 面数 / 拓扑统计（也用来量参照的面数）、对比图、长边伪影判别、单面露缝检查 |
| 4.5 | `rig/prep_rig.py`（`flip` / `wide` / `len=` / `fit=`）、`grid_overlay.py`、`render_check.py`、`render_anim.py`、`make_review.py`、`export_fbx.py`、`eye_ray.py` | 摆正 + 刻度三视图、权重 / 极值帧、逐帧、审阅页、FBX 导出自检、表面点定位 |
| 5 | `bake/bake_light.py`、`mix_gloss.py`、`brighten_atlas.py`（`--measure` 只量分位）、`bake_preview.py` | Cycles 烘焙（默认 v2 光泽系数）、不重烘重混、**图集按分位提亮到参照亮度**、三种看法对比 |
| 6 | `fx/fx_spots_label.py` | 补点标注图加编号图例（打点渲染脚本按模板改） |
| 7 | `unity/stage_model.py`（`--dest-dir` 资源根）、`register_dk.py`、`play_shot.py` | 落工程（pngquant + meta 模板）、DK 登记、Play 截图（可临时关 UI） |

按模型定制的模板（船皮）在 `AIDocs/Christmas2026-ShipSkin-B/`：`rig/probe.py`、`rig/rig_creature.py`、`rig/fx_spots.py`、`rig/creature_fx.py`、
`unity/creature_unity_export.py`、`unity/creature_fx_data.py`；`AIDocs/Christmas2026-ShipSkin-C/rig/`（刚体转动件、烟雾、特效预览新模板）；
Unity 侧 `client/Assets/Editor/BlackFridayMarchSkin/FestivalHeroShipBuilder.*.cs`。

## 每段结束怎么汇报

- 贴审阅物（原图 / 截图），写清这一段做了什么、关键数字（面数、贴图 KB、亮度分位、循环接缝差值、装配残差）、自检结论、哪些没验证。
- 需要用户拍板的（方向、档位、特效清单）只问这一个决定，附推荐；其余直接往下做。
- README 同步写好这一段，下一个人（或下一次会话）只看 README 就能接着做。

## 旧名索引

| 旧标识 | 现状 |
|---|---|
| 技能 `x3-ship-skin-3d` | 2026-12-10 改名 `x3-model-3d`，船皮内容全部保留在本技能 |
| `scripts/unity/stage_ship.py` | 改名 `stage_model.py`，缺省资源根仍是船皮目录，参数不变 |
| `scripts/unity/register_ship_dk.py` | 改名 `register_dk.py`，参数不变 |
| `references/07-unity.md` 里的船皮装配 §0~§8 | 移到 `references/07-unity-ship.md`（章节号不变）；§0 / §6 的通用部分抽到 `07-unity.md` §1 / §3，§9「整船重做」为新增 |
