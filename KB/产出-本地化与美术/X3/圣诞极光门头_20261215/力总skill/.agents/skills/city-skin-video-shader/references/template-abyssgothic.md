# 对照模板：幽绿古堡 v3（Skin 1042，不入游戏）

2026-12-03 原型。用户在 Editor 实机看过后确认「目前看还不错」，并定「这款不入游戏，但可以作为对照模板」。
工作目录：`AIDocs/city-skin-video-shader/AbyssGothic/`（下文路径均相对它）。

> 本目录由技能化之前的原型脚本生成（原型脚本已删）。文件名与技能约定不同：首帧 `input/gothic*_first_frame_1152x1536.png`、
> 重画底座在 `base_v2/`；布局文件里已写好 `first_frame` 路径，技能脚本可以直接在本目录上跑。
> 技能脚本以它为基准复跑过：首帧、C1 的 1x/2x 图集逐像素一致（见 SKILL.md「本技能的验证状态」）。
> 2026-12-03 已精简：中间截图、旧格式图集、未选中的底座原图、预览页、原型脚本、Unity 原型资源都已删除。

## 一眼看效果

| 看什么 | 文件 |
|---|---|
| 游戏内默认缩放（关 UI） | `frames/unity/r9_v3_small.png` |
| 游戏内带 UI | `frames/unity/r10_live_ui_small.png` |
| 主城放大两个时刻（浪花在动） | `frames/unity/r9_v3_zoom_0.png`、`r9_v3_zoom_2.png` |
| 改前（悬空）vs 水线方案（已否决） | `frames/unity/r8_before_after.png` |
| 预览页定帧（同一时刻：预览 / 静态原画 / 原视频） | `frames/shot/C1_1x_t1.50_near.png`、`_static.png`、`C1_t1.50_video.png` |
| 可交互预览页（不入库，随时重建） | `python .agents/skills/city-skin-video-shader/scripts/build_preview.py AIDocs/city-skin-video-shader/AbyssGothic C1 B` → `preview_C1_B.html`（约 15MB） |
| 原视频与关键帧条 | `video/C1.mp4`（备选 `C2.mp4` 未提取；原画版 `A.mp4`、`B.mp4`）、`frames/check/*_strip.png` |

## 配方（复用时照抄改写）

prompt 原文全部在 `job.json`：`prompt.subject / static_parts / effects`（视频）、`base.keep / base.variants`（重画底座）。
要点：effects 逐条写位置、颜色、节奏；static_parts 列全；重画底座的三种写法（高峭壁 / 礁石 / 岩岸）都在里面，本次选 **V3 岩岸**。

| 步骤 | 本模板的选择 | 结果 |
|---|---|---|
| 是否重画底座 | 是（原立绘是倒锥浮空岛） | 三种底座见 `base_v2/_check_*_onsea.png`；V1 抠后岩脚下礁石悬空，V2 浅滩边缘碎，V3 最干净 |
| 对齐 | 手量 scale 0.67、偏移 (-2, -154) | 技能的自动配准给 0.682 / (-8.2, -180.1)，更准；新皮肤用自动的 |
| 立绘压缩 | pngquant 65-95 | 1273KB → 411KB，预乘 PSNR 40.6 dB |
| 视频 | 只给首帧，`--base`（加浪花句），出 C1、C2 两条 | 选 C1 |
| 提取 | fade 0.75s、loop-start 1.0s、band-ymax 932、out-lum 0.015 | 见下表 |
| Unity | 加宽面片左右各 64 原画像素，关水影，删粒子特效组件 | 原型资源已删（不入游戏）；要在游戏里重看：`to_unity.py AIDocs/city-skin-video-shader/AbyssGothic C1` 重新生成（命名 `_VideoFx_C1`），再按 SKILL.md 第 6 步 |

## 质量指标（新皮肤拿来比）

复核：`python -c "import json;r=json.load(open('out/C1_1x/report.json',encoding='utf-8'));print(r['first_frame_mad'],r['stab_shift_max_px'],r['cut_at_frame'],r['loop'])"`
（在模板目录下执行；B 版同理把 `C1_1x` 换成 `B_1x`，B 的漂移字段名是旧的 `stab_shift_max_px_halfres`）。

| 指标 | C1（模板） | B（原画版） | 判读 |
|---|---|---|---|
| `first_frame_mad`（视频首帧 vs 输入，岛内，0~255） | 5.86 | 7.65 | > 10 说明模型重新取景，重出 |
| `stab_shift_max_px`（整岛漂移，视频像素） | 0.253 | 0.057 | > 1 要看稳像是否生效 |
| `cut_at_frame`（尾部跳帧截断位置） | 121（未截） | 121（未截） | 截得很早说明尾部跳回构图 |
| 循环长度 / 帧数 | 3.25 s / 39 帧 | 4.25 s / 51 帧 | 浪花版跳过了第 1 秒 |
| 1x 单帧分辨率 | 312x292 | 256x261 | 覆盖范围越大单帧越糊，嫌糊用 2x |
| 动态裁剪区（画布像素） | [0, 272, 1152, 1350] | [96, 264, 1058, 1248] | 超出立绘框（64..1088 × 232..1436）就要加宽面片 |

## 观感判据（用户认可的样子）

- 默认缩放下：岛坐在海面上，岩脚一圈白浪，外圈细波纹往外扩；窗光、萤火、孢子在动但不抢眼。
- 拉到最近：建筑与原画同样清晰（建筑不在动态层里）；孢子是柔和小光点，比视频里略软。
- 已知不足：3.25 秒固定循环，盯一座城久看能看出重复；城堡上半部是 seedream 重画的，与原定稿细节不完全一样。

## 目录内容

`job.json`（配方 + 四条视频的 task_id）、`input/`（两版首帧与布局）、`video/`（A/B/C1/C2）、`base_v2/`（选中的 V3 底座原图、抠图、对齐版与压缩版，三种底座的海面对比图与 prompt）、
`out/C1_1x|C1_2x`（模板图集）、`out/B_1x`（原画版图集，作指标对照）、`frames/`（关键帧条、预览定帧、游戏内截图）、`README.md`（原型过程记录）。
