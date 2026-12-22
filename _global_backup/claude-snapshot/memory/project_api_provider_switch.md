---
name: API Provider 切换记录
description: Claude Code API provider 切换历史 + one-hub(onehub.akacm.com) 接入的三道坑与回滚法，切 provider / onehub 报错时先读
metadata:
  node_type: memory
  type: project
  originSessionId: 2a2daf32-b751-4b78-9efe-680ec6884e2b
  modified: 2026-09-18T02:25:37.137Z
---

**当前状态（2026-09-18 起）**：已切到 one-hub，`~/.claude/settings.json` 的 `env` 带
`ANTHROPIC_BASE_URL` + `ANTHROPIC_AUTH_TOKEN`，`model` 改为裸 `claude-opus-5`。
备份 = `settings.json.bak.20260918_onehub`（回滚见文末）。
⚠️ **仍有未解决阻断**：真实会话报 400，见「三道坑」第③条。

## 三道坑（2026-09-18 实测，全部一次性踩齐）

### ① base URL 必须带 `/claude`
- Anthropic 兼容入口 = `https://onehub.akacm.com/claude`（Claude Code 只能走这个）。
- **裸域名 `https://onehub.akacm.com` 会 403** `relay_disabled`：「本节点仅用于管理，不提供中转服务，请切到 /v1」——
  `/v1` 是 **OpenAI 兼容**入口（`/v1/chat/completions` 实测 200）。所以别人给你「把 api.openai.com 换成
  onehub.akacm.com」那句话是给 OpenAI 客户端的，**照搬到 Claude Code 会死**。

### ② 模型名不能带 `[1m]` → 代价是 1M 上下文没了
- `opus[1m]` / `claude-opus-5-1m` 都报 **503「当前分组 bi 下无可用渠道」**；只认 `GET /v1/models` 列的 20 个裸 ID
  （`claude-opus-5` / `claude-sonnet-5` / `claude-haiku-4-5` / `claude-opus-4-8`…）。
- 给裸 `claude-opus-5` 加 `anthropic-beta: context-1m-2025-08-07` 头能过（200），
  但 **Claude Code 对裸模型名不会自己带这个头** → 实际退回标准窗口。**要 1M 只能用官方 OAuth。**

### ③ ☠后端是 Bedrock → 工具定义校验比官方严，`description` 空/缺 = 整个请求 400
- 判据指纹：响应工具 id 前缀 **`toolu_bdrk_`** = 该渠道走 Bedrock。
- 报错原文 = `Invalid tool use format.` / `"reason":"REQUEST_BODY_INVALID"`。
- 实测 400 触发条件（官方 API 这些**全都容忍**，所以切过来才暴露）：

  | 条件 | 结果 |
  |---|---|
  | **`description` 为空串** | **400** ← 头号元凶 |
  | **`description` 字段缺失** | **400** |
  | 工具名含 `.` / 空格 / `:` / 中文 | 400 |
  | 重复工具名 | 400（`Improperly formed request.`） |
  | 名含 `-`/`_`/驼峰/70字符 | ✅200（这些不是问题，别乱查） |

- **一个不合规工具炸掉整个请求**（工具定义整体发送）。挂着十几个 claude.ai MCP 连接器时极易命中：
  MCP 里 `server.tool` 这种带点号命名 + 有些 server 不写 description。
- 云端连接器的工具 schema 在服务端，**本地 `.claude.json` 看不到**（那里只有本地 MCP 如 x3-project 的 UnityMCP）
  → 定位只能靠 `disableClaudeAiConnectors: true` 或 /config 关掉连接器后二分。
- ⏳ 本次到此为止，**未验证关掉连接器后是否恢复**。若关掉仍 400 = Claude Code 内置工具里就有 Bedrock 不吃的形状
  ⇒ 该网关带不动 Claude Code，只能切回官方。

## ✅已验通的（别重复测）
文本 / 工具调用 / tool_result 闭环 / thinking+tools / cache_control 多断点 / 40工具+长system /
anyOf·oneOf·additionalProperties 复杂 schema / SSE 流式 —— 全部 200 且真实出字。
❓**未验实**：响应 usage 里**没有** `cache_read_input_tokens`/`cache_creation_input_tokens` 字段，
提示缓存可能没真生效（只是没回报也可能）——别当结论，要用先自己测。

## 回滚到官方（一步）
删 `env` 里 `ANTHROPIC_BASE_URL` + `ANTHROPIC_AUTH_TOKEN` 两键、`model` 还原 `opus[1m]`，重启。
（或直接 `cp settings.json.bak.20260918_onehub settings.json`。）
**`env` 是进程启动时读的 → 任何改动都必须重启 Claude Code。**

## 🪤诊断纪律（本次我栽的，比上面技术坑更值钱）
**别拿「自己能复现的错误」冒充「用户报的错误」。** 本次我先复现出「孤儿 tool_use 无 tool_result」的 400
（报错文字 `tool_use ids were found without tool_result`）就当成用户的故障下了结论，
而用户截图其实是 `Invalid tool use format.`——**两条报错文字不同就是两回事**，我还漏看了「用户开的是新会话
不可能有被打断的历史」这个反证。⇒ 定位前先把**报错原文逐字比对**，对不上就别往下推。
见 [[feedback_report_real_state_not_almost_done]]、[[feedback_never_fabricate_tool_output]]。

## 历史
- 2026-05-22 切 one-hub → 05-25 切回官方 Team
- 2026-06-15 再切 one-hub → 同日切回官方 Team
- 2026-09-18 三切 one-hub（本次，带上面三道坑的完整记录）

**Why:** 官方 Team 走 OAuth 订阅、有 1M 上下文；one-hub 是备用/额度通道，代价=丢 1M + Bedrock 严校验。
**How to apply:** 切 one-hub 照「三道坑」逐条配（base URL 带 /claude、model 去 [1m]、先关 MCP 连接器）；切回官方按「回滚」段。
