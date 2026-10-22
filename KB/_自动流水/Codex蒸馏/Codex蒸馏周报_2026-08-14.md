# Codex蒸馏周报 2026-08-14

## 本周处理（checkpoint 2026-08-10T20:36:11 之后）
- 新增 errata：**约 238 条**（本次按上限处理最早 80 条，其余 ~158 条留下周——本周纪念卡/英雄品质 UI 两大项目产出爆量）
- REPEAT_LOG 机械计数合并：**271 条**（errata 判重 198 / lesson 命中 61 / lint 硬拦截 12），已并入规则卡各行总数，卡内不再逐条罗列日期
- 再犯 top3：①**foreach 管道** ~25 次（已硬拦截，lint 实拦 9 次）②**复合命令退出码陷阱** ~18 次（含 Promise.all fail-fast 变体 ×3）③**Unity 重编译窗口期** ~14 次
- 新规则：**3 条** —— 「已完成整屏 UI = 原子资产，禁 DOM 重拼」(×5)、「helper/MCP/CLI 禁凭记忆猜接口签名」(×6)、「同槽位媒体规格先锁真源三项」(×4)
- 规则扩写：复合命令陷阱纳入 Promise.all fail-fast；GRFal 四铁律纳入"轮询掩盖安全拒绝"；编码规则纳入 pwsh -File 强制
- 移 resolved：**33 条**（19 条再犯归并 + 14 条收编进新规则）

## 健康检查
- inject_lessons.py SessionStart hook：**在位 ✓**（hooks.json:75，matcher=startup|resume|clear|compact）
- handoffs 体积：**1240 MB / 1308 文件 ⚠️ 超 500MB 阈值**（上周 339MB→本周近 4 倍，7 天自动 prune 疑似未生效，需人工检查 prune 任务）
- open 剩余：**461 条**（上周 412 + 新增 238 − 期间已消化 − 本次 33）

## 趋势
上周基线再犯仅 1 次 → 本周 271 次：不是恶化，是 errata_add.py 机械计数 08-11 上线后再犯首次被真实测量；lint 硬拦截 12 次说明物理闸门在工作。真实信号是 top3 集中度：前 3 条规则占再犯一半以上。

## 升级建议（周再犯 ≥3 且未硬拦截 → 建议加入 cmd_lint_gate.py RULES）
- ⚠️ **复合命令退出码陷阱**（18 次）：提示词注入管不住，建议 lint 拦「同一命令内 rg/Get-Process 后接 && 或 exit 判定」模式
- ⚠️ **Unity 重编译窗口期**（14 次）：建议 MCP 调用前强制探活的 PreToolUse 检查
- ⚠️ **apply_patch 长上下文**（9 次）：建议 lint 拦补丁上下文含 >200 字符单行的调用
- ⚠️ **跨层引号/转义**（10 次）：建议 lint 拦 `python -c`/`node -e` 参数含字面 `\n` 或反引号转义
- 🔴 **handoffs prune 失效**（1.24GB）：优先级最高的人工待办
