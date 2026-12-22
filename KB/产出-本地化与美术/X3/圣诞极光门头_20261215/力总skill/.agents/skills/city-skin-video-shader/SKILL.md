---
name: city-skin-video-shader
description: >-
  X3 主城皮肤（岛屿皮肤）「AI 视频 → shader 动画」流水线：用 seadance25 给主城立绘出一段循环视频，
  把窗光、萤火、极光、星光、浪花、白汽等光效提取成差分序列帧，叠在原画上由一个 shader 播放（建筑保持原画清晰度），
  主城不再挂粒子特效；实心物体的位移（传送带礼物、转动钥匙）不做，所在区域排除保持静止。立绘「悬空」时先用 seedream 重画入海底座（不要用 shader 切水线）。
  覆盖：新主城效果图的出图要求（按差分设计、主体要大）、判定哪款主城能做、写视频 prompt、重画底座与抠图对齐、出视频、审片、提取图集、WebGL 预览自查、
  生成 Unity 资源（图集 / 材质 / 加宽面片 / prefab，共用工程里的 X3/World/CityVideoFx）、Editor 里换上新版看实机、用户确认后正式入游戏（DK / 图标 / 删旧版）。
  用户说「主城皮肤动起来」「主城动态化」「视频转 shader」「主城视频特效」「岛屿皮肤加动态」「把粒子做进视频」
  「主城像浮在空中 / 不像在海上」「照幽绿古堡那样做」，或处理 X3_World_CityVideoFx / Homeland_*_VideoFx /
  DK_Homeland_* 立绘主城（魔海四座、7 档等级岛屿等 4 顶点面片主城）时务必先用本技能。对照模板：幽绿古堡 v3（不入游戏）。
  不用于：3D FBX 主城（视频对不回模型 UV）、UI 特效 / 粒子特效（走 fx-prefab-headless）、
  通用出图出视频（走 x3-media）、主城特效皮肤 SkinType 6（走 AIDocs/city-effect）。
---

# 主城皮肤：AI 视频 → shader 动画

把主城立绘「做活」：一段 AI 视频里的**光效**动态（窗光、极光、星光、浪花、白汽、雪）变成叠在原立绘上的差分序列帧图集，
由 `X3/World/CityVideoFx` 播放。**建筑永远是原画（1024 宽）的清晰度** —— 这是本做法的长处，也是 2026-12-04 回到它的原因。

```
最终颜色 = 立绘(预乘, 线性) × (1 − 变暗比例) + 加亮量      两帧插值 · 按主城世界坐标错开相位 · 叠到真实海面上
图集 RGBA：RGB = sqrt(加亮量)，A = 变暗比例（线性贴图）；2048² 一页
```

**扬长避短（2026-12-04 圣诞工坊两款定论）**：差分画不出实心物体的位移（传送带上走的礼物、转动的钥匙、开合的门）——
这些区域在 `job.extract.exclude` 里圈出来清零，保持原画静止，只做光效。曾改走「整帧序列帧」（`extract_full.py`，每帧一张完整画面，
礼物、钥匙都能动）：单帧最多只有视频分辨率（24fps 两页时仅画布 0.24~0.29），**进游戏一放大就糊**，试过 12fps、6fps 原分辨率
（6 页图集）、拉伸填满、锐化都救不回来，用户「这个套路行不通，游戏里面看着很糊」→ 回到差分。整帧脚本与 shader 的
`_FXFULL_ON` 分支保留但不用。视频播放插件（AVPro 取帧喂材质）能走通，但每款常驻一个硬件解码器、滑动开关、模拟器卡死，风险大，没做。

## 对照模板（先看它）

**幽绿古堡 v3**（Skin 1042，2026-12-03 用户确认「目前看还不错」，**这款不入游戏，仅作对照模板**）。
工作目录 `AIDocs/city-skin-video-shader/AbyssGothic/`，文件索引、当时的 prompt 原文、各项质量指标与对照方法见
[references/template-abyssgothic.md](references/template-abyssgothic.md)。新皮肤出的每一步产物都拿它比：
首帧贴合度、循环长度、图集单帧分辨率、预览截图观感、游戏内默认缩放下的样子。

## 适用判定

只适用于**立绘式主城**：prefab 里用 `X3/World/City` 的主面片是 **4 顶点面片**、贴一张立绘。两种面片都支持：
obj（魔海四座 `Homeland_Abyss*`）与 Unity Mesh `.asset`（7 档等级岛屿共用的 `Tier/Mesh/homeland_card_quad.asset`，脚本只另建新网格、绝不改它）。
`init_job.py` 自动判定，不适用直接退出。3D FBX 主城、主材质不是 `X3/World/City` 的主城不适用——视频是平面画面，对不回模型 UV。

2026-12-03 扫描 Skin 表 SkinType=1 的 38 款：适用 11 款（魔海四座 1041~1044 + 等级岛屿 1001、2001~2006），其余 27 款不适用。
等级岛屿只过了判定和资源生成的自测，还没真正出过视频。复核（逐款跑判定，不留文件）：
```
python -c "import subprocess,sys,tempfile;sys.path.insert(0,'.agents/skills/city-skin-video-shader/scripts');from init_job import skin_rows;t=tempfile.mkdtemp();[print(r['ID'],r['Name'],'适用' if subprocess.run([sys.executable,'.agents/skills/city-skin-video-shader/scripts/init_job.py',r['ID'],'--workdir',t+'/'+r['ID']],capture_output=True).returncode==0 else '-') for r in skin_rows() if r.get('SkinType')=='1' and r.get('DK_Prefab')]"
```

## 工具与约束

- 视频只用 GRFal `generate_video` 的 **seadance25**；出图只用 **seedream**（透明底靠 grfal `remove_background` 抠，不换 gpt）。
- 所有脚本：`S=.agents/skills/city-skin-video-shader/scripts`，`python $S/<脚本>.py <workdir> ...`；每个脚本文件头有完整用法。
- 依赖：Python 3（numpy / scipy / Pillow / imageio_ffmpeg）、grfal 的 `call_grfal.py`（找不到可设 `GRFAL_CALL`）、pngquant、Edge。
- shader 只有一份：`client/Assets/Res/Shader/X3/World/X3_World_CityVideoFx.shader`（GUID 固定），改就改它。
- **现网资源一律不动**：新资源全部生成在原 prefab 目录下的 `VideoFx/`，游戏内预览只改内存里的 DK 映射。用户确认后才正式替换
  （做法见 [references/unity.md](references/unity.md) §正式入游戏），提交由用户做。
- 给用户看图：贴原图进会话，别只报文件名。

## 流水线

### 前置：新主城先出效果图（还没有立绘时）
效果图阶段就按「差分只做光效」设计，并告诉用户后面会补视频。下面几条是 2026-12-07 圣诞工坊两款重出两轮后定下的，
出图脚本依次是 `AIDocs/xmas-evo-lab/art-candidates/batch16_cityskin_static/`、`batch17_cityskin_premium/`、`batch18_cityskin_bigmain/` 的 `gen.py`，
prompt 原文抄 batch18 的 `COMPOSE` / `STATIC` 段：
- **会动的东西画成静止的**（用户「礼包这些尽量看起来是静止的元素」）：礼物码堆、上架、装车、挂饰；不放传送带、滑梯、轨道、吊车、管道这类
  「看着就该动」的机构——差分做不出实心物体的位移，只能排除成静止，静止的传送带一看就穿帮。
- **多放发光件**：窗、灯笼、串灯、蜡烛、星、极光玻璃，后面视频的光效全靠它们。
- **主体要大**（用户「两个主城皮肤的主体看着小，边缘小建筑太多导致看着平庸」）：主楼占岛顶约 75%，不要外圈城墙、塔楼、小房子、侧楼、门、桥，
  岛边只留一圈干净平台 + 少量礼物堆、路灯。batch17 的 `COMMON` 段要了「一整座城：城墙一圈 + 塔楼 + 院内小屋」，主楼因此只占中间一小块，别再这么写。
- **建筑要高级**（用户「房子看着略微普通，可以搞点高级得」，batch17 起写 premium）。
- **每款每轮最多 2 张**（额度）。在已选的图上改时把那张当参考图锁造型；全新设计用现网 2D 主城贴图只锁画风与机位（batch16 用的是丰收神殿、南瓜灯岬两张）。

选定后做成立绘式主城，结构照幽绿古堡：grfal `remove_background` 抠透明 → 1024×1204 立绘（岛宽 840、岛底落在第 970 行，下方留给重画的入海岩脚）
+ 4 顶点 obj 面片 + `X3/World/City` 材质，不带水影、不带粒子特效。范例脚本（按功能复制后改，不是通用脚本）：
`AIDocs/xmas-evo-lab/cityskin/make_src.py`（新建主城 prefab）；`make_src_v2.py` / `make_src_v3.py`（已有主城出新一版：立绘只写进新工作目录、
生成新 job.json，审片通过前不动工程立绘）。

### 0. 建任务
```
python $S/init_job.py <Skin表ID | DK_Homeland_xxx | prefab路径>
```
生成 `AIDocs/city-skin-video-shader/<SkinKey>/job.json`（prefab / 立绘 / 网格 / 材质 / 原粒子特效 DK 全部自动找好）。

### 1. 看立绘，写 prompt（job.json 的 `prompt` 段，英文）
Read 原立绘，写三句：
- `subject`：画的是什么（`gothic castle island`）
- `static_parts`：必须一动不动的部件（城堡、墙、塔、房屋、岩石、树干…）——写全，否则模型会让建筑跟着晃
- `effects`：要动的效果**逐条写清位置、颜色、节奏**（窗光呼吸、萤火在哪飞、孢子从哪往上飘、雾在哪、树叶落几片）

写法照模板 job.json 的原文。同时判断**是否悬空**：立绘下半截是倒锥 / 悬崖底部悬在空中（魔海四座都是）→ `base.redraw` 走第 2 步；
底边本身就是贴水的弧线（如回声魔山 `Homeland_Expd_01`）→ 跳过第 2 步。

### 2. 重画底座（仅悬空立绘）
悬空的立绘放在海面上就是「浮在空中」。**不要用 shader 切水线**（实测切口像「直接砍了一坨」，用户否决）——重画底座：
```
# 填 job.base.keep（上半部保留什么）与 base.variants（2~3 种底座：高峭壁 / 礁石 / 岩岸）
python $S/gen_base.py <wd> --dry-run        # 先看 prompt
python $S/gen_base.py <wd>                  # seedream 图生图，连海面一起画
python $S/matte_base.py <wd> V1_cliffs V2_reef V3_shore     # 抠透明 + 垫游戏海色出 _check_*_onsea.png
python $S/fit_base.py <wd> <选中的变体>      # 自动配准缩放+平移对齐原立绘，压缩，写回 job
```
挑图看 `_check_<变体>_onsea.png`：抠掉海水后**岩脚必须连着画面里的浪花/岸线**，岩脚下散落的孤立礁石会让岛重新"悬空"；
浅滩类底座抠出来边缘容易碎。对齐看 `_check_<变体>_align.png` 城堡无重影。

**默认只出一种底座：低岩一圈的岩岸**。2026-12-07 两款第二版对比「V3 岩岸 / V4 低岩一圈」都选了 V4（V3 底下有孤立礁石），第三版只出 V4 省额度。
prompt 原文见 `AIDocs/xmas-evo-lab/cityskin/make_src_v3.py` 的 `SHORE`（雪景题材，换题材改材质词）；`init_job` 生成的三个 TODO 槽位用不到的删掉即可
（`gen_base` 缺省跑 `base.variants` 里的全部键）。

### 3. 出视频
```
python $S/prep_input.py <wd> [--base]              # 立绘垫黑、补成 1152x1536 画布（立绘在 (64,232)）
python $S/gen_video.py <wd> C1 [--base] --dry-run  # 看 prompt
python $S/gen_video.py <wd> C1 [--base]            # 提交+轮询+下载，出 frames/check/C1_strip.png
python $S/gen_video.py <wd> C2 [--base]            # 同 prompt 再出一条备选（并发即可，视频任务总数 ≤ 20）
```
`--base` 时 prompt 自动去掉 floating、加「黑色是水面、岩脚一圈持续浪花」——黑底上的白浪提取出来就是加亮层，直接叠到游戏海面上。
默认只给首帧（`--mode first`）；首尾帧同图（`firstlast`）闭环更好，但画里本来就有的漂浮物会原地抽搐。

**视频 prompt 的要求（2026-12-03~12-07 用户逐轮定下）**：
- **只做光效**（窗光、串灯、星光、极光、白汽、浪花）。`static_parts` 把容易被带动的实心件逐个点名（转台、钥匙、盒盖、礼物、雪橇）；
  点名后模型实测仍会让小件轻微挪位（12-07 八音盒 J1 转台上的小人偶），默认视距下只有几个像素、预览与实机截图无残影时可以接受。
- **炫彩档（最高品质）第一版就上大件光效**：尖塔彩虹光柱、上空小烟花、金色星流螺旋上升、楼顶极光冠冕、串灯走马灯。只交「轻微氛围」会被打回
  （12-03「炫彩款更炫」，12-07 看完 J1「炫彩皮肤特效可以再炫酷一些」）。写法照 `AIDocs/xmas-evo-lab/cityskin/sleigh_v2_dazzle.py` 的
  `LEAD` / `COMMON_TAIL` / `FLAVORS`。
- **光带、光弧、光圈不许从主楼 / 城墙前面扫过**，prompt 写死：`No light beam, ribbon or arc ever sweeps across the front of the keep, the walls or the towers.`
  12-04 G1（用户点过）、12-07 K1 / K2 都出过，均淘汰。
- **几种口味同时出**（12-07 雪橇 K 极光 / L 烟花）：`gen_video` 在启动时读 `job.prompt` 拼 prompt，所以改好一种口味起一条，等它打出 `submitted`
  再改下一种。写回 `job.json` 时只改本变体那一条（`save_rec` 先重读磁盘再写），并发的几条不会互相冲掉记录，也不会把改过的 prompt 改回去。

**有「循环出」的物体（传送带上的礼物、流水线）时**（差分做法下这些区域会被排除，以下只在整帧做法里要紧，留作记录）：
只给首帧的视频里物体间距 / 样式不成周期，任何一段首尾都对不上，接缝必跳（2026-12-04 雪橇 G1：沿轨道试遍所有循环段，
首尾差最好也有 24.6）。两种做法：
1. **首尾帧闭环**（雪橇最终用的 H1）：`gen_video.py <wd> H1 --base --mode firstlast --duration 4`，整段 4 秒就是一个循环，
   传送带全程下行、片尾回到开头排布（三条实测末帧~首帧差 1.1，比正常相邻帧还小）。代价：① 首尾帧用原图时原图没特效，
   特效在每个循环首尾各约 0.5 秒淡出（「一呼一吸」）；用已审视频里特效齐全的一帧当首尾帧（`--frame`）特效能全程在，
   但 I1 实测出了礼物掉到雪地上滑走的穿帮；② 4 秒 = 96 帧，两页图集单帧只有画布约 0.24。
2. **把物体改成有规律的组**（用户提的，更推荐给新皮肤）：出视频前先用 grfal 改图，让传送带上的礼物统一样式、等间距；
   这样循环只要卡一个物体间距的整数倍就接得上，循环短、帧少、单帧更清楚。
seadance 时长 4~15 秒（`--duration`）。
Read 关键帧条：岛有没有动、特效是否持续到最后一帧、有没有凭空加东西。中断了用 `--resume` 续等，**别重提**。

**视频要先给用户审片再往下走**（提取 / 入 Unity 之后再返工代价大）。要机械运动（传送带礼物、转发条）或更炫的动效时，
在 `job.prompt.lead` 覆盖默认的「只要轻微氛围特效」那句。物体轨迹要写死起点 → 途经 → 终点（在哪消失）、同向同速等间距、
数量不变、不离轨不穿模，并点名上一版的穿帮（如「墙上不开新门」「码头不出现礼物」「光环不从楼前穿过」）。

用户审片后说「拿 D2 重做」：**用 D2 的提示词改错处、从首帧重出**（`job.prompt` 改 lead / effects 后换新变体名提交）。
⚠️ `--edit-from D2`（D2.mp4 当「参考视频」改写，指令写 `job.prompt.edit`）**改不动运动**：2026-12-04 圣诞两款实测 6 条，
与原片逐帧灰度差均值仅 1.3~5（满分 255），礼物轨迹原样复刻。它只留给「换物体 / 换颜色」这类不动轨迹的修改。

### 4. 提取图集（差分）
```
python $S/extract.py <wd> C1                                    # 普通视频
python $S/extract.py <wd> H1                                    # firstlast 闭环视频：自动整段一个循环、不交叉淡化、去掉与首帧重复的末帧
```
默认参数按变体自动选（重画底座的：跳过第 1 秒浪花起势、岛包围盒 65% 以下保留浪花；`job.video.<变体>.mode == firstlast` 的闭环视频
自动 `--loop-start 0 --fade 0` 并去掉末帧），一般不用调。看 `out/C1_1x/report.json`：
`first_frame_mad`（视频首帧与输入的岛内平均差，0~255；模板 5.86；> 10 说明模型重新取景了，先看预览里光效与建筑是否对位，错位才重出——
12-07 雪橇 L1 为 10.38，预览与实机对位正常，已入游戏）、
`stab_shift_max_px`（整岛漂移，模板 < 0.3）、`cut_at_frame`、`loop.loop_seconds`；Read `out/C1_1x/motion_heat.png` 看哪里在动。

**整岛漂移与塔尖锯齿**（12-07 实测）：雪橇 L2 漂移 1.13 像素，差分后塔尖一圈蓝黑锯齿描边，淘汰；八音盒 A2 漂移 0.87，按风险淘汰、选了 0.03 的 A1。
漂移小也会出锯齿：雪橇 A2 只有 0.19，水晶塔尖本身在视频里变亮变形，同样描边。所以同 prompt 备选的两条优先挑漂移小的，第 5 步 near 图要专看塔尖与细尖边缘。

**视频里有实心物体在动**（礼物走传送带、钥匙转、门开合）：先把这些区域圈进 `job.extract.exclude`（画布坐标多边形列表，
画布 = `input/first_frame*.png`），在原画上画出来核对范围，再提取；热力图里排除区应是暗的。不排除会在物体到达处留发亮残影、
离开处留发暗的坑。2026-12-04 圣诞两款：雪橇排传送带全段 + 底部小门，发条排螺旋滑梯 + 钥匙（多边形见各自 job.json）。
图集只用 1x（2048²，工程主城贴图上限 2048）；2x 是 2048×4096，不入工程。

### 5. 预览自查 → 给用户看
```
python $S/build_preview.py <wd> C1 C2          # → <wd>/preview_C1_C2.html
python $S/shot_preview.py <wd> preview_C1_C2.html C1 --res 1x 0.5 1.5 2.5
```
Read `frames/shot/` 的 near 图逐张自查（对 static 看有无黑点 / 黑环 / 排除区边缘的残影、塔尖与细尖边缘有无蓝黑锯齿描边，对 video 看光点是否保住），没问题再让用户看：
`Start-Process msedge "file:///<wd>/preview_C1_C2.html"`（内置浏览器面板打不开本地页）。

### 6. 进 Unity 看实机（用户选定变体后）
```
python $S/to_unity.py <wd> C1                         # 差分版（默认 --res 1x）：VideoFx/ 下的图集、_base 立绘、加宽面片、材质、prefab
python $S/unity_preview.py status                     # 单独一条：先看是否在 Play
python $S/unity_preview.py stop                       # 在 Play 就先停
python $S/unity_preview.py import <wd> C1             # 逐个导入并核对 GUID
python $S/unity_preview.py play                       # 进 Play、等登录
python $S/unity_preview.py apply <wd> C1 --clear-city-effect   # 内存改 DK、解锁并穿上、卸主城特效、进大地图
python $S/unity_preview.py shot <名字> --n 3 --no-ui  # 只拍场景
python $S/unity_preview.py revert <wd>                # 用户看完：DK 改回磁盘原值
```
游戏里主城 prefab 按 DK 缓存：Play 中改 DK 路径或换皮肤都不会重新加载，换看另一个变体要 stop + play 重来。
大地图的**云影**（全局 `_CLOUDSHADOW_ON`）会让主城整体暗到约 0.6~0.75 倍、海面不暗，与原版 `X3/World/City` 一致 ——
判「变暗」先关云影对照（`Shader.DisableKeyword("_CLOUDSHADOW_ON")`），别误判成序列帧问题。
然后把 Unity 窗口切前台让用户看。`apply` 改的是 Editor 内存里的 Path 资源对象本身，Play 重开**不保证**恢复原版，
期间点 DK 面板 Save 还会写进 `Path_*.asset`——看完必须 `revert`，再 `git status client/Assets/Res/Config/DisplayKey` 确认没写盘。
细节、材质参数含义见 [references/unity.md](references/unity.md)。用户确认用这一版后，换 DK、换工程立绘与道具图标、删上一版资源，
按 unity.md §正式入游戏 做。

### 7. 交付说明
写进 `<wd>/README.md`：选了哪条、各步参数、报告指标、截图路径、未验证项（真机、ASTC 压缩观感、性能）。

## 出问题先查
[references/pitfalls.md](references/pitfalls.md)：孢子丢光、萤火变黑点、玫瑰窗黑环、海面雾晕、像悬空、浪花不连、
预览黑屏、截图不出、Play 被踢回登录、Hub 重复打开报错等，每条都有原因和改法。

## 本技能的验证状态
2026-12-07 圣诞工坊两款第二版（雪橇 L1 / 八音盒 J1）与第三版（两款 A1）：`gen_base`（只出 V4_shore）→ `fit_base` → `gen_video` 新提交 →
`extract`（无排除区）→ 预览 → `to_unity --res 1x` → 替身进大地图截图 → 换 DK、换立绘与道具图标、删上一版，全链路实跑，
记录见 `AIDocs/city-skin-video-shader/XmasSleigh_v3/README.md`、`XmasWindup_v3/README.md`。
2026-12-10 `gen_video` 写回改成 `save_rec`（只改本变体、先重读磁盘）：只用临时目录模拟「两条并发 + 中途改 prompt」验证过，**未实证**真实并发提交。
2026-12-04 差分 + 排除区（圣诞工坊雪橇 H1 闭环 / 发条 F3）：`extract`（exclude）→ 预览定帧 → `to_unity --res 1x`（接管同名旧资源 GUID）
→ Unity Refresh + GUID 核对 → 替身进大地图 3 倍超采样截图，建筑为原画清晰度，全链路实跑通过。以下整帧版记录仅作历史。
2026-12-04 整帧版（圣诞工坊雪橇 G1 / 发条 F3，12fps 单页时）：`extract_full` → 预览定帧 → `to_unity` → Unity 导入（GUID 核对）→
替身进大地图实机截图，全链路实跑通过。24fps 两页 + ASTC 8x8 + 闭环（雪橇 H1）：提取、预览（换页与接缝定帧）、`to_unity` 实跑通过，
Unity 导入（GUID 核对）与替身进大地图连拍实机也通过（12-04，雪橇 H1 / 发条 F3）；关云影连拍 12 张亮度稳定（最暗/最亮 0.96）。旧差分版 `to_unity --res 1x` 回归：材质只多默认关闭的新字段。
**未验证**：真机 ASTC 观感与性能、拉到最近缩放的清晰度。
2026-12-03 用幽绿古堡数据复跑：`prep_input` 首帧、`extract` 1x/2x 图集与模板逐像素一致；`to_unity` 生成的 prefab 与导入设置与手工版一致；
`fit_base` 自动配准优于模板当时手量（城堡区梯度相关 0.585 对 0.296）；`gen_video --resume`、`matte_base` 真实调用通过；
等级岛屿（`.asset` 卡片网格）的加宽面片与 prefab 网格引用替换用借来的提取结果自测通过。
**未实跑**：`unity_preview` 的 import / play / apply（同一套调用在原型阶段手工跑通过）。
