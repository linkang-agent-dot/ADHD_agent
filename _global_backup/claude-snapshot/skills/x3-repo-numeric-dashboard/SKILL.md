---
name: x3-repo-numeric-dashboard
description: >-
  X3 数值定档 / 调整 / 分析的评审 HTML 范式——包装 x3-project 仓内 skill `x3-numeric-dashboard`：一份单文件交互 HTML 同时给产品 / 数值 / 策划 / 运营 / 数据 5 类读者看，8 类场景模板。
  接在我们 `x3-numerical-design`（定 ROI、给多少）之后用：那个管「给多少」，这个管「怎么呈现给评审」。
  触发：数值方案出评审稿、皮肤定价/礼包档位/养成曲线/Gacha 概率/BP 奖励线要给人看、数值仪表盘、数值 dashboard、把数值表做成网页。
---

# x3-repo-numeric-dashboard（薄包装，真源在仓里）

**真源**：`C:\x3-project\.claude\skills\x3-numeric-dashboard\SKILL.md`；场景模板 `C:\x3-project\.claude\skills\x3-numeric-dashboard\references\scenarios.md`（8 类：付费商业化 / 英雄养成 / 战斗 / 经济 / 概率 RNG / PvP / 活动奖励 / 其他）；成品样例 `assets\hopkins-example-reference.md`。纯规范无脚本，先读真源。

## 和我们流程怎么接
1. 数值先按我们的口径定完：`x3-numerical-design` skill + R:x3_roi_valuation（1USD=500 钻、@有效价、col35 不算 ROI）。
2. 数值表落盘后，用它的对应场景模板出评审 HTML；**数字只从我们的数值表读**，HTML 不另算。
3. 5 类读者 tab 里「数值策划」那一页放 ROI 横比与口径说明；「产品」那一页放结论与拍板项。
4. 发出去的 HTML 走 `html_inline_assets.py` 做单文件自包含；归档到 `KB\产出-数值设计\<案子>\`，在该案「唯一入口」文档里挂链接（W:handover_assetization）。
5. 收工派 `task-checker type=numerical`。

## 先在哪试
周年庆块 A / 块 B 任一已定档模块（P:x3_anniversary_blockA / blockB）。

## 关联
`C:\ADHD_agent\KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` §一 A 组 · `W:x3_module_numerical_doc`（我们的数值文档六节范式，两者不冲突：六节是 md 正文，这个是评审 HTML）
