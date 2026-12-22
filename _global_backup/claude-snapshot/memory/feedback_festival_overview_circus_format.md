---
name: feedback_festival_overview_circus_format
description: 节日「全部功能总览/汇报页」默认套马戏节 7.29 验收单文件版的版式，不自己重新设计
metadata:
  node_type: memory
  type: feedback
  originSessionId: d220d96d-4fdc-4686-b651-c8cee1d5cc04
  modified: 2026-11-11T20:07:37.387Z
---

节日功能总览 / 给人看的节日汇报页，默认版式 = `KB\产出-数值设计\X3_马戏节\_马戏节_验收_7.29_单文件版.html`（帷幕+跑马灯、HERO 统计格、罗马数字分章、票根卡、点图灯箱），内容换成当期节日。

**Why:** 2026-11-11 黑五功能总览，leader 先让自由优化，用户随即补一句「这块用马戏节那个汇报格式就行」，自由设计作废。

**内容口径（用户 11-12 补）：** 这页是给 Leader 看的——每张卡只写「功能：是什么」「内容：有什么」，不写 ID/工作分类/材料状态/还缺清单/缺口总表；换皮模块不需要录流程，不算缺材料。11-11 的「状态徽标+还缺」详版被否（备份 build_whatsnew_1112详版.py）。

**How to apply:** 开工先打开该范本对结构；卡片文字按上面口径收到两行。现成实现可直接复用：`KB\产出-数值设计\X3_11月黑五节日\功能总览_20261111\`（build_whatsnew.py + whatsnew.css/js + status_1112.py）。单文件自包含铁律照旧。

- 11-12 用户追加：总览/验收页每张卡直接放**滚到眼前自动播放**的视频（muted+loop+playsinline+controls，IntersectionObserver 进出屏解码/释放），没视频才放图；框按源片比例，竖屏桌面高≥640、横屏跨 2 列；别缩分辨率，体积超了提 CRF 或剪短。「点一下才播」被用户评「很抽象」。协作配套不要就整章不渲染、不留说明。实现见 KB 功能总览_20261111 的 whatsnew.js / verify_whatsnew.py。
