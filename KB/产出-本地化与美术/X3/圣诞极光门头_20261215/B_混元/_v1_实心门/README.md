# 极光圣夜馆 B ｜资产类型卡

参照 client/Assets/Res/Furniture/Prefabs/Door/Skin15/Furniture_{Door,Wall,Column}_Skin15.prefab。probe_ref 实测三件均用 X3/Tavern/AddLight_Shadow，材质队列 -1 继承 Geometry 2000，背面剔除。Skin15 门另带 512 道具图，本案门与墙柱各一张 1024 _BaseMap。静态无动作，正面 +Y，上 +Z，酒馆俯角 28°。Path_FurnitureSkin.asset 中 DK_Furniture_{Door,Wall,Column}_Skin15 由 FurnitureSkin__FurnitureSkin.tsv 引用。后续按 Skin13 独立模型接入，由主会话负责。

|部件|Skin13 实测三角面|XYZ 尺寸 m|本案上限与目标|
|---|---:|---|---|
|门|5986|6.036 × 2.820 × 4.552|6000，X 在 ±3.1，深度 ≤2.5，高 ≤4.54|
|墙|52|6.088 × 0.528 × 1.982|600，X -3.04 至 3.06，深 0.50，高 2|
|柱|444|1.301 × 1.301 × 2.697|800，1.04 × 1.04 × 2.26|

brighten_atlas 实测 p10/25/50/75/90/99

|参照|分位|
|---|---|
|13 门|.202 .249 .332 .459 .573 .749|
|13 墙|.242 .288 .363 .489 .557 .697|
|15 门|.052 .082 .131 .344 .708 .928|
|15 墙柱|.068 .091 .137 .409 .708 .944|

## 输入

直接沿用已选 概念/cuthouse_0_1254x1254.png，窗内暖色与穹顶极光保留，不新增粒子、光晕或概念批次。大文件在 D:\X3\tmp\xmas26_door_B。

## 成品审阅

先看 [概念与成品](成品/vs_concept.png) 和 [酒馆拼接](成品/render_tavern.png)，再看 [28°](成品/render_28_28.png)、[正面](成品/render_0_0.png)、[高模八视角](成品/highpoly.jpg)、[重拓扑](成品/retopo.jpg)、[门体单面检查](成品/cull.jpg)。

## 路线与取舍

1. run3d.py 直接复用选定去底版作为 cut.png。混元 3.6 generate_3d 任务 `generate_3d_585bef7b_1797302307`，face_limit 1000000，实出 990176 三角面、三张 4096 PBR，原始尺寸 0.876 × 0.616 × 0.733。完整楼体含背部连续暖窗，正面朝 −Y。
2. remesh.py 预检后只跑 h3d6k，Hyper3D Low Poly 任务 `remesh_3d_model_18356f73_1797302698`，bake=true，5994 三角面、三张 2048 PBR，原始尺寸 1.902 × 1.332 × 1.582。两个任务均用 check-task 与返回 GLB 对上。参数和结果见记录目录，模型在 D:\X3\tmp\xmas26_door_B\HY_Aurora。
3. prep_rig.py flip fit=max len=7 转正，再由 fit.py 按真实尺寸分别缩放三轴。保留完整背壳，压缩进深，避免开背后从俯视角穿帮。相对概念图门体更宽，舵轮偏小，铃铛、礼盒和树枝细节有所简化。
4. bake_light.py 在 door.blend 上跑 Cycles 2048、48 采样，光照 p25/50/75 为 .565/.683/.911。法线、去金属漫反射、独立光泽合成后在线性空间缩至 1024。门图经 brighten_atlas 下限检查已够亮，保留原亮度，雪顶高光高于参照。重拓扑将顶星压成菱形，crown.py 局部重建八芒星和两枚塔尖，用同张烘焙图取色，并下延后檐小装饰接触面。
5. atlas.py 取门体烘焙后正投影的窗格、瓦、包边、石基、雪和冰晶，留边打入共用图集。modules.py 在 Blender 独立构建四窗墙与八角柱，柱帽和雪檐共用雪纹。连续窗首次拼接偏亮，墙柱按 Skin13 中位和 Skin15 亮部调低。两张图均 1024²，落盘复测 p10/25/50/75/90/99 分别为门 .187/.278/.336/.556/.827/.984，墙柱 .190/.255/.355/.490/.681/.910。

## FBX 回读实测

Blender 4.2.3，FBX_SCALE_UNITS、-Z 前、Y 上，静态 MESH，单材质、单 UV。以下为重新导入后的 Z 上坐标，单位米。

|文件|三角面|X|Y|Z|
|---|---:|---|---|---|
|Furniture_Door_Skin16B.fbx|5976|−3.08 至 3.08|−1.24 至 1.24|0 至 4.53|
|Furniture_Wall_Skin16B.fbx|552|−3.04 至 3.06|−0.25 至 0.25|0 至 2.00|
|Furniture_Column_Skin16B.fbx|364|−0.52 至 0.52|−0.52 至 0.52|0 至 2.26|

门绑定 Furniture_Door_Skin16B.png，墙柱共用 Furniture_Wall_Column_Skin16B.png。scene.py 重新导入三件，以烘焙底色单面渲染。门居中，墙原点 X 取 −12.21、−6.11、6.09、12.19，柱心在 ±3.05、±9.15、±15.25。28° 拼接图未见背景漏缝。重拓扑线框有延伸线，edge_probe 在原低模检出 9 个细长三角形，最终门体六向单面检查和成品机位未见对应穿刺或明显穿洞，未做水密性保证。

## 复现及待验

已有 D 盘中间件时运行 high.ps1 可复出高模审阅，finish.ps1 door 再 finish.ps1 all 重建交付。门体导出依赖 D 盘 door.blend 和 bake/Aurora_lit_1024.png。原图、低模检查及日志保存在 D 盘工作目录。

本次只交付门、墙、柱及两张图集。未开 Unity，未改主仓，未做 git。主会话接入时按 Skin13 核对 prefab 锚点、内外朝向、转角拼接、阴影及酒馆实际灯光，尤其留意雪顶高光和门前树的暗部。未验证真机和压缩后效果。
