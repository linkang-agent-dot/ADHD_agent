---
name: feedback_compile_after_last_edit_before_mr
description: 客户端 cs 最后一次改动后必须再编译一次才能提 MR；「之前编过 0 错误」不算数
metadata:
  node_type: memory
  type: feedback
  originSessionId: d101aed3-1b0f-4284-b575-2441c80a6d98
  modified: 2026-10-29T03:47:01.268Z
---

2026-10-29 集卡册 !4640：先编过 0 错误，之后又顺手重构（抽 GetSpotlightFurniture，返回类型写成 CFurnitureDecorate，实际 CFurnitureDecorate.I() 返回 CFurnitureDecorateCfg），没再编就提了 MR。pf-robot 只看 diff，判了「无问题」，自动合并后 df11 客户端编不过，靠 !4645 才修好。

**Why:** AI review 只看 diff、不编译，抓不到类型错。自动合并流程里，本地编译是唯一一道门。
**How to apply:**
- 提 client MR 前，以「最后一次写 .cs」为准，再跑一次 Unity refresh + read_console，0 个 CS 错误才能 commit。
- 配置表行的类型别凭直觉猜：`C<表>.I()` 返回的是 `C<表>Cfg`。
- 文本字段（如 Name）在 CfgProtoTextEx 里返回的是 TXT_ key，显示前要 `LocalizationMgr.Get`。

另一个同日的坑：Text 表里自己删过的孤儿旧行（比如 x2海域藏品 占着 TXT_Item_Name_230014），会被分支合并带回来，表现为道具名显示成旧文案。收口时按 ID 比一下「配置 cn ≠ Text cn」或者查同一个 key 是否出现多行。
