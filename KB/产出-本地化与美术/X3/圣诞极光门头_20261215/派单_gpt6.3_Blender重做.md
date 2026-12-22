# 派单：用 Blender 整套重做 26 圣诞拜访门头「极光圣夜馆」

## 用户原话（按时间顺序）
- 「门头可以出一套下新的……你让gpt 6.3 给你出个门头」
- 「可以做啊，别烧脑了」
- 「肯定是可以做的，不要做换色设计，就是一套重做」
- 「你也可以让6.3直接bldener做」

## 目标和为什么
X3 的拜访礼包卖一套酒馆门头装扮，$99.99。之前两版都不合格：v1 是黑五 Skin15 的程序改色；v2 是在 Skin06 的楼型上重画贴图。两版的楼还是那几栋旧楼，用户明确否决「换色设计」。
这次要**新楼型 + 新贴图 + 新门前道具，整套重做**，用 Blender 建模，产物能直接进 Unity。

设计稿用你上一轮 GPT 出的概念图：`概念/house_0_1254x1254.png`（去底版 `cuthouse_*`）。要点：弧形翘角蓝瓦雪顶加冰凌，正中银色舵轮镶冰晶雪花徽，顶上琉璃穹顶加金星，两侧弧形暖光大窗，中间木质双开拱门，檐下挂银铃和雪花旗，门口两棵圣诞树加礼盒。可以为了低模和可读性做简化，但轮廓必须一眼能认出这张图。

## 工作目录
`C:\ADHD_agent\KB\产出-本地化与美术\X3\圣诞极光门头_20261215\`
- 参考：`参考_Skin06\`（现役门头三件 FBX + 贴图，黑五骨架）、`参考_Skin13\`（万圣，独立建模的先例）、`概念\`
- 产物写 `成品\`，过程稿写 `过程\`，报告写 `报告.md`
- Blender：`D:\Tools\Blender\blender.exe`（后台用 `-b --python`）
- 可以照抄、改用的现成脚本：`C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五黑金门头_20261019\脚本\`（build_bf.py 道具库与盒投影 UV、export_props_fbx.py 导出、render_door.py 渲染、tone_match.py 加 tone_lut_unity_tavern.npy 亮度校准、probe_bbox.py）。先读同目录的 `_目录说明.md`，里面有 Unity 导入的坑：270° 轴、材质重映射不生效、亮度偏暗 26%。圣诞试做的脚本在 `..\圣诞门头_AI试做_20261019\脚本\`。

## 不要动的
- 不改 `C:\x3-project`，不做 git 操作，不开 Unity（Unity 导入和入库由我做）。
- 不动 `参考_*` 和 `概念\`。

## 技术约束（Blender 导入 FBX 后的坐标，Z 朝上，门的正面朝 +Y）
现役槽位（Skin06 实测包围盒，单位米）：
- 门 Door：x -3.08~3.08，y -0.42~0.42，z 0~3.61
- 墙 Wall：x -3.04~3.06，y -0.25~0.25，z 0~2.0。墙会沿酒馆一圈重复摆放，两端要能首尾相接
- 柱 Column：x/y ±0.52，z 0~2.26。放在墙段之间
- 万圣 Skin13 的门体做到 x ±3.02、y ±1.25、z 0~4.54。所以门可以往前（+Y）伸出道具、往上加穹顶，**但 x 宽度不能超出 ±3.1**，墙和柱的截面尺寸要和 Skin06 一致，保证拼接不穿帮。
- 三角面预算：门含门前道具 ≤ 6000，柱 ≤ 800，墙 ≤ 600。
- 材质：门一张 1024 图集，墙和柱共用一张 1024 图集。和现役一样：门 `Furniture_Door_Skin16.png`，墙柱 `Furniture_Wall_Column_Skin16.png`，Unity 材质只采样 `_BaseMap` 一张图。每个物体只用一个材质。图集画面用 GRFal 的 GPT 出：先出各材质块（蓝瓦雪顶、冰晶银饰、暖窗、木门、白石墙身、松针、礼盒包装、缎带等），再拼成图集，用盒投影或分块 UV 铺进去。不许纯色块，第一版纯色会像塑料，已经被否过。
- 地板 `Furniture_Floor_15.png`、墙纸 `Furniture_wallpaper_Base_15.png`（1024，可无缝平铺）：你上一轮 GPT 出过 floor/paper 原图，可以接着用或重出，风格要和新楼一致。

## 交付（`成品\`）
1. `Furniture_Door_Skin16.fbx`、`Furniture_Wall_Skin16.fbx`、`Furniture_Column_Skin16.fbx`：物体名和网格名同文件名，导出参数照 export_props_fbx.py（-Z 前、Y 上，FBX_SCALE_UNITS）。
2. `Furniture_Door_Skin16.png`、`Furniture_Wall_Column_Skin16.png`、`Furniture_Floor_15.png`、`Furniture_wallpaper_Base_15.png`。
3. `Skin16.blend`：能直接打开转着看。
4. 渲染（经过 tone_match 校准）：`render_28_28.png`（同黑五 `door14_28_28` 机位）、`render_0_0.png` 正面、`render_tavern.png`（门加左右各两段墙、中间夹柱，看拼接）、`render_vs.png`（和 Skin06、Skin13、Skin10 同机位并排）。
5. 2D，全部以新楼的渲染图做参考图，用 GPT 重出，保证和 3D 是同一栋楼：
   - `img_Activity_xmas26_visit_bg.png`：540×960，楼在上方约 40%，下方渐暗留给 UI
   - `img_Activity_xmas26_visit_pack.png`：368×260，透明底，楼加下方空白飘带
   - `icon_jiaju_xmas26_1/2/3.png`：256 透明底，分别是地板、墙纸、门头（横梁）。地板和墙纸图标照 bf26_1/2 的等距视角，门头图标直接用渲染图去底
   - `icon_global_xmas26_invitation.png`：256 透明底邀请函
6. `报告.md`：每个 FBX 的三角面数和包围盒（用 probe_bbox 实测）、GRFal 任务 id 和 prompt、还不满意的地方。

## 怎样算做完
- 三个 FBX 的包围盒在上面的约束内（报告里贴实测数），三角面数在预算内。
- render_tavern 墙、柱、门拼接处无缝无穿插。
- 我看 render_28_28 和 render_vs，要能一眼认出是概念图那栋楼，并且和 Skin06/10/13/15 都明显不同。
- 2D 图尺寸精确，透明底的图四角 alpha=0。
- 全程不许用程序改色代替 GPT 出图；GRFal 失败就停下，报告写清报错原文。
