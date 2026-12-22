---
name: feedback_gallery_split_assets_exception
description: 竞品外显图库(demo gamelab-skin-library_c201)例外不内嵌：媒体拆独立文件+lazy load；其他交付HTML仍按CLAUDE.md内嵌
metadata:
  type: feedback
---
竞品节日外显图库（demo 站 `gamelab-skin-library_c201`）**不走「HTML 图片全内嵌」铁律**：GIF/图片按 key 拆独立文件同站发布，列表 lazy load，页面数据只留元信息；验收加「首屏<10s、页面主体<20MB」。11-19 22:25 已落地：650MB→7.4MB、1598 文件外置。封面 GIF 每款 ≤3MiB/≤6s（超长周期用原速节选并标注，完整版进详情）。

**Why:** 用户 11-19 19:1x 明确批准拆开。内嵌导致整页 364MB→510MB，初始化>90s，夜班卡一小时；后面还有几百款要接。

**How to apply:** 仅限这个托管图库（及同类上千媒体的站点需再问）；其他发给人看的单文件 HTML 仍按 CLAUDE.md 内嵌+隔离目录验证。规则真源同步在 `KB\竞品节日限定知识库\美术资产\外显预览_审查合格标准.md`。
