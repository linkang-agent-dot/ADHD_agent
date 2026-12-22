---
name: reference_x3_bugfix_skill
description: X3 项目级 bug-fix skill（八步流程）——位置、为什么在家目录起 cc 看不到、两条铁律、必达的交付格式
metadata: 
  node_type: memory
  type: reference
  originSessionId: 805424f3-9020-40fb-b6e9-126c10bb4b19
  modified: 2026-09-21T12:18:25.437Z
---

# X3 `bug-fix` skill：改 X3 BUG 的第一入口

**2026-09-21 同事原话**：「这种 BUG 可以把 Jira 贴给他然后用 `bug-fix` 技能改，我都用的这个，基本上很少出错。」
配的示例就是一条 Jira 链接 + `bug-fix` 两个词：`https://jira.tap4fun.com/browse/AI-40195 bug-fix`。

## 📍 位置 + 为什么你常常"看不到"它

```
C:\x3-project\.claude\skills\bug-fix\
  SKILL.md
  references\  jira-query.md / client-bug-forensics.md / exceptions-to-runtime-evidence.md
               / check-db-freshness.md / test-data-prep.md
```

☠ **这是项目级 skill，绑 `C:\x3-project`**。在 `C:\Users\linkang` 起 cc **它不会出现在可用 skill 列表里**，
`Skill` 工具也调不到（2026-09-21 实测）。
⇒ **要用它，cc 必须在 `C:\x3-project`（或其子目录）起**。同款目录规则见 [[reference_x3_unity_mcp]] 的「起 cc 的目录铁律」。
临时用不了时的降级：直接 `cat C:\x3-project\.claude\skills\bug-fix\SKILL.md` 按它的流程手跑（本次就这么办的）。

## 用法

> 一条 Jira 链接（`X3NEW-*` / `X3-*` / `AI-*` / `CS-*`）+ 「用 bug-fix」即可。
> 覆盖面不止 Jira：QA 转的问题、客服转的玩家投诉、Crashlytics 崩溃、线上异常、
> 「帮我看看这咋回事」「定位一下根因」「判定是不是 bug」都走它。

## 两条最容易违反的铁律

1. **先实证再改代码** — 动代码前必须有**运行时证据**（Loki 服务端日志 / Datain BI 埋点 / DB / 客户端复现截图）
   证明"生产环境确实以 BUG 描述的方式出错了"。**纯代码审阅推断（"这里缺 try-finally，所以可能是它"）禁止直接动手。**
   - 🔓 **4 类可跳过实证的例外**（其余一律不行）：①字面量 typo ②空引用路径确定可达
     ③**配置表 ID/字段名写错** ④同函数内 Clear→Read 顺序错。
     ☠「缺 null 检查 / 时序不安全 / 并发竞态 / 公式可能算错」**都不在例外内**。
   - 自检口径：**能贴日志/DB/Datain 才算「已实证」，只能贴代码行号算「未实证」**，后者必须标注。
2. **工单前提先溯源** — 工单里每个 magic number / 字段名 / 系统名，动手前都要 grep 到
   `file:line` / 配置表行 / UI 文案位置，或明确标 `[未溯源，暂假设]`。
   漏这步的代价是**方向被带偏、返工 3-5 轮**（SKILL.md 里举的 X3NEW-999 会话反转了 4 次）。

另外三条常踩：**不擅自改需求**（BUG 只纠正"实现 vs 既有策划口径"的偏差，觉得数值不合理→另开需求单）、
**先宽后窄**（diff 偏大或动到共享模块必须走收窄复查，用户说「收」就收、不争论）、
**不强行假定是 BUG**（结论必须三选一：是 BUG / 非 BUG(WAD) / 无法确认）。

## 八步 + 必达交付格式

```
1.复现 → 2.定位(先 Loki+Datain 实证，再 grep 代码) → 3.根因 → 4.方案 → 5.修复验证 → 6.回归交付 → 7.测试建议 → 8.新老兼容
        分支：3B 判 WAD 收尾（写 Jira 评论通知报告人，不进 4-8） / 4B 涉策划口径先回球
```

**每次必达**的报告六节（可直接贴 Jira / MR 描述）：
`1.问题描述 / 2.根因 / 3.修复说明(改动文件+核心逻辑+收窄说明) / 4.验证结果 / 5.测试建议 / 6.新老兼容分析`

- **阶段 7 测试建议**必须 QA 不读代码就能执行：P0 主路径（前置/步骤/预期）、P1 边界+关联+环境、P2 平台、数据准备(GM)、验收标准勾选项。
- **阶段 8 新老兼容**结论**五选一或组合**：①纯热更可修 ②需配置同步 ③需服务端先发 ④**需强更/资源更新** ⑤需数据迁移。
  必答：影响范围(客户端 Hotfix/AOT/资源 · 服务端 · 配置表) / 最低兼容版本 / 发布顺序 / 老包行为 / 存量数据 / 风险点 / 回滚方案。
  ⚠️ **判「客户端资源」还是「服务端热更」**见 [[reference_x3_kadmin_deploy]] 的三条判据——配置表 bytes 是打进 AssetBundle 的**客户端资产**，只发服务端无效。

## 它会去调的下游 skill（别自己重写）

`DebugUtils`（运行时取证/feval）· `ai-to-sql`（Datain BI 埋点）· `x3-logcli`（Loki 服务端日志）·
`jira-communication`（查工单，**别用 WebFetch，会被登录页挡**；降级方案见 `references/jira-query.md`）·
`query-config-table` · `query-db`（MongoDB）· `igame-skill` / `igame-gm-send`（造测试数据）·
`firebase-crashlytics` / `profiler-analyzer`（客户端崩溃/性能）· `backup-db` / `start-server`。

## 与家目录那套的关系

家目录 CLAUDE.md 的「改BUG/修BUG → `systematic-debugging` + [[reference_jira]] + [[workflow_bugfix_ops]]」是**通用/配置类 BUG**路由；
**X3 代码/功能类 BUG 优先走这个项目级 `bug-fix`**（它把 Loki/Datain 实证、新老兼容、测试建议都固化进流程了）。
[[workflow_bugfix_ops]] 里「操作 Jira 前必须先问用户确认」那条**仍然适用**（写评论/转派/改状态都要先问）。

## 首次实战（2026-09-21 纪念卡85 黑屏）

无 Jira 单、纯配置值错（命中例外③）⇒ 跳过 Datain 实证，靠客户端复现截图 + 配置对照定的性。
产出按六节格式给了全文，阶段 8 结论=「需配置同步 + 客户端资源更新(DLC)」。
明细见 [[reference_x3_local_server_truth]]（怎么本地验）+ [[reference_x3_gdconfig_truth]]（配置在哪、怎么提 MR）。

- ☠ **用户偏好（2026-10-20）：自己已在本地服/设备实测过的修复，报告不写「测试建议」一节**（原话「已经测试完毕了，还测试啥」）⇒ 六节缩成五节：问题 / 根因 / 修复 / 验证结果（写清怎么测的、前后对比）/ 新老兼容。只有没实测、要交 QA 测的才保留测试建议。
