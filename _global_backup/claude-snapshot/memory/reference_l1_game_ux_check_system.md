---
name: reference-l1-game-ux-check-system
description: UI检查系统（查复用+优化UX）构成盘点：L1_game_ux skill 可用，l1-game-ux-checker 质检 agent 配置层缺失本机跑不通
metadata: 
  node_type: memory
  type: reference
  originSessionId: 5b012e37-8aef-4e73-a61f-e7d280739997
  modified: 2026-08-19T08:28:01.828Z
---

2026-08-19 盘点。「UI 检查系统」= 两件套：

1. **优化 UX**：`~\.claude\skills\L1_game_ux\`——SKILL.md 4 阶段流（引导→报告→原型→自测）+ `references/ux-checklist.md`（60+ 项自查，四大块）。可用，靠 [[feedback-ux-skill-before-drawing-ui]] 铁律自觉触发。
2. **查复用**：`~\.claude\agents\l1-game-ux-checker.md`——沙箱只读质检 agent，规则齐全（阶段1 组件复用建议 / 阶段4 asset_reuse_map+复用素材清单 / reskin 模式 16 条）。**⚠️ 本机跑不通**：
   - 启动协议硬编码 `C:\Users\caoxinying\...`（从曹欣颖环境搬来未改路径）
   - 本机 skill 下无 `config/projects.json`
   - 工作根 `E:\AIProgram\A-X3Gxd`（harness.config.json + design_system）本机不存在
   - 即 ARCHITECTURE.md 三层架构只落了协议层，「有图纸没通电」

外围：quality-gate Stop hook（[[quality-gate]]）不含 UI 类型清单；UI 复用实操靠 [[feedback_art_subject_confirm_before_generating]] + AIDocs 索引。

**要激活 checker**：补 projects.json + 项目 harness.config.json + 改掉 caoxinying 硬编码路径。

**同事只有 x3-project 仓时的卡点（2026-08-19 实证）**：主链可跑（client-ui-common-rules + common-rules 全 git-tracked）；🔴换皮验收链断在 qa_reskin——UI_Reskin_Guide 指定的配套 skill `L2_x2_to_x3_reskin`（qa_reskin/preview 五件套）**不在工程仓**（在 git.tap4fun.com skills/x3/agent_skill.git）；🔴设计阶段检查（ux-checklist/复用强制项）AIDocs 无对应物；⚠️Spirits 占比判基准法+易误判件清单只在本人 memory（[[reference-x3-aidocs-index]]），同事易拿 X2 搬来界面当视觉基准。补法优先级：①占比判据回馈进 UI_Reskin_Guide ②补 L2 skill 获取指引 ③设计 checklist 挪进 common-rules。
**✅ 2026-08-19 已修，落 dev_festival(ec6d1741f0f)/dev_digkeys(9181494d7fe)**：①②进 UI_Reskin_Guide（新 §4.1 视觉基准判定 + L2 获取指引，L2 实测在 agent_skill 仓 `UX/L2_x2_to_x3_reskin/`）；③新建 `AIDocs/common-rules/ui-design-precheck.md`（复用前置+信息结构四硬指标+高频决策既定答案）+ 注册进 client-ui-common-rules SKILL.md（主题 12）；顺带把两分支缺的 ui-ux-review.md（dev blob 原样）+新版 SKILL.md 带过去。**⏳ dev 主线还没有这三个修复**——要进正式线需 feature 分支+MR 另走。提交手法=零接触 plumbing 多文件版（见 [[x3-mr]]）。

**⚠️ 本套不在 AIDocs 里；AIDocs 有另一套平行体系（交付阶段审查，完整可用）**：`C:\x3-project\AIDocs\common-rules\ui-ux-review.md`（36条+12项交付自查，源 ui-ux-pro-max 已 X3 化）+ `ux\UI_Reskin_Guide.md`（资源合规）+ `x3-frameworks\html-deliverable-ux-checklist.md`（HTML 交付物专用）；路由归口=工程内 skill `client-ui-common-rules`。分工：L1 管设计侧（原型/复用质检），AIDocs 管实现后审查；两边互不引用。
