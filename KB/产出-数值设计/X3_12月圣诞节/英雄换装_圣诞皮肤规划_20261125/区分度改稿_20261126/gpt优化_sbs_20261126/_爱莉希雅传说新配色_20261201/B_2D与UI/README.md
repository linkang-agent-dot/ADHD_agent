# B_2D与UI · 爱莉希雅传说皮新配色「冰蓝银霜」（104010）· 唯一入口

2026-12-01 ~ 12-02。规格：`../规格与分工.md` + `../../_赛米拉传说新配色_20261201/规格与分工.md`。读仓基准 `origin/dev_festival` 001e2ed0e0e（只 `git show` + `git lfs smudge`，主仓未改；LFS 全部取到）。

> **状态：6 件全部出完并亲眼看过，FINAL = `renamed/`（仓内命名 + 仓内相对路径）+ `renamed/manifest.json`。** `ELB/` 是同内容的临时代号版（复制关系，md5 一致）。不入库、不注册 DK（归配置 agent）。

## 一、产物清单

| # | 件 | 仓内路径（`renamed/client/Assets/Res/` 下） | DK | 规格 | 对应配置列 | 试了几次 | 结论 |
|---|---|---|---|---|---|---|---|
| 1 | 头像（Item 图标复用） | `UI/Spirits/Role/Character Portraits/Img_C_H_40_Skin10.png` | `DK_Img_C_H_40_Skin10` | 256×256 RGBA | HeroSkin[104010].DK_HeadIcon / Item[5304010].DK_Icon | 1 | 过 |
| 2 | 立绘 | `UI/Spirits/Role/FullLength/Role_F_40_Skin10.png` | `DK_Role_F_40_Skin10` | 1024×1536 RGBA | HeroSkin.DK_Fullbody | 1 | 过 |
| 3 | 英雄卡 | `UI/Spirits/Role/HeroCard/Role_C_40_Skin10.png` | `DK_Role_C_40_Skin10` | 308×420 RGBA | HeroSkin.DK_HeroCard | 1 | 过 |
| 4 | 展示 SBS | `Video/VideoRes/HeroSkin/elysia_skin10_entrance_sbs.mp4` | `DK_video_elysia_skin10_entrance_sbs` | 1216×1080 / 30fps / h264 High yuv420p / 0.73Mbps / 10.03s 301 帧 / 无音轨 / 左彩右 alpha | HeroSkin.DK_Video | 3 | 过，有小瑕疵（见第三节） |
| 5 | 礼包视频 | `Video/BlackGoldSkinPack/ElysiaIceSilver_Dressing.mp4` | `DK_video_skin_pack_elysia_icesilver` | 608×1080 / 24fps / h264 High yuv420p / 1.42Mbps / 10.04s / 无音轨 | Pack[2081012].RoleImg | 1 | 过 |
| 6 | 礼包封面 | `UI/Spirits/BlackGoldSkinPack/ElysiaIceSilver_Cover.png` | `DK_img_skin_pack_elysia_icesilver_cover` | 608×1080 RGB，= 礼包视频第 0 帧 | Pack[2081012].MainBg | 1 | 过 |
| — | 透明主稿（不进仓） | `ELB/ELB_master_rgba_1536x2048.png` | — | 1536×2048 RGBA | — | 2 | 过 |
| — | 主副色 | `配色hex.md` | — | 换装行 `#9FC5EA` / `#D3D2DD`；原色行建议 `#F8E5D8` / `#790F19` | HeroSkinChroma | — | 过 |

- 礼包两件的**文件名**是照返场 `FrostXmasPine_*` 写法自拟的（`ElysiaIceSilver_Dressing.mp4` / `ElysiaIceSilver_Cover.png`），DK 名沿用 D 的占位名，没换。
- `.meta` 没生成；现役同名件和哈妮礼包先例件的 `.meta` 已取到 `_现役参考/`，进仓时照它拷贝换 guid。
- 不做的件：新外框（规格明定）、切配色过场、Spine、俱乐部件（归 A）。

## 二、2D 四件：做法与自检

- **主稿抠像**（本地脚本，没用 AI 模型）：`_work/tools/key_master.py`（赛米拉 B 的投影抠像，原样复用）→ `_work/tools/fix_edges.py`（本案新增：边带里偏绿 / 偏品红的杂色压回邻近前景色相；全图「G 同时高于 R、B」的像素压 G——本配色没有真绿；alpha 不动）。
  - 试 1 只跑 key_master：细发丝带绿和粉杂色 → `_试稿/ELB_master_rgba_试1_…png`。试 2 加 fix_edges = 现稿。
  - `verify_transparency.py` 通过（透明 60.0% / 边框透明 98.3%）；半透明边绿超出量 0.03。
- **派生三件**：`_work/tools/derive.py`（赛米拉 B 脚本，只换路径）。立绘 = 主稿与 104006 现役立绘 alpha 做 ECC 仿射配准；卡 / 头像 = SIFT 求「现役立绘→现役卡/头像」变换后直接从主稿采样，alpha 逐像素 = 104006 现役同名件。

| 件 | 104006 现役外框 顶/底/左/右 | 新件外框 | 覆盖率 现役 / 新 | 指标 |
|---|---|---|---|---|
| 立绘 | 77 / 1489 / 63 / 959 | 78 / 1489 / 63 / 959 | 39.35% / 39.42% | ECC 0.9996，alpha IoU 0.9954（赛米拉 0.9991 / 0.9825） |
| 英雄卡 | 0 / 419 / 0 / 307 | 同 | 65.14% / 65.14% | alpha 逐像素相等；SIFT 内点 1078/1127 |
| 头像 | 4 / 253 / 9 / 226 | 同 | 48.78% / 48.78% | alpha 逐像素相等；SIFT 内点 267/294 |

- 对照图（现役 vs 新，深底 + 品红底 + 白底）：`_对照图/ELB_F_104006现役vs新配色.jpg`、`ELB_C_…jpg`、`ELB_H_…jpg`；数值 `_对照图/ELB_2D_对齐与透明验真.json`、`ELB/ELB_2D_qa.json`。
- **亲眼看过**（主稿的头 / 毛领 / 左右发丝 / 手 / 脚放大图，立绘原图，卡放大 2 倍，头像放大 3 倍，三张对照图）：姿势 / 剪裁 / 提裙手 / 捂胸手 / 脸与 104006 一致；大摆裙层次和褶子没变；二次元厚涂，没漂写实；冰蓝缎面 + 深宝蓝丝绒 + 银刺绣银滚边，金色像素 0（原皮同口径 1.62%），宝石全蓝；品红底和白底上没有绿边；无南瓜。
- 瑕疵：右臂后方两三根飘散细发丝在深底上略偏灰（放大 2 倍可见，原尺寸不显）。

## 三、展示 SBS：做法与自检

- 做法：104006 现役 `elysia_skin06_entrance_sbs.mp4`（1216×1080 / 30fps / 301 帧，左半白底）→ `_work/tools/make_entrance_src.py` 合成到平涂绿幕（RGB 4,217,68，同定稿幕布色）→ GRFal `video_modify`，模型 `seadance25`，参考图 = 定稿主画，只改配色、动作镜头全锁 → 回片 720×1278 / 24fps → `_work/tools/gemfix.py`（本案新增，见下）→ `KB\方法论\tools\x3_sbs_keyer_v2.py --fit none --dehaze 0 --alpha-floor 0.15` 本地色键成 SBS / 30fps / 无音轨。
- 提示词全文：`_work/tasks/_p_entrance.json`（试 1）、`_work/tasks/_p_entrance2.json`（定稿用）；任务号在 `_work/tasks/ELB_entrance.json`、`ELB_entrance2.json`。
- 三次：
  - 试 1：泡泡袖和王冠宝石仍是红色（原片前半段袖子本来就偏红，模型没改）→ `_试稿/ELB_entrance_试1_…mp4`。
  - 试 2：提示词逐条点名「泡泡袖→冰蓝、任何帧不许有红 / 金 / 暖光」后重出，袖子全程冰蓝；但王冠顶上那颗几像素的小宝石仍偏红，手肘旁有暗色碎点 → `_试稿/ELB_entrance_sbs_试2_…mp4`。
  - 试 3（定稿）：没有再生成，同一回片本地处理——`gemfix.py` 逐帧在头顶窄带里把红 / 粉像素改成蓝宝石色（平均每帧 16.5 像素），透明度地板提到 0.15 去碎点。
- 终验（`_对照图/ELB_展示SBS_终验.json`）：人物外框逐帧对 104006 原片（第 0 / 60 / 90 / 150 / 225 / 300 帧），顶 / 底 / 左 / 右 / 水平中心最大偏差 3px；金色像素 0；绿超出量均值 0.00；alpha 中间灰占比 2.45%（工具标准 <3%）。
- 对照图：`_对照图/ELB_展示SBS_原皮vs新_帧0-45-100.jpg`、`…_帧150-225-300.jpg`（原片深底 | 新深底 | 新白底）、`ELB_展示SBS_原始左右帧150.jpg`。
- **亲眼看过**（上述 6 帧并排，外加第 5 / 60 / 130 / 225 / 300 帧头部放大 3 倍、第 300 帧手肘和提裙手放大 2 倍、第 40 帧光带白底放大）：步入→屈膝礼→起身站定，动作和时间点同原片；裙型、褶子没变；脸和手没坏；全程冰蓝 + 深宝蓝 + 银，袖子、宝石都是蓝；没多出物件；没漂写实。
- 瑕疵 / 需要知道的：
  1. **左半底色约定和原片不同**：104006 原片左半是白底，本片照项目工具惯例「预乘到黑」（赛米拉那支也是黑底）。两种在仓里都有现役，但我没在客户端里验过，请配置 / 实机验收时看一眼边缘有没有黑边或白边。
  2. 前 3 秒的环绕光带在白底上看略带粉灰杂点（深底上正常）；光带是原片就有的特效，没删。
  3. 第 300 帧右手肘旁还剩一两个 1~2px 的浅色碎点（放大 2 倍可见）。
  4. 视频里瞳色偏琥珀，和原片一致，和定稿主画的灰蓝瞳不一样（没改，属于原片自带）。
  5. 码率 0.73Mbps，低于原片 0.97Mbps（工具默认 crf 28）；肉眼没看出压缩块。

## 四、直购礼包素材：做法与自检

先例：黑五哈妮 `Pack 2081007`、返场凌霜活动 C、赛米拉 B 的 `pack_frames.py` / `_p_pack.json`。件数 = 礼包视频 + 首帧封面，共 2 件。

1. 背景：GRFal `generate_image`，模型 `gpt`，9:16，2 张选 r1（`_work/raw/ELB_backdrop_r1.png`；提示词 `_work/tasks/_p_backdrop.json`）。看过：冰蓝银宫殿舞厅，无金、无暖光、无文字、无人物、无南瓜。
2. 首尾帧：`_work/tools/pack_frames.py`（赛米拉 B 脚本，换成 104006 立绘外框：中心 511 / 脚底 1489 / 高 1412）。首帧 = 104006 现役立绘，尾帧 = 新配色立绘，同背景同位置像素对位 → `_work/video/ELB_pack_first_104006.png`、`ELB_pack_last_iceblue.png`。
3. 视频：GRFal `generate_video`，模型 `seadance25`，首尾帧，10s / 720p / 9:16，提示词 `_work/tasks/_p_pack.json`（站定不走动，银白光带自下而上绕身，所过之处象牙白→冰蓝、酒红→深宝蓝、金→银、红宝石→蓝宝石）。1 次过。
4. 成片：回片 720×1280 / 24fps → 608×1080 / 24fps / 两遍编码 1.42Mbps（现役哈妮 1.43）/ 去音轨。封面 = 成片第 0 帧，608×1080 RGB（代码要求封面必须是视频首帧）。
- 对照图：`_对照图/ELB_礼包视频_抽帧.jpg`（第 0 / 60 / 100 / 130 / 160 / 200 / 240 帧）、`_对照图/ELB_礼包_尾帧-目标尾帧-首帧-封面-现役哈妮封面.jpg`。
- **亲眼看过**（7 帧平铺 + 第 0 / 150 / 170 / 239 帧上半身放大 1.5 倍 + 尾帧对目标尾帧）：全程站定、姿势和裙型没变；脸和手没坏；尾帧和目标尾帧一致（冰蓝 + 深宝蓝 + 银，无金无红）；背景没动；没漂写实。
- 需要知道的：
  1. **封面是变装前的象牙白 + 酒红原皮**（视频第 0 帧），和返场凌霜活动 C 同一个问题：要封面直接是冰蓝，得换成末帧，但视频起播会从蓝跳回原皮。照先例没改，请主会话定。
  2. 变装中段（约第 160~175 帧）王冠上方有一圈放射状星芒光效，随光带一起消失，尾帧没有。
  3. 时长 10s（现役哈妮 28s，循环播放），同返场凌霜。

## 五、目录

| 路径 | 内容 |
|---|---|
| `renamed/` + `manifest.json` | **FINAL，进仓用这个**：6 件仓内命名副本 + 每件的源、仓内路径、配置列、DK、规格、md5 |
| `ELB/` | 同内容的临时代号版 + 透明主稿 + `ELB_2D_qa.json` |
| `配色hex.md` | 主副色 |
| `_对照图/` | 现役 vs 新 并排图 + 验真 / 终验 json |
| `_现役参考/` | 从 df 取的 104006 现役件、哈妮礼包先例件及 .meta（只读参考） |
| `_试稿/` | 被替换的试稿（主稿试 1、展示视频试 1 / 试 2） |
| `_work/tools/` | 脚本：compare / derive / key_master / pack_frames / grf 来自赛米拉 B（只换路径和代号）；fix_edges / make_entrance_src / gemfix 本案新增 |
| `_work/tasks/` `_work/raw/` `_work/video/` | 任务参数与任务号、回片、放大检查图、视频中间件 |

## 六、要清理的（未删，交主会话定）

- `_work/video/`：`_pipe_test_r1_sbs.mp4`、`_sbs_try3_dehaze0.mp4`、`_sbs_try3_dehaze1.mp4`、`_sbs_try3b.mp4`（= 定稿的同内容副本）、`ELB_entrance2_gemfix.mp4`（改宝石后的绿幕中间片）、`elbpack-0.log*`（两遍编码日志）、各 `_*.jpg` / `_*.png` 检查图。
- `_work/raw/`：`ELB_backdrop_r2.png`（未选用）、`ELB_entrance_r1.mp4`（试 1 回片，`_试稿/` 里有同内容副本）、`_edge*` / `_view*` 检查图。
- `_现役参考/RoleF1040_104006_idle_sbs.mp4`（取了没用上）。

## 七、说明

- GRFal 调用沿用返场 B / 赛米拉 B 的 `grf.py`（`call_grfal.py --submit-only` + `--check-task`），没有走 x3-media 的 media-worker 派发。共提交 4 个生成任务：展示视频重染 ×2、背景图 ×1、礼包视频 ×1。
- 中间产物全部在本案目录（C 盘），本目录合计约 125MB；没往 D / E 盘写。
