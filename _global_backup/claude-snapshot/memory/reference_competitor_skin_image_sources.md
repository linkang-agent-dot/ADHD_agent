---
name: competitor-skin-image-sources
description: 二游竞品皮肤「全身立绘」权威图源对应表（碧蓝/方舟/蔚蓝档案/尘白/王者），做竞品皮肤图鉴直接抄，附踩过的取图坑
metadata: 
  node_type: memory
  type: reference
  originSessionId: 8d673e2c-7185-4b33-86bc-d5d514aadf8c
  modified: 2026-08-07T04:19:22.131Z
---

做竞品皮肤图鉴/排期图时**别再重新找图源**。2026-08-06 二游旗舰皮肤排期调研实战验证过的对应表（成品=`KB\产出-数据分析\二游旗舰皮肤排期调研\`，173/180 张统一 360×540 竖版全身立绘）。

| 游戏 | 全身立绘图源 | 匹配方式 | 命中率 |
|---|---|---|---|
| 碧蓝航线 | BWIKI 官图（`wiki.biligame.com/blhx`，WAF 限流时换 `imageinfo`→patchwiki 直链） | 换装图鉴台账皮肤名 | 78/78 |
| 明日方舟 | `yuanyan3060/ArknightsGameResource` 的 **`skin/*b.png`**（完整立绘） | 靠 `Kengxxiao/ArknightsGameData` 的 `skin_table.json` 皮肤名→portraitId 精确对表 | 49/49 |
| 蔚蓝档案 | SchaleDB **`images/student/portrait/{id}.webp`** | 日文名双向归一（「水着ヒヨリ」↔「ヒヨリ（水着）」） | 31/31 |
| 尘白禁区 | 尘白 bwiki `角色皮肤:XXX` 页的整幅时装原画 | 时装名配对 | 13/13 |
| 王者荣耀 | 官方 CDN `game.gtimg.cn/.../{hero}-mobileskin-{n}.jpg`（727×1071 竖版） | 英雄拼音+皮肤序号 | 2/4 |

## 🪤取图坑（都实际踩过）
- **要全身别要半身**：方舟 `portrait` 是窄裁半身（180×360）、蔚蓝档案 `collection` 是胸像（200×226）、王者皮肤墙是横幅（360×165）、尘白 wiki 界面图是横版——四家的"默认好找的那张图"全都不是全身立绘。上面表里标粗的才是全身的那套。
- **新皮肤会缺源**：王者新典藏（2026 吕布/安琪拉）腾讯 CDN 竖版资源未收录，官方爆料页只有 16:9 横版 keyart；BA 当月最新泳装 SchaleDB 未收录。→ **宁缺勿滥留占位**，别用半身冒充全身。
- **原画常是带场景的整幅插画**（方舟/尘白），角色只占画面一部分。统一规格的正确做法：alpha 去边 → **只在横向裁**（源比目标宽时按主体质心裁）→ **纵向绝不裁** → 等比装进画布居中垫底色。代价是部分图角色偏小，那是原构图决定的，不是裁错。
- 体积：360×540 WebP q88，约 180 张 ≈ 7.6MB，单文件自包含可控。

## 关联
- 交互 HTML 生成的转义坑与防御范式：[[feedback_atomic_write_and_escape_pitfalls]]（事件委托+data 属性，禁 Bash heredoc）
- 案子入口：[[project_x3_anniversary_skin_presentation]]
