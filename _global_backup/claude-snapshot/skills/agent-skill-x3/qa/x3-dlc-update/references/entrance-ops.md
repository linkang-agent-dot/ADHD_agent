# Entrance 操作（X3，写入统一走 update-dlc.js）

> 🔴 **2026-11 起口径：mcp-tgs v0.0.9 移除了 mcporter 和 tgs_call.py。**
> TGS 服务器条目放在客户端**用户级** MCP 配置（Claude Code `~/.claude.json` / Cursor `~/.cursor/mcp.json`），
> 脚本经 `scripts/tgs-mcp-call.js` 读同一份配置直连，与对话共用 key / 登录态。
> **改 entrance 一律走 `scripts/update-dlc.js`** —— 它带着 gold 的三道闸（计划戳记 / 改前基线核对 / 改后回读）。

## update_type 枚举（X3 / X2 共用）

| 值 | 含义 |
| ---- | ------ |
| 0 | 关闭更新 |
| 1 | 按需下载 |
| 2 | 启动时更新 |
| 3 | 游戏内更新（默认推荐） |
| 4 | 应用商店更新 |

## 当前操作方式

- 查询：用 `update-dlc.js` 生成逐条计划，或用 TGS 的「客户端入口配置查询」只读核对。
- 日常更新：`update-dlc.js` 修改 `main` 和已有的 `ondemand`；缺 `main` 时按 ut3 补建，`patch` 不动。
- beta：按测试者母包版本与渠道查询后，用 `--bundle-id` + `--id` 精确点名。
- gold：先给用户看逐条计划；用户确认后同参数加 `--confirmed`，脚本核对改前值并回读落值。
- `default` 老包线停更，脚本在分组、全量和精确点名模式下均硬跳过。

底层写请求只传 `id + bundle_source` 做部分更新。历史上的 `tgs_call.py entrance-patch` 手工路径没有发布计划闸门，不能用于日常写入。

## 底层通道参考：tgs-mcp-call.js（update-dlc.js 内部使用）

server 以用户级 MCP 配置现值为准（只配要用的环境）；各环境需分别登录。以下命令只用于只读诊断，发布写入必须走 `update-dlc.js`：

```bash
# 列路由（找 entrance 命令名）
node {SKILL_DIR}/scripts/tgs-mcp-call.js mcp-tgs-goldus3 list_routes '{"service":"gateway2","gameid":"x3"}'
# 查询（gateway2 工具，command 用中文路由名）
node {SKILL_DIR}/scripts/tgs-mcp-call.js mcp-tgs-goldus3 gateway2 '{"command":"客户端入口配置查询","gameid":"x3","params":{"bundle_id":"..."}}'
```

对话里也可直接用客户端已加载的 `mcp-tgs-<env>` 工具（同一环境多个独立查询用 `batch_call`，见 mcp-tgs SKILL.md）。

坑（均为实测）：

- 返回**可能是** MCP 包裹层 `{content:[{text:"<TGS原始JSON>"}]}`，**也可能直出业务 JSON（无包裹层）**——2026-08-13 实测同一台机器两种都出现过；解析必须两种都兼容（有 `content` 键则剥 `content[0].text`，否则整体就是业务 JSON），只按包裹层解析会把正常返回误判为空
- `Login required` 时把 URL 原样给用户浏览器登录（beta/gold 各自独立登录）
- 写操作用「客户端入口配置部分更新」只传 `id + bundle_source`，绝不全字段 PUT（大整数时间戳会被序列化成科学计数法导致 TGS ParseInt 失败）
- ⚠️ **`bundle_source` 参数类型是 string，必须传 JSON 数组的字符串形式**（`json.dumps(数组)`），直接传数组会被拒 `{"error_code":5000,"error_msg":"invalid bundle_source"}`（2026-08-13 实证，list_routes 的参数定义可查各字段类型）。被拒时**线上零变更**，修正格式后可安全重发；同理 `gate_addr`/`cdn_url` 等 map 字段若要传也是 JSON 串
