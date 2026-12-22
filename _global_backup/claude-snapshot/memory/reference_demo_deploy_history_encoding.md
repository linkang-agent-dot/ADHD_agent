---
name: reference_demo_deploy_history_encoding
description: html-deployer 的 ~/.demo-tap4fun-history.json 是 GBK 编码(中文路径),按 skill 原样 utf-8 读会 UnicodeDecodeError
metadata:
  type: reference
---
`~/.demo-tap4fun-history.json`（html-deployer 查重复部署/写历史用）在本机是 **GBK 编码**，source 里的中文路径按 skill 模板 `open(f)`/utf-8 读会抛 UnicodeDecodeError（2026-09-23 实测）。

**Why:** skill 模板在 Windows 用系统默认编码(cp936)写入，读时却按 utf-8 → 中文路径的记录永远匹配不上，会误判「首次部署」。
**How to apply:** 读时用 `open(f,'rb').read()` 先试 utf-8 再回落 gbk；写回时沿用同一编码，别混写成两种编码。source 匹配前统一斜杠方向（历史里 `/` 和 `\` 混用）。

定时报表要「本地+demo 一式两份」直接用 `C:\ADHD_agent\KB\方法论\tools\demo_publish.py <src> --name <ascii固定名> [--login]`（已处理编码/不用clean/验200/写历史）；在生成脚本末尾 try/except 调用，范例=x3_anniversary_daily.py 末尾。

- 2026-09-23 回迁自 MEMORY.md：**周年庆日报已每小时同步 demo 站**（用 `demo_publish.py` 的定时任务，见 R:background_scheduled_tasks）。

- 2026-11-26 用户偏好（钓鱼首日回归）：发 demo 的数据报告**只发一页、只放数据**——不另发逐人明细页，不带 UID/服号逐人表，主报告里也不挂指向明细页的链接。**Why:** 用户回复「发一个就行，只发数据」。**How to apply:** 有逐人明细的案子，demo 版只渲染汇总，明细留在本地 KB。范例=`KB\产出-数据分析\X3_黑五钓鱼首日ROI_20261126\首日回归_demo\`（demo name=x3_bf_fishing_d1_review）。
