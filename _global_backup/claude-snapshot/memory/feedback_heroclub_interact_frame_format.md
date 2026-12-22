---
name: feedback_heroclub_interact_frame_format
description: X3 女仆俱乐部互动边框(HeroSkin.DK_InteractBackground 1000x1600)的格式铁律——贴满画布四边、轻量不抢戏、后处理禁止裁边；以凌霜104303/柳柳101402为准
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6a720958-2b93-41f3-ace5-948c625f403c
  modified: 2026-10-12T06:11:23.102Z
---

互动边框 = `HeroSkin` 第 28 列 `DK_InteractBackground`，1000×1600 RGBA，挂在 `UIHeroClub` 的 `Root/Cg/FrameOverlay`，画在互动 CG 视频**之上**（`UIHeroClub.InteractLayer.cs` `RefreshCgBackground`）。非至尊节日皮也要配（先例霍普金斯 103402；万圣哈妮 103601 / 露娜 104503 曾漏配）。

**格式以凌霜 104303、柳柳 101402、霍普金斯 103402 为准**：
- 外缘 12px **100% 不透明**（深色边带 37~60px 贴满四边），CG 像装进一张卡；框体是细金丝/半透明薄纱，中间透明区大。
- ☠ AI 出的框常「框线浮在内侧、外圈透明」⇒ CG 从框外漏出来，又乱又显重。事后用实底补外圈（`KB\方法论\tools\frame_solid_rim.py`）也不行——用户判「没贴住边」，必须出图时就贴边。
- ☠ 不要抢互动的戏：禁大徽章/帷幔/花环/往里垂的吊饰；上下正中只放小标志。量化判据：画面高 5~15%、宽 30~70% 那块（人物头部）透明率，夜玫瑰旧版 39% 尚可，13%/4% 的版本被判压脸。
- 后处理：1280×1920 **直接非等比缩到 1000×1600，禁止裁边**（老流程「左右各裁 40px」会把贴边外缘裁掉）；`verify_transparency` 报 BORDER_OPAQUE 对此类是预期。

**Why:** 2026-10-12 万圣四框连返三轮：①阿迪娜太细（拿凌霜细框当结构参考但没要贴边）②加厚后大徽章压脸 ③收窄后外圈透明「没贴住边」，用户：「框体可以稍微弱点，不要抢互动的戏」「参考凌霜和柳柳的格式」。
**How to apply:** 出互动框时结构参考直接用凌霜/柳柳框（铺绿底后给模型），prompt 写明 outer band flush with canvas edges；验收先量外缘 12px 不透明率 ≥90% 和头部区透明率，再叠到该皮肤的 `*_interact_*_locked_firstframe` 首帧上看，不要只看绿幕原图。相关 [[reference_x3_kb_tools_catalog]]。

**2026-11-12 艾琳娜104703/星璃104404 重出（leader 转用户：旧版外圈透明+星璃垂链压眼）**：prompt 写「DARK SOLID OUTER BAND… RIGHT TO THE VERY EDGE… NOTHING hanging」+ 柳柳绿底作结构参考、现役框作纹样参考，一次出图就贴边（外缘 100%、头部区 ~100% 透明）。☠ gpt 把内区画成**黑底+光晕**而非绿幕 → `frame_greenscreen_finish.py` 抠不掉（中心透明 0%）；改用梯度找边、中心连通区抠空：`D:\KB_录屏过程稿\X3\互动边框重出_艾琳娜星璃_20261112\interior_cut.py <raw> <out>`。☠ 叠首帧自查别用 MR 实机截图（已带旧框+UI），用 `client/Assets/Res/UI/Spirits/Skin/*_interact_drink_locked_firstframe.png`。
