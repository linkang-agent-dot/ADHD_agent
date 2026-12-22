# 派单 B：照力总 x3-model-3d 产线，用混元 3D 做 26 圣诞拜访门头「极光圣夜馆」

## 用户原话（按时间顺序）
- 「门头可以出一套下新的……你让gpt 6.3 给你出个门头」
- 「肯定是可以做的，不要做换色设计，就是一套重做」
- 「你也可以让6.3直接bldener做」
- 「可以让他参考力总的skill；走两个方向都看看」（指 x3-model-3d 和 city-skin-video-shader）

## 背景
X3 的拜访礼包卖一套酒馆门头装扮（门、墙、柱三件 3D，加地板、墙纸）。旧的几版都是在旧楼型上换色，被否了，要整套重做。
同时在跑两个方向，最后由用户挑：
- **A 方向**（另一个会话在做，你别碰它的目录 `成品\`、`过程\`）：Blender 里手工低模建模，加 GPT 出的材质图集。
- **B 方向（你）**：照力总的 `x3-model-3d` 产线，用概念图生成混元 3.6 高模，再重拓扑成低模，烘焙光照，导出 FBX。

## 必读
- 产线技能：`C:\ADHD_agent\KB\产出-本地化与美术\X3\圣诞极光门头_20261215\力总skill\.agents\skills\x3-model-3d\SKILL.md` 及 `references/01~05`、`07-unity.md`。脚本在它的 `scripts/` 下，`_grfal.py` 会定位用户级 grfal-api。
- `city-skin-video-shader` 是 2D 主城动态化，技能自己写了不适用 3D FBX，门头不用它。
- 设计稿（已由用户方选定，**直接用，不再出概念批次**）：`概念\house_0_1254x1254.png`，去底版 `概念\cuthouse_0_1254x1254.png`。要点：弧形翘角蓝瓦雪顶加冰凌，正中银色舵轮镶冰晶雪花徽，琉璃穹顶加金星，两侧弧形暖光大窗，木质双开拱门，檐下银铃和雪花旗，门口两棵圣诞树加礼盒。产线规矩「概念图只画模型、不画发光」：要送混元的话，可以先用 GPT 出一张同设计的白天正面或 3/4 视角干净版（不要光晕和粒子），再送混元。

## 资产类型卡（先填，写进 `B_混元\README.md` 顶部）
参照现网门头：`C:\x3-project\client\Assets\Res\Furniture\Prefabs\Door\Skin15\Furniture_Door_Skin15.prefab`（另有 Column、Wall 同目录）；独立建模的先例是 Skin13（`...\Prefabs\Door\Skin13\`）。用 `probe_ref.py` 量 shader、贴图、DK；面数用 `remesh_check.py` 量 `参考_Skin13\*.FBX`。已知：
- Unity 材质只采样 `_BaseMap` 一张图（1024），**门一张图集、墙和柱共用一张图集**；没有动作段（静态，4.5 段只做摆正）。
- 机位：酒馆场景斜俯约 28°（参照 `C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五黑金门头_20261019\成品_Skin14\unity渲染\door14_28_28.png`）。
- 尺寸（Blender 导入后，Z 朝上、正面 +Y，单位米）：门 x ±3.08、y ±0.42、z 0~3.61。万圣 Skin13 的门体到 y ±1.25、z 4.54，所以可以往前伸、往上加高，**但 x 不超过 ±3.1**。墙 x -3.04~3.06、y ±0.25、z 0~2.0，沿酒馆一圈重复，两端首尾相接。柱 x/y ±0.52、z 0~2.26。**最终 FBX 要按真实尺寸导出**（产线的 7 m 工作尺度只在 Blender 里用，导出前缩回）。
- 三角面预算：门 ≤ 6000（Skin13 门体三件合计约 6000），柱 ≤ 800，墙 ≤ 600。
- 亮度：照 `brighten_atlas.py --measure` 量 Skin13、Skin15 的贴图分位，向它们对齐。

## 拆件
混元出的是一整栋楼。门 = 楼的正立面整体（重拓扑成 ≤6000 三角）。墙和柱要能重复拼接，混元很难直接出：从高模上截一段墙身和一根柱子做低模，或者按楼的材质在 Blender 里建简单的墙柱，再把烘焙出的图集套上去，保证和门是同一套材质观感。怎么拆由你定，报告里写清楚。

## 工作目录和大文件
- 审阅物、脚本、README：`C:\ADHD_agent\KB\产出-本地化与美术\X3\圣诞极光门头_20261215\B_混元\`
- GLB、blend、逐帧图这类大文件：`D:\X3\tmp\xmas26_door_B\`（C 盘只剩约 7G，大文件不许写 C 盘）
- Blender：`D:\Tools\Blender\blender.exe`

## 不要动的
- 不改 `C:\x3-project`，不做 git，不开 Unity（第 7 段入 Unity 由我做）。
- 不碰 A 方向的 `成品\`、`过程\`、`报告.md`。

## 交付（`B_混元\成品\`）
- `Furniture_Door_Skin16B.fbx`、`Furniture_Wall_Skin16B.fbx`、`Furniture_Column_Skin16B.fbx`：真实尺寸，-Z 前、Y 上，导出参数参考 `..\..\黑五黑金门头_20261019\脚本\export_props_fbx.py`
- `Furniture_Door_Skin16B.png`、`Furniture_Wall_Column_Skin16B.png`（1024，烘焙加提亮后）
- 渲染：`render_28_28.png`、`render_0_0.png`、`render_tavern.png`（门加左右各两段墙、中间夹柱）、与概念图并排的 `vs_concept.png`
- 混元高模对比 sheet、重拓扑对比图（产线 3、4 段的审阅物）
- `README.md`：类型卡、各段做法、GRFal 任务 id、面数和包围盒实测、没验证的项

## 怎样算做完
- 三个 FBX 的面数和包围盒在约束内（贴实测数）。
- render_tavern 拼接处无缝。
- 和概念图放在一起，一眼能认出是同一栋楼。
- GRFal 或混元失败就停下，写报错原文，不交替代品。
