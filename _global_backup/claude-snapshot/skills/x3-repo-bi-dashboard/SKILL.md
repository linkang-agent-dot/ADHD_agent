---
name: x3-repo-bi-dashboard
description: >-
  X3 线上 BI/Datain 埋点数据的运营分析 HTML 报告范式——包装 x3-project 仓内 skill `online-bi-dashboard`：
  先算 ground-truth 中间数据（template-compute）→ 再渲染（template-generator）→ 最后自动审计渲染值==中间数据（template-audit），33 条铁则。
  触发：数据回归报告、AB 实验分析、付费漏斗、Whale 分层、LTV/ARPU/CVR 报告、活动效果评估要出 HTML、报告数字改一处漏一处。
  与我们的数据分析三件套（W:data_analysis_must_check / R:data_analysis_module_registry）配合用，不替代口径。
---

# x3-repo-bi-dashboard（薄包装，真源在仓里）

**真源**：`C:\x3-project\.claude\skills\online-bi-dashboard\SKILL.md`；方法论正文 `C:\x3-project\AIDocs\x3-frameworks\bi-analysis\`（README / analysis-methodology / chart-selection）。先读真源。

## 三件套（绝对路径）
```
C:\x3-project\.claude\skills\online-bi-dashboard\assets\template-compute.py     → ground-truth.json
C:\x3-project\.claude\skills\online-bi-dashboard\assets\template-generator.py   → report.html
C:\x3-project\.claude\skills\online-bi-dashboard\assets\template-audit.py report.html ground-truth.json
C:\x3-project\.claude\skills\online-bi-dashboard\assets\example-first-charge-ab.html   （成品样例）
C:\x3-project\.claude\skills\online-bi-dashboard\assets\case-first-charge-ab\          （完整案例）
```
先跑各脚本 `--help`，它们是模板脚本，按案子复制到 `KB\产出-数据分析\<案子>\` 下改，不在仓里改。

## 和我们流程怎么接（这是借它的唯一目的）
1. 口径先按我们的：`W:data_analysis_must_check` 第一节 + 该案「口径统一.md」；SQL 走 datain-skill / ai_to_sql。
2. 跑数结果**先落 ground-truth JSON**（一个数只算一次），HTML 只读 JSON 渲染。
3. 出稿后跑 audit，渲染值和 JSON 不一致就是报告改漏了。
4. 收工仍派 `task-checker type=data-analysis`。
5. 发出去的 HTML 走我们的 `html_inline_assets.py` 做单文件自包含（R:output_paths 铁律）。

## 关联
`C:\ADHD_agent\KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` §一 A 组 · memory `workflow_data_analysis_must_check.md` 第六节
