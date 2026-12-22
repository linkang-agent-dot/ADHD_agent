# B_2D与UI · 圣诞返场换装 5 套 + 凌霜换装礼包（活动 C）· 唯一入口

2026-11-30，按 `../规格与分工.md` 执行。读仓基准：worktree `D:/X3Worktrees/xmas-supreme-df-20261130`，ref `53b0cd35b12`（只 `git show`，未改未提交）。

> 状态（11-30）：24 件全部出完，**FINAL = `renamed/`**（已按定号结果改成仓内命名），清单/验收/待拍板见文末。

## 一、主色 / 副色（给 HeroSkinChroma 和俱乐部 A 对齐用）

从 5 张 GPT 效果图服装区取色（亮部 50~90 分位中位数），再按现役 Chroma 行的写法微调成 UI 色点能看清的值。**以「定稿」列为准**，俱乐部改色、配置 `ColorPrimaryHex / ColorSecondaryHex` 都用这一列。

| 套 | 换装名 | 正式 SkinID | 定稿 主色（左上） | 定稿 副色（右下） | 效果图实测 | 2D 实际用色说明 |
|---|---|---|---|---|---|---|
| LS | 圣夜松翠 | 104305 | `#124836` 松绿丝绒 | `#D4AF5E` 金 | 绿 #124836 / 金 #AE8B4E | 旗袍松绿丝绒，原刺绣位置改金，鞋改暗红金 |
| LN | 霜夜星穹 | 104504 | `#2C4570` 冰蓝(午夜蓝)丝绒 | `#D9C08A` 银金 | 蓝 #2C4570 / 金 #CBAA77 / 白 #F6F3F0 | 和服午夜冰蓝丝绒，原红花改银金雪花刺绣，腰带银金 |
| YM | 圣夜绯绒 | 104206 | `#6E0A14` 深红丝绒 | `#E3C08A` 香槟金 | 红 #520209 / 金 #DEA471 | 礼服深红丝绒，银白内衬改香槟金缎，银饰改金，靴改深红 |
| FA | 霜夜雪莓 | 103003 | `#2A78B8` 冰蓝 | `#F4F7FB` 雪白 | 冰蓝 #19609A / 白 #FBF9F2 | 原红色件全改冰蓝丝绒，白毛边保留，红白条纹袜改蓝白 |
| FB | 曜夜甜心 | 103004 | `#17100F` 黑 | `#A50E18` 红 | 黑 #0F0503 / 红 #560306 / 金 #F7D38C | 原红色件改黑丝绒+金滚边，白毛边改深红绒，条纹袜改黑金 |

- 现役参照：103602 `#F6A6C1/#FFFFFF`，103603 `#181A24/#ECB848`，101708 `#9B1623/#E7BC52`。
- 原色行（Sort=0）建议值，从原皮现役立绘同口径实测（配置 agent 可改）：

| 原皮 | 主色 | 副色 | 实测来源 |
|---|---|---|---|
| 104301 金绣旗袍 | `#652120` 暗红 | `#FFFFFF` | Role_F_43_Skin01 红区 |
| 104502 月下花魁 | `#F3EAE8` 白 | `#891416` 红 | Role_F_45_Skin02 白区 / 红区 |
| 104205 蓝宝石女公爵 | `#0E204F` 宝蓝 | `#D6D2D4` 银白 | Role_F_42_Skin05 蓝区 / 银区 |
| 103001 糖杖小红帽 | `#BE1D1D` 圣诞红 | `#ECE7E0` 白 | Img_C_H_30_Lv1 红区 / 白毛边 |

  现役 103602 原色行副色统一填 `#FFFFFF`，104301 没有明显第二色，按此惯例填白。

## 二、一套换装需要哪些件（清单，以 103603 为准逐列对照）

先例 103603（哈妮黑金，Chroma Base=103602）在 df 现役引用到的全部 DK：

| 表.列 | 103603 的值 | 真实文件（df 53b0cd35b12） | 实测规格 | 换装要不要新出 | 归谁 |
|---|---|---|---|---|---|
| HeroSkin.DK_HeadIcon | `DK_Img_C_H_36_Skin03` | `Res/UI/Spirits/Role/Character Portraits/Img_C_H_36_Skin03.png` | 256×256 RGBA，透明 30.5% | **要** | B |
| HeroSkin.DK_Fullbody | `DK_Role_F_36_Skin03` | `Res/UI/Spirits/Role/FullLength/Role_F_36_Skin03.png` | 1024×1536 RGBA，透明 81.8% | **要** | B |
| HeroSkin.DK_Spine | 空（原皮 103602 也空） | — | — | 不要（无 Spine 时用立绘） | — |
| HeroSkin.DK_Model | `DK_Role_NutWorker`（同英雄共用） | — | — | 不要，沿用原皮 | — |
| HeroSkin.DK_HeroCard | `DK_Role_C_36_Skin03` | `Res/UI/Spirits/Role/HeroCard/Role_C_36_Skin03.png` | 306×418 RGBA（弗莱彻现役是 308×420） | **要** | B |
| HeroSkin.DK_CollectIcon / DK_SkinListFrame | `DK_img_heros_card_skin_title3` / `_bg3`（史诗通用件） | 现役通用 | — | 不要，按品质套通用件 | 配置 |
| HeroSkin.DK_Video | `DK_video_honey_skin03_entrance_sbs` | `Res/Video/VideoRes/HeroSkin/honey_skin03_entrance_sbs.mp4` | 1216×1080 SBS，30fps，7.7s，H.264 High，~2.06Mbps，**无音轨** | **要** | B |
| HeroSkin.DK_Background / DK_Interact* | 空 | — | — | 不要（至尊才有） | — |
| HeroSkinChroma.ColorPrimaryHex / ColorSecondaryHex | `#181A24` / `#ECB848` | — | — | 要（见第一节） | B 给值，配置填 |
| HeroSkinChroma.TransitionVideoDK | **空**（df 全表都空，"留空时直接切 SBS"） | — | — | 只有 LS 要（活动 C 过场），其他 4 套留空 | B |
| HeroSkinRankCard | 103603 有一行（Scale/OffsetX/OffsetY） | 纯数值，用展示 SBS 视频 | — | 要一行，数值需在客户端调 | 配置 |
| Item.DK_Icon | `DK_Img_C_H_36_Skin03`（**复用头像**） | 同头像 | — | 不另出 | — |
| Item.DK_Background | `DK_Bg_CM_Item4`（通用） | — | — | 不另出 | — |
| HeroClubInteract | 103603 **没有**行（1036 走默认行） | — | — | 俱乐部 9 支 + 遮罩归 A（规格文档 73~77 行） | A |

对照圣诞至尊换装 101708（`../_补齐与进包_20261130/B_UI小件/README.md`）：比 103603 多出 DK_Background、DK_Interact* 三层互动、至尊头衔/边框、铭牌等，都是至尊专属件，返场换装不需要。

**结论：每套换装 B 要出 4 件 = 头像 256 + 立绘 1024×1536 + 英雄卡 306×418（弗莱彻 308×420）+ 展示 SBS 1216×1080；外加 1 组主/副色。** LS 另有活动 C 的 4 件（见第四节）。

## 三、做法（为什么这么做）

- **全部从原皮现役件图生图派生，效果图只当配色材质参考**（主会话 11-30 补充约束：效果图里 LS 正面直立 / FA·FB 持枪叉腰赤脚，和原皮不一致，一律不要）。
  - 图 1 = 原皮现役件铺 #808080 灰底（卡 ×3、头像 ×4 放大），图 2 = 效果图；gpt 每件出 2 张选 1。prompt 在 `_work/tools/gen_images.py`，task_id 在 `_work/tasks/*.json`。
  - 选中稿缩回输入画布 → **ECC 仿射配准**到原件 → 缩回原尺寸 → **alpha 直接用原件的**（剪裁 100% 锁死）→ 轮廓内沿边露出的灰底 inpaint 修补 → 半透明边 RGB 取最近不透明像素色（防灰边）。`_work/tools/finalize.py`。
- **弗莱彻的「原皮」锚点**：103001 的 `DK_Fullbody` 是英雄默认立绘 `Role_F_30`（红斗篷比基尼 + 燧发枪 + 赤脚），103001 自己的样子只在 Spine（`Role_Spine_30_Lv1`）和俱乐部 idle 里。所以 FA/FB 立绘锚点用 **103001 俱乐部 idle 首帧**（双手下垂、条纹长袜红鞋、毛边斗篷，和俱乐部 A 同一个锚），按 Role_F_30 的人物高 1413 / 脚底 y=1501 / 水平居中放进 1024×1536；卡和头像用 103001 现役 `Role_C_30_Lv1` / `Img_C_H_30_Lv1`。
- **展示 SBS**：LS/LN/YM 用原皮现役展示 SBS（`lingshuang_skin01 / luna_skin02 / nightrose_skin05`）铺灰底做 seadance25 视频编辑，只改配色，动作镜头全锁；FA/FB 原皮没有展示视频，用换装立绘首尾帧同图 seadance25 出 8s 待机。之后去背 → 1216×1080 SBS / 30fps / 无音轨。

## 四、活动 C（凌霜圣夜松翠换装礼包）

现役先例：黑五 `Pack 2081007`（UIType=8），引用 `Head/Icon=DK_Img_C_H_36_Skin03`、`RoleImg=DK_video_skin_pack_honey_blackgold`、`MainBg=DK_img_skin_pack_honey_blackgold_cover`、`BottomBg=DK_img_skin_pack_honey_blackgold_frame`、`OtherBottomBg/ContentBg/MallContentBg=img_gift_bg_tc_3/4/5`（通用）、`MainPackBtnBg=img_Main_gift_bg_1`（通用）。

| 件 | 现役文件 → 规格 | 新件 | 原值 → 新值 |
|---|---|---|---|
| Pack.RoleImg 礼包视频 | `Res/Video/BlackGoldSkinPack/HoneyBlackGold_DressingAndCheer.mp4` | `C_凌霜换装礼包/LS_pack_video_608x1080_24fps.mp4` | 源 608×1080 / **30fps → 24fps** / 2.02 → **1.44Mbps**（两遍编码对齐现役 1.43）/ H.264 High yuv420p 不变 / 音轨：源无 → 无（现役也无；代码 m_Mute=true）/ 时长 10.03s→10.04s（现役 28s，循环播放） |
| Pack.MainBg 首帧封面 | `HoneyBlackGold_Cover.png` 608×1080 RGB | `C_凌霜换装礼包/LS_pack_cover_608x1080.png` | 取新视频第 0 帧，608×1080 RGB（代码要求必须配首帧封面，否则不播） |
| Pack.BottomBg 弹窗外框 | `HoneyBlackGold_PopupFrame.png` 983×1600 RGBA，外接框 (0,1)-(972,1582) | `C_凌霜换装礼包/LS_pack_popup_frame_983x1600.png` | 源 1360×2048 → 983×1600；四角等比缩 0.7202 不变形，只把中段 15%~85% 竖向拉长 1.114 补高度；外接框与现役一致 |
| HeroSkinChroma.TransitionVideoDK 切配色过场 | df 无现役样本；代码 `UIHeroInfo.Chroma.cs` 在 `Root/ClubVideoRoot`（1080×1446，3:4）播放，文件名以 `sbs.mp4` 结尾按透明 SBS 播，8 秒超时强切 | `C_凌霜换装礼包/LS_chroma_transition_sbs.mp4` | 规格照俱乐部视频：1620×1080 SBS / 30fps / 无音轨 / ≤8s；取 10s 片 3.0~6.5s（丝带缠绕→变绿完成） |

## 五、产物目录

| 路径 | 内容 | 状态 |
|---|---|---|
| `LS/ LN/ YM/ FA/ FB/` | 每套立绘 / 卡 / 头像 / `{代号}_entrance_sbs.mp4` + 每件 `_qa.json` | FINAL（临时代号命名） |
| `C_凌霜换装礼包/` | 活动 C 的视频 / 封面 / 外框 / 切配色过场 SBS（临时代号命名） | FINAL |
| `renamed/` + `manifest.json` | 24 件仓内命名副本，按仓内相对路径摆放 | **FINAL，进仓用这个** |
| `_对照图/{代号}_原皮vs换装_立绘卡头像.jpg` | 每套原皮 vs 换装，深底 + 品红底 | 验收用 |
| `_对照图/C_礼包_外框与封面_现役vs新.jpg` | 活动 C 外框、封面和现役并排 | 验收用 |
| `_对照图/透明差分验真.json` | 15 件：尺寸=原件、alpha 与原件逐像素相等、全透明处 RGB=0 | 验收用 |
| `_现役参考/` | 从 worktree `git show | git lfs smudge` 取出的现役件 + .meta | 只读参考 |
| `_work/` | 输入、gpt 原图、task json、脚本 | 过程稿 |

## 进度与验收（11-30 收口）

**全部 24 件已出，FINAL = `renamed/`（仓内命名 + 仓内相对路径）+ `renamed/manifest.json`**（每件的源、仓内路径、对应配置列、建议 DK 名、md5、实测规格）。`.meta` 没生成，进仓时由配置 agent 照同目录现役 `.meta` 拷贝换 guid。

### 每套 4 件（LS/LN/YM/FA/FB 各一份）

| 件 | 仓内名（以 LS 为例） | 规格 | 验收 |
|---|---|---|---|
| 立绘 | `Role_F_43_Skin05.png` | 1024×1536 RGBA | alpha 与原件逐像素一致；ECC 配准相关 0.977~0.9996；轮廓外新增内容 0%（LN 0.026%）；对照图人工过 |
| 英雄卡 | `Role_C_43_Skin05.png` | 306×418 RGBA（FA/FB 308×420，同原件） | 同上 |
| 头像（Item 图标复用） | `Img_C_H_43_Skin05.png` | 256×256 RGBA | 同上 |
| 展示 SBS | `frost_skin05_entrance_sbs.mp4` | 1216×1080 / 30fps / H.264 High yuv420p / 1.5~1.8Mbps / 无音轨 | 首帧人物外框 vs 原皮展示 SBS：脚底 −1px、高 −4~−1px、水平中心 0（LS/LN/YM）；FA/FB 对齐 `fletcher_skin02_sbs` 外框（0 偏差）；首尾帧外框差 ≤3px 可循环 |

时长：LS/LN 8.03s、YM 4.70s（同原皮）、FA/FB 8.03s。

### 活动 C 4 件

| 件 | 仓内名 | 规格（原值 → 新值） |
|---|---|---|
| 礼包视频 Pack.RoleImg | `Video/BlackGoldSkinPack/FrostXmasPine_Dressing.mp4` | 608×1080 不变；30→24fps；2.02→1.44Mbps；音轨 无→无；10.03s |
| 首帧封面 Pack.MainBg | `UI/Spirits/BlackGoldSkinPack/FrostXmasPine_Cover.png` | 608×1080 RGB，=视频第 0 帧（红旗袍变装前） |
| 弹窗外框 Pack.BottomBg | `UI/Spirits/BlackGoldSkinPack/FrostXmasPine_PopupFrame.png` | 1360×2048 → 983×1600 RGBA，外接框同现役 |
| 切配色过场 HeroSkinChroma[104305].TransitionVideoDK | `Video/VideoRes/HeroSkin/frost_skin05_chroma_transition_sbs.mp4` | 源 608×1080 opaque 30fps → **1620×1080 透明 SBS / 30fps / 1.75Mbps / 无音轨 / 3.70s**；人物尺度对齐俱乐部 idle 104301（高 ~963、脚底 ~1040） |

过场做法：10s 片截 3.0~7.0s → seadance25 视频编辑把背景换成蓝幕（seadance 2.5 编辑最短 4s，所以截 4s，回来 3.71s）→ 本地「蓝色优势」色键（`_work/tools/bluekey.py`，T0=22/T1=60）保住丝带和光晕半透明 → 缩 0.95 对齐俱乐部 idle。直接 AI 抠像（veed / birefnet）两次都在丝带缠腿处把腿抠穿，废弃。

### 对照图（`_对照图/`）
- `{LS,LN,YM,FA,FB}_原皮vs换装_立绘卡头像.jpg`：原皮 vs 换装，深底 + 品红底。
- `{LS,LN,YM,FA,FB}_展示SBS_原皮vs换装.jpg` + `展示SBS_终验.json`。
- `C_礼包_外框与封面_现役vs新.jpg`、`C_礼包视频_每秒抽帧.jpg`、`C_切配色过场SBS_vs俱乐部idle.jpg`。
- `透明差分验真.json`：15 张 2D 全部 尺寸=原件 / alpha 逐像素=原件 / 全透明处 RGB=0。

## 需要拍板

1. **活动 C 的弹窗外框在现役代码里不显示**：`BlackGoldSkinPackLayout.Apply` 把 `Root/BG`（Pack.BottomBg 写进去的那张）`SetActive(false)`，弹窗实际用的是 prefab 里写死的集卡册黑金件（`festival_cover_bg` 外框、`hb_plate_black` 视频框、`festival_daily_blackgold_rect` 加赠底、`HoneyBlackGold_CertificateIcon` 黑金皇冠券、`img_heros_card_skin_title7` 染色标签）。哈妮的 PopupFrame 也一样没显示。所以：不改程序 = 新外框只是配进 BottomBg 占位，凌霜礼包外观仍是黑金；要红金圣诞外框露出来需要程序改 prefab/Layout（违背「程序不改」）。
2. **礼包封面是红旗袍**：Pack.MainBg 代码要求是视频首帧（播放前的占位，`m_DefaultTexture`），10s 片第 0 帧是变装前的红旗袍。若希望封面直接是绿装，要换成末帧，但视频起播时会从绿跳回红。
3. **弗莱彻立绘的锚点**：103001 的 DK_Fullbody 指向英雄默认立绘 `Role_F_30`（持枪赤脚），这次按约束改用 103001 俱乐部 idle 首帧做锚点。结果 FA/FB 立绘和 103001 在列表里显示的不是同一张（103001 显示的是 Spine 动态）。OK 与否请定。
4. **FB 的配色方向**：按「黑金 + 红」做成黑丝绒 + 金滚边 + 深红绒毛边 + 黑金条纹袜，副色取红 `#A50E18`；若要副色取金（`#D9AE55`），只改 Chroma 色值，图不用动。
5. **YM 的步枪**：gpt 把枪身也染成了红金（效果图里枪也是红金），按「只换配色材质」可以接受；要保留原蓝银枪需重出 3 件。

## 需要清理（未删，交主会话定）
- `_work/raw/` 中未选用的候选稿：LS_F_v2、LS_C_v2、LS_H_v2、LN_F_v1、LN_C_v1、LN_H_v1、YM_*_v2、FA_*_v2、FB_*_v2（15 张）。
- `_work/pack/`：`LS_transition_matte.webm`、`LS_transition_sbs_raw.mp4`（veed 废）、`LS_transition_sbs_birefnet.mp4`（birefnet 废）、`LS_transition_cut_opaque.mp4`（3.5s 版，seadance 不收）、`LS_transition_key_test.mp4`（缩放前中间件）、`x264-0.log*`（两遍编码日志）。
- `_work/video/`：`*_matte_r1.webm`、`*_matte_r2.mp4`、`*_entrance_r1.mp4`、`FA/FB_entrance_sbs_prefit.mp4`、`_qa_tmp.png`、`transition_matte_r*`。
- `_现役参考/`：现役件副本 + .meta（只读参考，可留可删）。

## 11-30 追加：礼包弹窗整体圣诞化
见 `礼包圣诞化/README.md`。外框改为 983×2430（`礼包圣诞化/圣诞件/FrostXmasPine_PopupFrame_983x2430.png`），**取代** `renamed/.../FrostXmasPine_PopupFrame.png`（983×1600，那张不再用，未删）；另出 7 件写死黑五件的圣诞版。
