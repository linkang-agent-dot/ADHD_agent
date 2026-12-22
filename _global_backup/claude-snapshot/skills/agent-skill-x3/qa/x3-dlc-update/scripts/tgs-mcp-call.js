#!/usr/bin/env node
/*
 * tgs-mcp-call.js — 调一次 mcp-tgs 远程 MCP 工具（替代 mcporter，2026-11）
 *
 * mcp-tgs v0.0.9 起不再使用 mcporter：服务器条目放在「客户端自身的用户级 MCP 配置」里
 * （Streamable HTTP + X-TGS-ACCESS-KEY header，key 即登录凭据）。本脚本读同一份配置直连，
 * 与对话里的 mcp-tgs 工具共用同一个 key、同一次登录。
 *
 * 用法：node tgs-mcp-call.js <server> <tool> '<argsJson>'
 *   例：node tgs-mcp-call.js mcp-tgs-beta gateway2 '{"command":"客户端入口配置查询","gameid":"x3","params":{}}'
 * 输出：stdout 打印 tools/call 的 result JSON（{content:[{type,text}],...}，与 `mcporter call --output json` 同形）
 *       传输层失败时打印 {"error":"MCP transport: ..."} 并以 2 退出（调用方据此重试）
 *
 * 配置查找顺序（只读用户级）：
 *   1. 环境变量 TGS_MCP_CONFIG 指定的 JSON 文件（取 mcpServers）
 *   2. Claude Code ~/.claude.json
 *   3. Cursor ~/.cursor/mcp.json
 *   TGS_MCP_CLIENT=claude|cursor 可强制只用其中一个。
 * 需要 Node 18+（内置 fetch）。
 */

const fs = require("fs");
const os = require("os");
const path = require("path");

const PROTOCOL_VERSION = "2025-03-26";
const TIMEOUT_MS = Number(process.env.TGS_MCP_TIMEOUT_MS || 120000);

function readServers(file) {
  try {
    if (!fs.existsSync(file)) return null;
    const j = JSON.parse(fs.readFileSync(file, "utf8"));
    return j && typeof j.mcpServers === "object" ? j.mcpServers : null;
  } catch {
    return null;
  }
}

function resolveServer(name) {
  const home = os.homedir();
  const sources = [];
  if (process.env.TGS_MCP_CONFIG) sources.push(process.env.TGS_MCP_CONFIG);
  const force = (process.env.TGS_MCP_CLIENT || "").toLowerCase();
  if (!force || force === "claude") sources.push(path.join(home, ".claude.json"));
  if (!force || force === "cursor") sources.push(path.join(home, ".cursor", "mcp.json"));
  for (const f of sources) {
    const s = (readServers(f) || {})[name];
    if (s && (s.url || s.baseUrl)) return { url: s.url || s.baseUrl, headers: { ...(s.headers || {}) }, file: f };
  }
  const err = new Error(
    `找不到 MCP 服务器 '${name}'（已查找：${sources.join("、")}）。` +
      "按 mcp-tgs SKILL.md 步骤 2 在用户级 MCP 配置里添加该条目（URL + X-TGS-ACCESS-KEY）。",
  );
  err.config = true;
  throw err;
}

async function post(srv, body, sessionId, protocolVersion) {
  const headers = {
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
    ...srv.headers,
  };
  if (sessionId) headers["Mcp-Session-Id"] = sessionId;
  if (protocolVersion) headers["MCP-Protocol-Version"] = protocolVersion;
  return fetch(srv.url, { method: "POST", headers, body: JSON.stringify(body), signal: AbortSignal.timeout(TIMEOUT_MS) });
}

async function readMessage(res, id) {
  const ct = res.headers.get("content-type") || "";
  const text = await res.text();
  if (ct.includes("text/event-stream")) {
    for (const block of text.split(/\r?\n\r?\n/)) {
      const data = block
        .split(/\r?\n/)
        .filter((l) => l.startsWith("data:"))
        .map((l) => l.slice(5).trimStart())
        .join("\n");
      if (!data) continue;
      try {
        const msg = JSON.parse(data);
        if (msg && msg.id === id) return msg;
      } catch {
        /* 跳过非 JSON 块 */
      }
    }
    throw new Error(`SSE 中没有 id=${id} 的响应：${text.slice(0, 200)}`);
  }
  return text ? JSON.parse(text) : null;
}

async function main() {
  const [server, tool, argsJson] = process.argv.slice(2);
  if (!server || !tool) {
    console.error("用法：node tgs-mcp-call.js <server> <tool> '<argsJson>'");
    process.exit(64);
  }
  const args = argsJson ? JSON.parse(argsJson) : {};
  const srv = resolveServer(server);

  const init = await post(srv, {
    jsonrpc: "2.0", id: 1, method: "initialize",
    params: { protocolVersion: PROTOCOL_VERSION, capabilities: {}, clientInfo: { name: "x3-dlc-update", version: "2.0.0" } },
  });
  if (!init.ok) throw new Error(`initialize HTTP ${init.status} ${(await init.text()).slice(0, 200)}`);
  const sessionId = init.headers.get("mcp-session-id");
  const initMsg = await readMessage(init, 1);
  if (initMsg && initMsg.error) throw new Error(`initialize 错误 ${JSON.stringify(initMsg.error)}`);
  const pv = (initMsg && initMsg.result && initMsg.result.protocolVersion) || PROTOCOL_VERSION;
  await (await post(srv, { jsonrpc: "2.0", method: "notifications/initialized" }, sessionId, pv)).text().catch(() => {});

  const res = await post(srv, { jsonrpc: "2.0", id: 2, method: "tools/call", params: { name: tool, arguments: args } }, sessionId, pv);
  if (!res.ok) throw new Error(`tools/call HTTP ${res.status} ${(await res.text()).slice(0, 300)}`);
  const msg = await readMessage(res, 2);
  if (sessionId) {
    fetch(srv.url, { method: "DELETE", headers: { ...srv.headers, "Mcp-Session-Id": sessionId }, signal: AbortSignal.timeout(5000) }).catch(() => {});
  }
  if (msg && msg.error) {
    process.stdout.write(JSON.stringify({ isError: true, content: [{ type: "text", text: JSON.stringify(msg.error) }] }));
    process.exit(1);
  }
  process.stdout.write(JSON.stringify((msg && msg.result) || {}));
}

main().then(
  () => setTimeout(() => process.exit(0), 50),
  (e) => {
    if (e && e.config) {
      process.stdout.write(JSON.stringify({ error: String(e.message) }));
      process.exit(3);
    }
    const cause = e && e.cause ? ` (${e.cause.code || e.cause.message || e.cause})` : "";
    process.stdout.write(JSON.stringify({ error: `MCP transport: ${e && e.message}${cause}` }));
    process.exit(2);
  },
);
