# X3 圣诞第 2 包 · 海妖阿斯忒里亚（Asteria）圣诞皮肤 & 纪念卡资产规格摸底表

> 对标真源：`origin/dev_festival` 黑五海妖 **提亚马特二期皮肤（`40020203 提亚马特·深渊加冕`）**、**黑五海妖纪念卡 `111`（金冠之下）** 以及 **阿斯忒里亚本体（`40020301` / `40011003`）**。
> 角色设计唯一真源：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\圣诞英雄皮肤效果图_20261120\images\sea_asteria.png`（2026-11-20 用户已拍板 🔒）。

---

## 一、配置关联真源（`origin/dev_festival`）

### 1. 海妖皮肤表 `gdconfig/tsv/Mecha__MechaSkin.tsv`
- **黑五标杆（传说特效版）**：`ID = 40020203`（`提亚马特·深渊加冕`，`MechaID = 40011002`，`Quality = 4`，解锁道具 `54005` 永久 / `54006` 7天，`Power = 50000`）
  - `DK_HeadIcon`：`DK_Img_C_H_40020203` → `client/Assets/Res/UI/Spirits/Role/Siren Portraits/Img_C_H_40020203.png`（`256×256 RGBA`）
  - `DK_SirenImg`：留空（回退本体 `DK_Img_siren_tiamat_card`，`308×420 RGBA`；圣诞版单独配圣诞立绘卡 `asteria_xmas_siren_card.png`）
  - `DK_SirenVideo`：`DK_video_siren_gold_tiamat_coronation_idle_v5|DK_video_siren_gold_tiamat_coronation_4`（`[0]` 海妖人形展示循环，`[1]` 海妖人形升级）
  - `DK_BeastVideo`：`DK_video_siren_gold_tiamat_coronation_0|DK_video_siren_gold_tiamat_coronation_3`（`[0]` 海兽形态展示循环，`[1]` 海兽形态升级；可留空回退本体）
  - `DK_SirenActivateVideo`：`DK_video_siren_gold_tiamat_coronation_2`（皮肤激活演出）
  - `DK_Model`：`DK_Mecha_SeaDragon3`（大地图行军海兽模型；普通版 `40020204` 用 `DK_Mecha_SeaDragon_Ordinary`，不含专属行军特效）
  - `DialogueID`：`30000110`（皮肤专属剧情 CG 起始对话 ID，可留空）
- **阿斯忒里亚本体**：`ID = 40020301`（`MechaID = 40011003`，`Quality = 4`）
  - `DK_HeadIcon`：`DK_Img_C_H_40011003`（`256×256 RGBA`）
  - `DK_SirenImg`：`DK_Img_siren_asteria_card` → `client/Assets/Res/UI/Spirits/MechaMain/img_siren_asteria_card.png`（`308×420 RGBA`）
  - `DK_SirenVideo`：`DK_video_siren_orange_asteria_1|DK_video_siren_orange_asteria_2`
  - `DK_BeastVideo`：`DK_video_siren_orange_asteria_0`
  - `DK_Model`：`DK_Mecha_WhaleShark`
  - `DK_FullBody`：`DK_Siren_F_40011003`

### 2. 解锁道具表 `gdconfig/tsv/Item__Item.tsv`
- 标杆：`54005 / 54006`（`提亚马特·深渊加冕` 永久/7天），以及专属皮肤道具图 `54003 / 54004`（`icon_item_SirenSkinUnlock_40020502.png`、`300×300 RGBA`）、`54021 / 54022`（`icon_item_SirenSkinUnlock_40020602.png`、`300×300 RGBA`）。
- 统一采用 **斜角金边镶蓝宝石挂环卡片徽章**（`300×300 RGBA` 透明底）。

### 3. 海妖纪念卡表 `gdconfig/tsv/MemorialCard__MemorialCard.tsv` & `ActvPuzzle__ActvPuzzle.tsv`
- 标杆：`ID = 111`（`金冠之下`，提亚马特黑五纪念卡）& `ID = 1085`（`霜夜围炉`，萨米拉圣诞第 1 包纪念卡）
  - 静态图 5 件套：`face1`（带蓝宝石金框）、`face2`（私密升级，带蓝宝石金框）、`memory1`（576×1024 无框）、`memory2`（576×1024 无框）、`puzzle`（800×800 无框方图，挂载于 `ActvPuzzle__ActvPuzzle.tsv` 5×5 拼图）
  - 动态视频 2 条：`video_memorial_card_111_face1.mp4`、`video_memorial_card_111_face2.mp4`

---

## 二、本轮已交付静态定稿资产清单（9 件）

所有文件路径均位于 `C:\ADHD_agent\KB\产出-本地化与美术\X3\圣诞挖孔换皮_20261203\asteria_siren_memcard\`：

| # | 文件名 | 规格（宽×高 / 模式） | 对应标杆资产 | 用途与备注 |
|---|--------|----------------------|--------------|------------|
| 1 | `asteria_xmas_face1.png` | `680×1024` RGB | `img_memorial_card_111_face1.png` (`680×1022`) / `tiamat_t2_face1.png` (`680×1024`) | 纪念卡 Lv.1 正面卡（含现役像素级蓝宝石金框） |
| 2 | `asteria_xmas_face2.png` | `680×1024` RGB | `img_memorial_card_111_face2.png` / `samira_t2_face2.png` / `1085 face2 v2` | 纪念卡 Lv.5 私密升级卡（含同款蓝宝石金框，3/4 近景亲密尺度） |
| 3 | `asteria_xmas_memory_1.png` | `576×1024` RGB | `img_memorial_card_111_memory1.png` (`576×1024`) | Lv.2 回忆剧情 1（无框全幅，服装与 `face1` 100% 一致） |
| 4 | `asteria_xmas_memory_2.png` | `576×1024` RGB | `img_memorial_card_111_memory2.png` (`576×1024`) | Lv.4 回忆剧情 2（无框全幅，服装与 `face2` 100% 一致） |
| 5 | `asteria_xmas_puzzle.png` | `800×800` RGB | `img_memorial_card_111_puzzle.png` (`800×800`) | 圣诞挖孔配套 5×5 拼图原图（由定稿 `face1` 去框横扩而成） |
| 6 | `asteria_xmas_siren_card.png` | `308×420` RGBA | `img_siren_asteria_card.png` (`308×420 RGBA`) | 海妖殿堂 / 皮肤选择透明底立绘卡 |
| 7 | `asteria_xmas_skin_item_icon.png` | `300×300` RGBA | `icon_item_SirenSkinUnlock_40020502.png` (`300×300 RGBA`) | 排行榜 / 礼包投放用皮肤解锁道具 ICON（透明底） |
| 8 | `asteria_xmas_avatar_frame.png` | `256×256` RGBA | `Img_Player_AvatarFrame_MechaDungeon_Asteria.png` (`256×256 RGBA`) | 圣诞极光星海头像框（透明底，中心头像圆洞干净透明） |
| 9 | `asteria_xmas_title_badge.png` | `752×192` RGBA | `title_mecha_dungeon_asteria.png` & `img_Activity_sirentitle_radiant.png` (`752×192 RGBA`) | 圣诞极光星海头衔底徽（透明底，中段留空叠文字） |

---

## 三、下轮（二轮）待批量补齐的动态视频 & 入仓清单

### A. 圣诞海妖纪念卡动态视频（必做：2 条）
| # | 槽位 | 标杆文件实测规格（`origin/dev_festival`） | 建议二轮生成规格 |
|---|------|--------------------------------------------|------------------|
| 1 | `DK_video_memorial_card_xxx_face1` | `video_memorial_card_111_face1.mp4`: `680×1022`, `24fps`, `3.00s`, H.264 `yuv420p`, 1213KB | `680×1024`, `24fps`, `3.5–4.0s` 无缝呼吸循环（基于 `asteria_xmas_face1` 无框图生视频后叠加 `frame_t4_clean_rgba.png`） |
| 2 | `DK_video_memorial_card_xxx_face2` | `video_memorial_card_111_face2.mp4`: `680×1020`, `24fps`, `3.00s`, H.264 `yuv420p`, 1391KB | `680×1024`, `24fps`, `3.5–4.0s` 无缝呼吸循环（基于 `asteria_xmas_face2` 无框图生视频后叠加 `frame_t4_clean_rgba.png`） |

### B. 圣诞海妖皮肤核心视频（必做 3 条人形 + 可选 2 条海兽 + 可选 1 条 SBS）
以下为黑五 `40020203`（`提亚马特·深渊加冕`）在 `client/Assets/Res/Video/VideoRes/` 下的**全部 6 个视频文件**实测参数（其中 `_1.mp4` 为旧版 idle，实际配置 `MechaSkin.tsv` 仅引用其余 5 条）：

| # | `MechaSkin` 字段 | 标杆文件（`origin/dev_festival`） | 实测分辨率 / 帧率 / 时长 / 编码 / 体积 | 圣诞阿斯忒里亚二轮需求 |
|---|------------------|-----------------------------------|----------------------------------------|------------------------|
| 1 | `DK_SirenVideo[0]`（人形展示循环） | `video_siren_gold_tiamat_coronation_idle_v5.mp4` | `960×960`, `24fps`, `5.04s`, H.264 `yuv420p`, 3336KB | **必做**：`1080×1080`（或 `960×960`）24fps ~5s 圣诞海妖人形呼吸/浮游待机循环 |
| 2 | `DK_SirenVideo[1]`（人形升级演出） | `video_siren_gold_tiamat_coronation_4.mp4` | `1080×1080`, `24fps`, `5.04s`, H.264 `yuv420p`, 1071KB | **必做**：`1080×1080` 24fps ~5s 极光星海爆发/挥手进阶演出 |
| 3 | `DK_SirenActivateVideo`（激活演出） | `video_siren_gold_tiamat_coronation_2.mp4` | `1080×1080`, `24fps`, `5.04s`, H.264 `yuv420p`, 1055KB | **必做**：`1080×1080` 24fps ~5s 圣诞星海加冕激活亮相演出 |
| 4 | `DK_BeastVideo[0]`（海兽展示循环） | `video_siren_gold_tiamat_coronation_0.mp4` | `1080×1080`, `24fps`, `5.04s`, H.264 `yuv420p`, 799KB | **可选**（留空可回退本体 `siren_orange_asteria_0.mp4` `1080×1080@30fps 10s`；若做圣诞星空鲸鲨海兽皮则补此条） |
| 5 | `DK_BeastVideo[1]`（海兽升级演出） | `video_siren_gold_tiamat_coronation_3.mp4` | `1080×1080`, `24fps`, `10.04s`, H.264 `yuv420p`, 2372KB | **可选**（同上，海兽圣诞进阶变身演出） |
| - | *（历史废弃参考）* | `video_siren_gold_tiamat_coronation_1.mp4` | `1080×1080`, `24fps`, `5.04s`, H.264 `yuv420p`, 948KB | 未被 `MechaSkin.tsv` 引用，二轮无需生成 |
| 6 | *（可选 SBS 透明叠加）* | `siren_orange_asteria_1_sbs.mp4`（本体参考） | `1920×960`, `30fps`, `12.03s`, H.264 `yuv420p`, 2359KB | 仅当活动弹窗/对话需透明抠像人鱼动态立绘时，对 `DK_SirenVideo[0]` 走 `video_remove_background(export_platform="sbs")` 导出 |

### C. 二轮入仓顺带补齐的小型衍生图（3 件）
- `DK_HeadIcon`（`Img_C_H_4002030x.png`，`256×256 RGBA`）：海妖皮肤列表圆/方头像，可直接从定稿立绘/圣诞鲸鲨头像裁切精修。
- `icon_global_sirentitle_xmas.png`（`256×256 RGBA`）：头衔对应道具背包小图标，可由 `asteria_xmas_title_badge.png` 衍生。
- 若设普通版/特效版双档（对标 `40020203` + `40020204`）：额外 1 条普通版 idle 或复用静态/轻动效版本，视策划配表最终拍板。

**总计二轮视频量**：最低配 **5 条**（纪念卡 2 条 + 皮肤人形 3 条，海兽回退本体），全满配 **7 条**（+2 条圣诞鲸鲨海兽形态，若加 SBS 透明版为 +1 条导出处理）。
