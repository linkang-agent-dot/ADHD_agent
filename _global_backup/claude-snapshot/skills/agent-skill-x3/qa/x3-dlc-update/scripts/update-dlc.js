#!/usr/bin/env node
/*
 * X3 DLC 热更批量更新脚本
 *
 * 设计要点（与 X2 老脚本的本质区别）：
 *   1. 底层不自己拼 JWT/HTTP：经 scripts/tgs-mcp-call.js 调 mcp-tgs 远程 MCP 服务，读客户端
 *      用户级 MCP 配置（Claude Code ~/.claude.json / Cursor ~/.cursor/mcp.json），与对话共用同一
 *      X-TGS-ACCESS-KEY / 登录态（2026-11 起 mcp-tgs v0.0.9 移除 mcporter，本脚本同步去掉 mcporter）。
 *   2. 不硬编码任何 bundle_id/版本/CDN/gate_addr —— 运行时 entrance-query 动态拉取
 *      目标渠道当前所有条目，只把 bundle_source 里的 main（可选 ondemand/patch）
 *      版本号替换掉，其余字段原样保留（走 TGS「客户端入口配置部分更新」真·PATCH，只传 id + bundle_source）。
 *      因此无需预先知道 X3 的任何渠道细节，也就不存在"瞎编 X3 值"的风险。
 *   3. X3 版本项语义：main=每次要更的 DLC；已有 ondemand 默认跟 main 同步；patch 不动。
 *   4. gold 排除：client_version=0.5 或 channel 含"patch测试专用"硬跳过；iOS 渠道 channel
 *      含"提审"默认跳过（--include-review 才纳入）。
 *   5. gold 写操作闸门：生产环境默认只出"操作计划预览"，确认后加 --confirmed 才真正提交。
 *
 * 用法（⚠️ 双平台必须分别给号，X3 安卓与 iOS 是独立号段）：
 *   node update-dlc.js --env beta --bundle-id com.a3.tavernlegend.googleplay --id <核对后的ID> --main <安卓号> --dry-run
 *   node update-dlc.js --env beta --main <安卓号> --bundle-id com.a3.tavernlegend.googleplay --id <核对后的ID>
 *   # 边角操作：只动某几条 / 给特定母包单独配（配 beta 的典型用法）
 *   node update-dlc.js --env beta --id <ID1,ID2> --main <本端版本号>
 *   node update-dlc.js --env beta --bundle-id <渠道bundle_id> --cv <母包版本> --main <本端版本号>
 *   # gold 三步：出计划 → 给用户确认 → 同一条命令加 --confirmed
 *   node update-dlc.js --env goldus3 --entrance-group mainline --main-android 4494 --main-ios 3833
 *   node update-dlc.js --env goldus3 --entrance-group mainline --main-android 4494 --main-ios 3833 --confirmed --revision-android <安卓commit> --revision-ios <iOScommit> --git-branch master --operator <姓名> --note-android "Jenkins #<安卓>" --note-ios "Jenkins #<iOS>"
 *
 * 参数：
 *   --env        必填。dev/beta/goldus1(gold)/goldus3/goldus5。
 *   --entrance-group mainline  日常入口分组；旧 --branch dev_merge_mj 仅供兼容，均不是 Git 分支。
 *   --main       单平台版本号，配合 --bundle-id 用；default 条目始终硬跳过。
 *   --main-android / --main-ios
 *                分平台版本号。**渠道跨了两个平台却只给 --main 时脚本直接拒绝**——
 *                X3 两端号段不同（安卓 4494 / iOS 3833），套同一个号必然写错一端。
 *   --branch     config.branches 存在时必填。只更新该分支映射的 entrance 版本条目
 *                （双分支并存后禁止全量刷，防止 master/dev_merge_mj 互刷）。
 *                --all-versions 显式恢复旧的全量行为（需明确知道自己在干什么）。
 *   --ondemand   可选。同时更新 ondemand 版本（仅有额外说明时用）。
 *   --patch      可选。同时更新 patch 版本（一般不动）。
 *   --bundle-id  可选。只更新指定 bundle_id；默认遍历 config.json 全部 channels。
 *   --id / --cv  精确点名条目：--id 按 entrance id（逗号分隔，如 84,139），
 *                --cv 按 client_version（如 0.10.4302）。给任一个就绕过 --branch 分组过滤。
 *                **beta 和 gold 都用得上**，不是 beta 专属：
 *                  beta —— 先问清对方装的母包版本，用 --cv 定位他那条
 *                  gold —— 补发某个渠道、回退某几条到上一版、只改一个条目
 *                ⚠️ 只是换了筛选方式，**gold 三道闸一条不少**（计划戳记里带着点名条件，
 *                拿 id=109 的计划去执行 id=138 会被拒）；排除规则也照常生效，
 *                点名的条目若被挡下会明确打印，不会静默跳过。
 *   --main-update-type 可选。main 不存在时追加用的 update_type，默认 3（游戏内更新）。
 *   --include-review   可选。gold iOS 提审包默认跳过，加此参数才纳入。
 *   --confirmed  可选。gold 生产环境确认执行（不加则只出计划预览）。
 *   --dry-run    预演，不真正提交。
 *   --revision-android / --revision-ios / --git-branch / --operator / --note-android / --note-ios
 *                双平台 gold 成功后，commit 相同合一行，不同拆两行，批次底色相同。单平台可用 --revision。
 *                ⚠️ `--git-branch` 是 **git 分支**（master/qa），与 `--branch`（entrance 分组键）不是一回事。
 *                不给对应平台 Revision 就不写，但会打印醒目提醒——TGS 没有任何操作审计
 *                （10 个 service、gateway2 的 65 个路由都没有操作日志，entrance 条目也没有
 *                updated_at / operator 字段，2026-09-20 实测），Revision log 是唯一的追溯记录。
 *
 * gold 的三道闸（2026-09-20 起，前两道是新加的）：
 *   1) 必须先出计划：不带 --confirmed 只打印计划并把逐条改前值落进戳记
 *      （系统临时目录 x3-dlc-plan-stamp.json，30 分钟有效，参数变了即失效）。
 *      没有匹配戳记就 --confirmed → exit 2 拒绝。
 *   2) 改前基线核对：执行时逐条比对现值与计划里的改前值，不符就不动那一条并报告。
 *      起因是 2026-09-20 实证——线上早被别人刷到 4494/3833，而 Revision log / 回退log 里都没有记录，
 *      只凭表或记忆判断改前值必然踩空。
 *   3) 改后回读核对：每个渠道提交完重查一次，以线上事实判成功，不信返回文本里的 success 字样。
 */
const { execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const os = require("os");

const SKILL_DIR = path.join(__dirname, "..");
const { loadDotenv } = require("./dotenv");

// 在 main() 里调用，让失败走统一的 ERROR: 单行输出而不是模块级未捕获栈。
let CONFIG;
const TGS_CHANNEL = "mcp"; // 2026-11 起唯一通道：tgs-mcp-call.js（用户级 MCP 配置直连）

// gold 计划戳记：dry-run 出计划时落盘，--confirmed 执行时据此核对改前值。
// TTL 取 30 分钟——出完计划到用户拍板通常几分钟内；拖久了线上可能已被别人刷过。
const PLAN_STAMP = path.join(os.tmpdir(), "x3-dlc-plan-stamp.json");
const PLAN_STAMP_TTL_MIN = 30;
function readPlanStamp() {
  try {
    return JSON.parse(fs.readFileSync(PLAN_STAMP, "utf8"));
  } catch {
    return null;
  }
}
function writePlanStamp(scope, baselines) {
  try {
    fs.writeFileSync(
      PLAN_STAMP,
      JSON.stringify({ scope, at: Date.now(), baselines }),
      "utf8",
    );
  } catch (e) {
    console.error(`[提醒] 计划戳记写入失败（${e.message}），--confirmed 会拒绝执行`);
  }
}
function loadConfig() {
  const p = path.join(SKILL_DIR, "config.json");
  if (!fs.existsSync(p)) throw new Error(`未找到 config.json：${p}`);
  try {
    return JSON.parse(fs.readFileSync(p, "utf8"));
  } catch (e) {
    throw new Error(`config.json 解析失败（检查 JSON 语法）：${e.message}`);
  }
}

function parseArgs(argv) {
  const a = {};
  for (let i = 0; i < argv.length; i++) {
    if (!argv[i].startsWith("--")) continue;
    const key = argv[i].slice(2);
    const next = argv[i + 1];
    if (!next || next.startsWith("--")) {
      a[key] = true;
    } else {
      a[key] = next;
      i++;
    }
  }
  return a;
}

function assertConfigReady() {
  // 2026-11：mcp-tgs v0.0.9 移除 mcporter / tgs_call.py，TGS 通道统一为 tgs-mcp-call.js
  // （读用户级 MCP 配置直连，不再有通道选择）。config.tgs_call_path 已废弃、不再读取。
  if (!Array.isArray(CONFIG.channels) || CONFIG.channels.length === 0) {
    throw new Error("config.json 缺少 channels");
  }
}

// 同步退避（本脚本全程同步执行，不能用 setTimeout）
function sleepSync(ms) {
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
}

// MCP server 名：约定 mcp-tgs-<env>（与 mcp-tgs SKILL.md 的别名表一致）。
function mcpServer(env) {
  return `mcp-tgs-${env}`;
}

const MCP_CALL = path.join(__dirname, "tgs-mcp-call.js");

// 经 tgs-mcp-call.js 调 gateway2。返回 stdout 文本（tools/call result 的 JSON，{content:[{text}]}，
// 与过去 mcporter --output json 同形），交给既有的 extractEntities / 成功判定处理。
// 用 `node <script>` 数组传参，Windows 上不经 shell，--args JSON 的引号不会被剥。
// 传输层瞬时错误（脚本输出 {"error":"MCP transport: ..."} 且退出码 2）按 gold-release.md 退避重试；
// 业务错不重试，交由调用方判定。
function mcpCall(env, command, params, tries = 3) {
  const argsJson = JSON.stringify({ command, gameid: CONFIG.gameid || "x3", params });
  let last = "";
  for (let i = 0; i < tries; i++) {
    let out = "";
    try {
      out = execFileSync(process.execPath, [MCP_CALL, mcpServer(env), "gateway2", argsJson], {
        encoding: "utf8",
        maxBuffer: 64 * 1024 * 1024,
        timeout: 180000,
      });
    } catch (e) {
      out = (e.stdout || "") + (e.stderr || "");
    }
    if (out.includes("Login required")) {
      const li = out.indexOf("https://console.tap4hub.com/login");
      const url =
        li < 0
          ? "见 tgs-mcp-call 输出"
          : out.slice(li).split(/\s/)[0].split('"')[0].split("\\")[0];
      throw new Error(`TGS 未登录（env=${env}）。把这个链接给用户在浏览器登录后重试：${url}`);
    }
    if (/找不到 MCP 服务器/.test(out)) {
      throw new Error(`${JSON.parse(out).error}`);
    }
    if (/"error"\s*:\s*"MCP transport/.test(out)) {
      last = out.slice(0, 200);
      sleepSync(2000 * (i + 1));
      continue;
    }
    if (out.indexOf("{") >= 0) return out;
    last = out.slice(0, 200);
  }
  throw new Error(`TGS MCP 调用失败（${tries} 次）：${last}`);
}

// 统一入口：保持原签名，内部按通道分流，主流程无需改写。
//   ["entrance-query", env, "--gameid", g, "--bundle-id", b]
//   ["call", env, "--payload-file", file]   payload = {gameid, calls:[{service,command,params}]}
function tgsCall(args) {
  const sub = args[0];
  const env = args[1];
  if (sub === "entrance-query") {
    const i = args.indexOf("--bundle-id");
    if (i < 0) throw new Error("entrance-query 缺 --bundle-id");
    return mcpCall(env, "客户端入口配置查询", { bundle_id: args[i + 1] });
  }
  if (sub === "call") {
    const i = args.indexOf("--payload-file");
    if (i < 0) throw new Error("call 缺 --payload-file");
    const payload = JSON.parse(fs.readFileSync(args[i + 1], "utf8"));
    const c = (payload.calls || [])[0];
    if (!c) throw new Error("payload 里没有 calls[0]");
    return mcpCall(env, c.command, c.params);
  }
  throw new Error(`TGS 通道未实现子命令：${sub}`);
}

// 从 entrance-query 输出里抽取条目数组。tgs-mcp-call.js 输出 MCP tools/call 的 result：
// {content:[{text:"<TGS原始JSON字符串>"}]}，TGS 结构可能是 {entities:[...]} 或 {result:{entities:[...]}}。
// 逐层剥开：截最外层 {...} → 取 content[0].text → 解析，做容错解析。
function extractEntities(raw) {
  const s = raw.indexOf("{"),
    e = raw.lastIndexOf("}");
  if (s < 0 || e < 0)
    throw new Error(`entrance-query 无 JSON：${raw.slice(0, 300)}`);
  let outer;
  try {
    outer = JSON.parse(raw.slice(s, e + 1));
  } catch {
    throw new Error(`entrance-query 外层非 JSON：${raw.slice(s, s + 300)}`);
  }
  // 剥 MCP tools/call 包裹层
  let data = outer;
  const txt =
    outer && outer.content && outer.content[0] && outer.content[0].text;
  if (typeof txt === "string") {
    if (txt.includes("Login required")) throw new Error("TGS 未登录，请先登录");
    try {
      data = JSON.parse(txt);
    } catch {
      throw new Error(
        `entrance-query content.text 非 JSON：${txt.slice(0, 200)}`,
      );
    }
  }
  const candidates = [data, data.result, data.data].filter(Boolean);
  for (const c of candidates) {
    if (Array.isArray(c.entities)) return c.entities;
    if (Array.isArray(c)) return c;
  }
  throw new Error(
    `entrance-query 未找到 entities：${JSON.stringify(data).slice(0, 300)}`,
  );
}

// 分支→entrance 版本匹配。spec 支持：精确串 / 数组 / '0.9.*' 前缀通配。
function versionMatchesSpec(cv, spec) {
  const list = Array.isArray(spec) ? spec : [spec];
  return list.some((s) => {
    s = String(s);
    if (s.endsWith("*")) return String(cv).startsWith(s.slice(0, -1));
    return String(cv) === s;
  });
}

// --entrance-group mainline 是日常入口分组；旧 --branch dev_merge_mj 仅保留兼容。
// 构建 Git 分支（qa/master）不能直接作为入口分组。
function resolveBranch(args) {
  const branches = CONFIG.branches || {};
  const names = Object.keys(branches).filter((k) => !k.startsWith("_"));
  if (names.length === 0) return null; // 未配置分支，维持旧行为
  if (args["all-versions"]) return null; // 显式要求全量（旧行为）
  // 用 --id / --cv 精确点名时，已经比分组更窄了，不必再要求 --branch
  const named = (args.id && args.id !== true) || (args.cv && args.cv !== true);
  if (named) return null;
  if (args["entrance-group"] && args.branch)
    throw new Error("--entrance-group 与旧 --branch 不可同时指定");
  const group = args["entrance-group"];
  if (group && group !== "mainline")
    throw new Error("当前日常入口分组只支持 --entrance-group mainline");
  const b = group === "mainline" ? "dev_merge_mj" : args.branch;
  if (!b || b === true)
    throw new Error("必须指定 --entrance-group mainline；旧 --branch dev_merge_mj 仅供兼容，default 已停更");
  if (!branches[b])
    throw new Error(`入口分组 ${b} 不在 config.branches 中`);
  return { name: b, cfg: branches[b] };
}

function shouldSkipVersion(cv) {
  const policy = CONFIG.version_update_policy || {};
  if (!policy.update_wildcard_and_default) return false;
  if (cv === "default") return false;
  const re = new RegExp(
    policy.skip_specific_version_regex || "^\\d+\\.\\d+\\.\\d+$",
  );
  return re.test(cv); // 具体版本号 → 跳过
}

// gold 生产环境的强制排除规则（2026-06-23 用户确认 + goldus3 实测）：
// 1) patch 测试专用条目：client_version == "0.5"（channel 含 "patch测试专用"）—— 全平台硬跳过
// 2) iOS 提审包：channel 含 "提审"，且仅在 iOS 渠道（bundle_id 含 appstore）才检测；
//    实测 cv 不固定（如 0.1.1），必须靠 channel 识别。默认跳过，--include-review 才纳入。
// 返回跳过原因字符串；不跳过返回 null。
function goldExcludeReason(entry, env, includeReview, platform) {
  if (!/^goldus/.test(env)) return null;
  const cv = String(entry.client_version || "");
  const channel = String(entry.channel || "");
  const isIos = String(platform || "").toLowerCase() === "ios";
  if (cv === "0.5" || channel.includes("patch测试专用")) return "patch测试专用";
  if (isIos && channel.includes("提审"))
    return includeReview
      ? null
      : "iOS提审包(默认不更，加 --include-review 才更)";
  return null;
}

// 替换 bundle_source 数组里指定 name 的 version；X3 语义：
//   main = 每次要更的 DLC（默认改它）；ondemand 仅显式传入时改；patch 一般不动（不传就不碰）。
//   main 不存在时按 update_type=3（游戏内更新）追加；ondemand/patch 不存在则不追加。
function patchBundleSource(bundleSource, opts) {
  const arr = Array.isArray(bundleSource)
    ? bundleSource.map((s) => ({ ...s }))
    : [];
  const setVer = (name, ver, appendUpdateType) => {
    if (ver == null) return;
    const item = arr.find((s) => s.name === name);
    if (item) {
      item.version = String(ver);
    } else if (appendUpdateType != null) {
      arr.push({ name, version: String(ver), update_type: appendUpdateType });
    }
  };
  setVer("main", opts.main, opts.mainUpdateType);
  setVer("ondemand", opts.ondemand, null);
  setVer("patch", opts.patch, null);
  return arr;
}

function main() {
  const args = parseArgs(process.argv.slice(2));

  CONFIG = loadConfig();
  loadDotenv(SKILL_DIR);

  const env = args.env;
  const main = args.main;
  if (!env || env === true)
    throw new Error("必须指定 --env（dev/beta/goldus1/goldus3/goldus5）");
  // 分平台版本号（2026-09-20 新增）：X3 安卓与 iOS 是两条独立号段（如安卓 4494 / iOS 3833），
  // 原来只有一个 --main，对所有渠道用同一个号 —— 不带 --bundle-id 跑一次就会把 iOS 刷成安卓号。
  // SKILL.md 的示例恰恰是不带 --bundle-id 的，照着做就是线上事故。下面按平台取号，并在
  // 跨平台却只给单个 --main 时直接拒绝。
  const mainAndroid =
    args["main-android"] != null && args["main-android"] !== true
      ? String(args["main-android"])
      : null;
  const mainIos =
    args["main-ios"] != null && args["main-ios"] !== true
      ? String(args["main-ios"])
      : null;
  if ((!main || main === true) && !(mainAndroid || mainIos))
    throw new Error(
      "必须指定版本号：单平台用 --main（配合 --bundle-id），双平台用 --main-android 与 --main-ios",
    );

  const branch = resolveBranch(args); // 这里的 branch 是 entrance 分组，不是 Git 构建分支
  const revisionAndroid = args["revision-android"] && args["revision-android"] !== true
    ? String(args["revision-android"]) : null;
  const revisionIos = args["revision-ios"] && args["revision-ios"] !== true
    ? String(args["revision-ios"]) : null;
  if (mainAndroid && mainIos && args.revision && args.revision !== true)
    throw new Error("双平台不能共用一个 --revision；请分别传 --revision-android 和 --revision-ios");
  if ((revisionAndroid && !revisionIos && mainIos) || (revisionIos && !revisionAndroid && mainAndroid))
    throw new Error("双平台自动登记 Revision log 时，必须同时提供 --revision-android 和 --revision-ios");
  assertConfigReady();
  let mainUpdateType = 3;
  if (args["main-update-type"] && args["main-update-type"] !== true) {
    mainUpdateType = Number(args["main-update-type"]);
    if (!Number.isInteger(mainUpdateType) || mainUpdateType < 0 || mainUpdateType > 4)
      throw new Error(
        `--main-update-type 必须是 0-4 的整数（0关闭/1按需/2启动时/3游戏内/4应用商店），收到：${args["main-update-type"]}`,
      );
  }
  // --patch / --ondemand 漏给值时 parseArgs 会得到布尔 true，不防会把版本号写成字符串 "true"
  const patchVer = args.patch != null && args.patch !== true ? args.patch : undefined;
  // rules.sync_ondemand_with_main（2026-07-20）：未显式传 --ondemand 时 ondemand 跟随 main
  // 同步（仅更新已存在项，不补建）。与 entry 无关，提到循环外算一次，横幅与计划行共用同一个值。
  const rules = CONFIG.rules || {};
  const ondemandArg =
    args.ondemand != null && args.ondemand !== true ? String(args.ondemand) : null;
  // 按渠道平台取本次要写的 main / ondemand
  const mainFor = (ch) => {
    const p = String(ch.platform || "").toLowerCase();
    if (p === "android" && mainAndroid) return mainAndroid;
    if (p === "ios" && mainIos) return mainIos;
    return main && main !== true ? String(main) : null;
  };
  const ondemandFor = (ch) => {
    if (ondemandArg) return ondemandArg;
    return rules.sync_ondemand_with_main ? mainFor(ch) : undefined;
  };
  // --id / --cv：精确点名条目，给边角操作用（补发单渠道、回退、只动某一条、给特定母包单独配）。
  // 给了任一个就绕过 --branch 分组过滤，但 **gold 三道闸和排除规则照常生效**。
  const pickIds = (args.id && args.id !== true ? String(args.id) : "")
    .split(/[,，\s]+/).map((x) => x.trim()).filter(Boolean);
  const pickCvs = (args.cv && args.cv !== true ? String(args.cv) : "")
    .split(/[,，\s]+/).map((x) => x.trim()).filter(Boolean);
  const named = pickIds.length > 0 || pickCvs.length > 0;
  const hitIds = new Set();   // 实际命中的 id，循环完核对有没有点空

  const gameid = CONFIG.gameid || "x3";
  const isProd = /^goldus/.test(env);
  const dryRun = !!args["dry-run"];
  const noteAndroid = args["note-android"] && args["note-android"] !== true ? String(args["note-android"]) : null;
  const noteIos = args["note-ios"] && args["note-ios"] !== true ? String(args["note-ios"]) : null;
  if (isProd && args.confirmed && !dryRun) {
    if (!args["git-branch"] || args["git-branch"] === true || !["qa", "master"].includes(String(args["git-branch"])))
      throw new Error("gold 正式执行必须给实际 Git 分支：--git-branch qa 或 master");
    if (!args.operator || args.operator === true)
      throw new Error("gold 正式执行必须给真实操作人：--operator <姓名>");
    if (mainAndroid && mainIos && (!revisionAndroid || !revisionIos))
      throw new Error("gold 双平台正式执行必须分别给 --revision-android 和 --revision-ios");
    if (mainAndroid && !mainIos && !revisionAndroid && !args.revision)
      throw new Error("gold 安卓正式执行缺少 Revision");
    if (mainIos && !mainAndroid && !revisionIos && !args.revision)
      throw new Error("gold iOS 正式执行缺少 Revision");
    if (mainAndroid && mainIos && revisionAndroid !== revisionIos && (!noteAndroid || !noteIos))
      throw new Error("两端 Revision 不同时，分别用 --note-android / --note-ios 填各自 Jenkins 构建号");
  }
  const includeReview = !!args["include-review"]; // gold iOS 提审包默认跳过，加此参数才纳入

  // gold 生产环境闸门：任何写操作前必须先看操作计划（dry-run）并经用户拍板。
  // 未带 --confirmed 时强制走 dry-run，打印计划后退出，不实际提交。
  const goldNeedsPlan = isProd && !dryRun && !args["confirmed"];
  const effectiveDryRun = dryRun || goldNeedsPlan;

  let channels = CONFIG.channels.filter(
    (c) => !String(c.bundle_id).includes("<"),
  );
  const excluded = channels.filter((c) => c.excluded);
  for (const c of excluded)
    console.log(`[排除渠道] ${c.alias} (${c.bundle_id})：config 标记 excluded`);
  channels = channels.filter((c) => !c.excluded);
  if (channels.length === 0)
    throw new Error(
      "config.json 的 channels 还是占位符，请先填入 X3 真实 bundle_id",
    );
  if (args["bundle-id"] && args["bundle-id"] !== true) {
    channels = channels.filter((c) => c.bundle_id === args["bundle-id"]);
    if (channels.length === 0)
      throw new Error(`未在 config.json 找到 bundle_id=${args["bundle-id"]}`);
  }

  console.log(
    `环境=${env}${isProd ? " 【⚠️ 生产环境】" : ""}  gameid=${gameid}  main→${mainAndroid || mainIos ? `安卓 ${mainAndroid || "-"} / iOS ${mainIos || "-"}` : main}` +
      `${
        branch
          ? `  入口分组=${branch.name === "dev_merge_mj" ? "mainline" : branch.name}(${branch.cfg.alias || ""} 仅更 ${JSON.stringify(branch.cfg.entrance_versions)})`
          : named
            ? `  点名模式(${pickIds.length ? "id=" + pickIds.join(",") : ""}${pickIds.length && pickCvs.length ? " 且 " : ""}${pickCvs.length ? "cv=" + pickCvs.join(",") : ""})`
            : "  ⚠️ 全量模式(无分支过滤)"
      }` +
      `${ondemandArg ? `  ondemand→${ondemandArg}` : rules.sync_ondemand_with_main ? "  ondemand→跟随 main" : ""}${patchVer ? `  patch→${patchVer}` : ""}` +
      `${effectiveDryRun ? "  (dry-run/计划预览)" : ""}`,
  );
  if (goldNeedsPlan) {
    console.log(
      "⚠️ 生产环境(gold)：以下为操作计划预览（未提交）。确认无误后追加 --confirmed 才会真正执行。",
    );
  }

  // 跨平台守卫：X3 安卓与 iOS 号段不同（如 4494 / 3833），一个 --main 套两端必写错一端。
  // 原来没有这道检查，而 SKILL.md 的示例正是不带 --bundle-id 的 `--main <版本号>`。
  {
    const plats = new Set(
      channels.map((c) => String(c.platform || "").toLowerCase()).filter(Boolean),
    );
    if (!named && plats.size > 1 && !(mainAndroid && mainIos)) {
      throw new Error(
        `本次涉及 ${[...plats].join(" + ")} 两个平台，但只给了一个 --main。` +
          "X3 两端版本号是独立号段（如安卓 0.10.4494 / iOS 0.10.3833），套同一个号必然写错一端。\n" +
          "  改用：--main-android <安卓号> --main-ios <iOS号>\n" +
          "  或者：--bundle-id <单个渠道> --main <该渠道的号>，分渠道各跑一次",
      );
    }
  }

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "x3dlc-"));
  let ok = 0,
    skip = 0,
    fail = 0;

  // ---- 计划戳记：把 dry-run 那一刻的逐条改前值存下来，--confirmed 执行时逐条核对 ----
  const planned = [];
  const remarkPicked = [];
  const seenPlanKeys = new Set(); // --confirmed 时记录实际遍历到的计划条目，用于查漏
  const scopeKey = JSON.stringify({
    env,
    branch: branch ? branch.name : "(all)",
    main: main && main !== true ? String(main) : null,
    mainAndroid,
    mainIos,
    ondemand: ondemandArg,
    patch: patchVer ?? null,
    bundleId: args["bundle-id"] && args["bundle-id"] !== true ? args["bundle-id"] : null,
    includeReview,
    mainUpdateType,
    pickIds: pickIds.slice().sort(),
    pickCvs: pickCvs.slice().sort(),
  });
  let stampBaselines = null;
  if (isProd && !effectiveDryRun) {
    const st = readPlanStamp();
    if (!st || st.scope !== scopeKey) {
      console.error(
        "⛔ 拒绝执行：没有与本次参数匹配的计划。\n" +
          "   gold 写操作必须先跑一次不带 --confirmed 的同参数命令出计划、给用户确认，再加 --confirmed 执行。\n" +
          (st ? `   （现有戳记对应的是另一组参数：${st.scope}）\n` : "") +
          "   这一步不是形式：计划里的改前值就是执行时的核对基线。",
      );
      process.exit(2);
    }
    const ageMin = (Date.now() - (st.at || 0)) / 60000;
    if (ageMin > PLAN_STAMP_TTL_MIN) {
      console.error(
        `⛔ 拒绝执行：计划已过期（${Math.round(ageMin)} 分钟前，上限 ${PLAN_STAMP_TTL_MIN} 分钟）。` +
          "线上可能已被别人改动，请重跑计划。",
      );
      process.exit(2);
    }
    stampBaselines = st.baselines || {};
  }

  for (const ch of channels) {
    console.log(
      `\n=== ${ch.bundle_id} (${ch.platform || "?"} / ${ch.branch || "?"}) ===`,
    );
    const chMain = mainFor(ch);
    const chOndemand = ondemandFor(ch);
    if (!chMain && !named) {
      console.error(
        `  ✗ 跳过：没有给 ${ch.platform || "?"} 平台的版本号（用 --main-${ch.platform} 或 --main）`,
      );
      fail++;
      continue;
    }
    const pendingVerify = [];
    let entities;
    try {
      const raw = tgsCall([
        "entrance-query",
        env,
        "--gameid",
        gameid,
        "--bundle-id",
        ch.bundle_id,
      ]);
      entities = extractEntities(raw);
    } catch (e) {
      console.error(
        `  ✗ 查询失败：${(e.message || e).toString().split("\n")[0]}`,
      );
      fail++;
      continue;
    }

    // 分支模式：该渠道平台对应的 entrance 版本 spec；平台缺映射直接报错（防止静默漏更/误更）。
    let branchSpec = null;
    if (branch) {
      branchSpec = (branch.cfg.entrance_versions || {})[ch.platform];
      if (!branchSpec) {
        console.error(
          `  ✗ 分支 ${branch.name} 未配置平台 ${ch.platform} 的 entrance 版本（config.branches）`,
        );
        fail++;
        continue;
      }
    }

    for (const entry of entities) {
      const cv = entry.client_version;

      // --id / --cv 点名过滤：没点到的静默跳过（否则每个渠道要刷几十行 SKIP）
      if (named) {
        const okId = !pickIds.length || pickIds.includes(String(entry.id));
        const okCv = !pickCvs.length || pickCvs.includes(String(cv));
        if (!(okId && okCv)) continue;
        hitIds.add(String(entry.id));
        // 点名命中了，但没给它所在平台的版本号——不能静默漏掉
        if (!chMain) {
          console.error(
            `  ✗ ${cv} (id=${entry.id}) 跳过：没给 ${ch.platform || "?"} 平台的版本号` +
              `（用 --main-${ch.platform || "android"}，或这条本就不该点名）`,
          );
          fail++;
          continue;
        }
      }

      // 老客户端均已强更；default 已停更。配置里的 frozen 说明不是脚本闸门，
      // 所以在所有入口模式（分组、--all-versions、--id/--cv）统一硬跳过。
      if (String(cv) === "default") {
        console.log(`  [SKIP] ${cv} (id=${entry.id})：老包线已停更，default 禁止更新`);
        skip++;
        continue;
      }

      const gx = goldExcludeReason(entry, env, includeReview, ch.platform);
      if (gx) {
        // 点名了却被排除规则挡下，必须说清楚——否则人会以为改了，其实没动
        console.log(
          `  [SKIP] ${cv} (id=${entry.id})：${gx}` +
            (named ? "   ← 你点名了它，但被排除规则挡下（确要改请加 --include-review）" : ""),
        );
        skip++;
        continue;
      }
      if (shouldSkipVersion(cv)) {
        console.log(`  [SKIP] ${cv}（具体版本号）`);
        skip++;
        continue;
      }
      // 分支过滤：cv 匹配 spec，或 channel 备注含 channel_remark_contains（如 cv=0.9.4058 但备注 dev_merge_mj 的条目）。
      let viaRemark = false;
      if (branchSpec) {
        const remarkHit =
          branch.cfg.channel_remark_contains &&
          String(entry.channel || "").includes(
            branch.cfg.channel_remark_contains,
          );
        viaRemark = !versionMatchesSpec(cv, branchSpec) && !!remarkHit;
        if (!versionMatchesSpec(cv, branchSpec) && !remarkHit) {
          console.log(
            `  [SKIP] ${cv} (id=${entry.id})：非 ${branch.name === "dev_merge_mj" ? "mainline" : branch.name} 入口分组条目`,
          );
          skip++;
          continue;
        }
      }

      const oldBs = entry.bundle_source;
      const newBs = patchBundleSource(oldBs, {
        main: chMain,
        ondemand: chOndemand,
        patch: patchVer,
        mainUpdateType,
      });
      const bsFind = (n) =>
        (Array.isArray(oldBs) ? oldBs : []).find((s) => s.name === n);
      const oldMain = bsFind("main");

      // 走 TGS「客户端入口配置部分更新」(真·PATCH)：只传 id + bundle_source，其余字段不动。
      // 关键：绝不重传 mt_start_at_ts 等大整数时间戳——全字段 PUT 会让大整数被序列化成
      // 科学计数法(1.7401176e+12)，TGS ParseInt 失败。部分更新只动 bundle_source 即绕开。
      //
      // 计划行必须列全本次真正会改的每一项：ondemand 默认跟随 main 同步更新
      // （config rules.sync_ondemand_with_main），只报 main 会让 gold 确认闸拿到的计划
      // 与实际提交不一致——铁律 0 要求的是逐条「改前→改后」。
      const changes = [
        `main ${oldMain ? oldMain.version : `∅(补建 ut${mainUpdateType})`} → ${chMain}`,
      ];
      for (const [name, ver] of [
        ["ondemand", chOndemand],
        ["patch", patchVer],
      ]) {
        if (ver == null) continue;
        const cur = bsFind(name); // 不存在则不补建，也就不该出现在计划里
        if (cur) changes.push(`${name} ${cur.version} → ${ver}`);
      }
      const planLine = `${cv} (id=${entry.id}) ${changes.join("，")}`;
      const oldOndemand = bsFind("ondemand");
      const baseline = {
        key: `${ch.bundle_id}#${entry.id}`,
        main: oldMain ? String(oldMain.version) : null,
        ondemand: oldOndemand ? String(oldOndemand.version) : null,
      };
      if (stampBaselines) seenPlanKeys.add(baseline.key);
      if (effectiveDryRun) {
        console.log(
          `  [计划] ${planLine}` +
            (viaRemark ? "   ⚠️ 经 channel 备注纳入（cv 不匹配本分组）" : ""),
        );
        planned.push(baseline);
        if (viaRemark) remarkPicked.push(`${cv} (id=${entry.id})`);
        ok++;
        continue;
      }

      // 改前基线核对（gold-release.md 自检规范第 1 条）。
      // 计划里的"改前值"是跑 dry-run 那一刻拉的，到 --confirmed 之间别人可能已经改过线上。
      // 2026-09-20 实证：Revision log / 回退log 里都查不到的一波（4494/3833）其实早已发到线上，
      // 只凭表或记忆判断改前值必然踩空。所以这里拿戳记里的旧值与此刻现值逐条比对，不符就不动这一条。
      if (stampBaselines) {
        const b = stampBaselines[baseline.key];
        if (!b) {
          console.error(
            `  ✗ ${cv} (id=${entry.id}) 不动：计划里没有这一条（线上新增了条目？请重跑计划）`,
          );
          fail++;
          continue;
        }
        if (b.main !== baseline.main || b.ondemand !== baseline.ondemand) {
          console.error(
            `  ✗ ${cv} (id=${entry.id}) 不动：现值与计划不符。` +
              `计划时 main=${b.main} ondemand=${b.ondemand}，此刻 main=${baseline.main} ondemand=${baseline.ondemand}。` +
              `线上被别人改过，请重新跑计划并让用户确认。`,
          );
          fail++;
          continue;
        }
      }

      const payload = {
        gameid,
        calls: [
          {
            service: "gateway2",
            command: "客户端入口配置部分更新",
            params: { id: entry.id, bundle_source: JSON.stringify(newBs) },
          },
        ],
      };
      const payloadFile = path.join(tmpDir, `partial-${entry.id}.json`);
      fs.writeFileSync(payloadFile, JSON.stringify(payload), "utf8");

      try {
        const out = tgsCall(["call", env, "--payload-file", payloadFile]);
        // 不拿返回文本当成功依据：MCP 返回包裹层与 TGS 业务字段可能变化，
        // 成功标志也未必都是 "success":true。这里只在明确报错时提前失败，
        // 真正的判定放到本渠道提交完后的回读核对（改后自检，以线上事实为准）。
        const em = out.match(/error_msg[^"]*"([^"]+)"/);
        if (em && em[1]) throw new Error(em[1]);
        if (/"isError"\s*:\s*true/.test(out))
          throw new Error(out.replace(/\s+/g, " ").slice(0, 160));
        pendingVerify.push({
          id: entry.id,
          cv,
          planLine,
          expectMain: String(chMain),
          // ondemand 缺项时按规则不补建，回读也不能要求它存在。
          expectOndemand: oldOndemand && chOndemand != null ? String(chOndemand) : null,
          expectPatch: patchVer != null && bsFind("patch") ? String(patchVer) : null,
          preservedSource: (Array.isArray(oldBs) ? oldBs : []).filter(
            (s) => s.name !== "main" && s.name !== "ondemand" && !(s.name === "patch" && patchVer != null),
          ),
        });
      } catch (e) {
        console.error(
          `  ✗ ${cv} (id=${entry.id}) 失败：${(e.message || e).toString().split("\n")[0]}`,
        );
        fail++;
      }
    }

    // ---- 改后回读核对（本渠道一次查询批量核对，不逐条查）----
    if (pendingVerify.length) {
      let after;
      try {
        after = extractEntities(
          tgsCall([
            "entrance-query",
            env,
            "--gameid",
            gameid,
            "--bundle-id",
            ch.bundle_id,
          ]),
        );
      } catch (e) {
        console.error(
          `  ⚠️ 回读失败，本渠道 ${pendingVerify.length} 条无法确认是否落值：${(e.message || e).toString().split("\n")[0]}`,
        );
        fail += pendingVerify.length;
        pendingVerify.length = 0;
        continue;
      }
      const byId = new Map(after.map((e) => [String(e.id), e]));
      for (const v of pendingVerify) {
        const e2 = byId.get(String(v.id));
        const bs = (e2 && e2.bundle_source) || [];
        const got = (n) => {
          const it = bs.find((s) => s.name === n);
          return it ? String(it.version) : null;
        };
        const okMain = got("main") === v.expectMain;
        const okOnd =
          v.expectOndemand == null || got("ondemand") === v.expectOndemand;
        // patch 及其他未指定的 bundle_source 项必须原样保留。
        const okPreserved = v.preservedSource.every((old) => {
          const current = bs.find((s) => s.name === old.name);
          return current && String(current.version) === String(old.version) &&
            String(current.update_type ?? "") === String(old.update_type ?? "");
        });
        const okPatch = v.expectPatch == null || got("patch") === v.expectPatch;
        if (okMain && okOnd && okPatch && okPreserved) {
          console.log(`  ✓ ${v.planLine}`);
          ok++;
        } else {
          console.error(
            `  ✗ ${v.cv} (id=${v.id}) 提交后回读不符：main=${got("main")}（期望 ${v.expectMain}）` +
              `，ondemand=${got("ondemand")}（期望 ${v.expectOndemand}），patch=${got("patch")}（期望 ${v.expectPatch ?? "保持原值"}），未改项=${okPreserved ? "保持原值" : "发生变化"}`,
          );
          fail++;
        }
      }
      pendingVerify.length = 0;
    }
  }

  try {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  } catch {}

  // 点名核对：--id 给了但压根没找到的，要报出来——否则"没动"会被当成"动过了"
  if (pickIds.length) {
    const missed = pickIds.filter((i) => !hitIds.has(i));
    if (missed.length) {
      console.error(
        `
⚠️ 这些 --id 在本次遍历的渠道里没找到：${missed.join("、")}。` +
          "可能 id 写错、或它属于 config.channels 之外/被 excluded 的渠道。",
      );
      fail += missed.length;
    }
  }

  // --confirmed 执行后查漏：计划里有、这一轮却没遍历到的条目（线上被删/被改得不再属于本分组）。
  // 不查的话这种情况是"静默少更一条"，比报错更难发现。
  if (stampBaselines) {
    const missed = Object.keys(stampBaselines).filter((k) => !seenPlanKeys.has(k));
    if (missed.length) {
      console.error(
        `\n⚠️ 计划里有 ${missed.length} 条这次没遇到（线上条目被删，或已不属于本分组）：${missed.join("、")}。` +
          "这几条本次没更，请核实原因。",
      );
      fail += missed.length;
    }
  }

  // gold 的计划阶段：把逐条改前值落盘，供 --confirmed 时核对
  if (isProd && effectiveDryRun && planned.length) {
    const baselines = {};
    for (const b of planned) baselines[b.key] = { main: b.main, ondemand: b.ondemand };
    writePlanStamp(scopeKey, baselines);
    console.log(
      `\n计划已记录（${planned.length} 条改前值，${PLAN_STAMP_TTL_MIN} 分钟内有效）。` +
        "用户确认后，用同一条命令加 --confirmed 执行；执行时会逐条核对现值是否仍与本计划一致。",
    );
    if (remarkPicked.length) {
      console.log(
        `ℹ️ 其中 ${remarkPicked.length} 条靠 channel 备注「${branch.cfg.channel_remark_contains}」纳入` +
          `（cv 不匹配本分组）：${remarkPicked.join("、")} —— 按既定口径跟着一起更，不必单独确认。`,
      );
    }
  }

  console.log(
    `\n${effectiveDryRun ? "计划预览" : "完成"}。${effectiveDryRun ? "将更新" : "成功"} ${ok}，跳过 ${skip}，失败 ${fail}。` +
      `${goldNeedsPlan ? "（生产环境计划预览，确认后加 --confirmed 执行）" : dryRun ? "（dry-run，未真正提交）" : ""}`,
  );

  // ---- gold 发完自动写 Revision log（2026-09-20 新增）----
  // 为什么要脚本写而不是靠人记得：TGS 没有任何操作审计（10 个 service、gateway2 的 65 个路由里
  // 都没有操作日志；entrance 条目本身也没有 updated_at / operator 字段，2026-09-20 实测）。
  // 也就是说 **Revision log 是唯一的责任追溯记录，漏一次就永久查不回是谁发的**——
  // 09-19 那波 4494/3833 就已经查不回来了。所以把"发线上"和"留记录"绑成一个动作。
  if (isProd && !effectiveDryRun && ok > 0) {
    const rev = args.revision && args.revision !== true ? String(args.revision) : null;
    if (!rev && !revisionAndroid && !revisionIos) {
      console.error(
        "\n⚠️ 没给平台对应的 Revision，Revision log 没有自动写。**必须手动补记**——" +
          "TGS 查不出谁改过 entrance，这张表是唯一的追溯记录。\n" +
          "   下次双平台分别带上：--revision-android <安卓commit> --revision-ios <iOScommit> --git-branch <master|qa> --operator <姓名> [--note <备注>]",
      );
    } else if (fail > 0) {
      console.error(
        "\n⚠️ 本次有失败条目，没有自动写 Revision log（避免登记一个只发了一半的版本）。" +
          "核清楚实际落值后手动补。",
      );
    } else {
      const gitBranch = args["git-branch"] && args["git-branch"] !== true ? String(args["git-branch"]) : "(未填)";
      const operator = args.operator && args.operator !== true ? String(args.operator) : "陈小丽";
      const note = args.note && args.note !== true ? String(args.note) : "";
      const combinedNote = note || [noteAndroid, noteIos].filter(Boolean).join(" / ");
      const date = new Date().toISOString().slice(0, 10);
      const rows = [];
      if (mainAndroid && mainIos) {
        if (!revisionAndroid || !revisionIos)
          throw new Error("双平台缺少独立 Revision，未写 Revision log；请核实两端提交后补记");
        if (revisionAndroid === revisionIos)
          rows.push([date, gitBranch, "安卓+iOS", `安卓 0.10.${mainAndroid} / iOS 0.10.${mainIos}`, revisionAndroid, operator, combinedNote]);
        else {
          rows.push([date, gitBranch, "安卓", `0.10.${mainAndroid}`, revisionAndroid, operator, noteAndroid || ""]);
          rows.push([date, gitBranch, "iOS", `0.10.${mainIos}`, revisionIos, operator, noteIos || ""]);
        }
      } else if (mainAndroid) {
        rows.push([date, gitBranch, "安卓", `0.10.${mainAndroid}`, revisionAndroid || rev, operator, noteAndroid || note]);
      } else if (mainIos) {
        rows.push([date, gitBranch, "iOS", `0.10.${mainIos}`, revisionIos || rev, operator, noteIos || note]);
      } else {
        const platform = channels[0] && channels[0].platform === "ios" ? "iOS" : "安卓";
        rows.push([date, gitBranch, platform, `0.10.${main}`, rev || revisionAndroid || revisionIos, operator, combinedNote]);
      }
      if (rows.some((row) => !row[4]))
        throw new Error("Revision log 缺少对应平台提交，入口已更新；请核实后手动补记");
      const argv = [path.join(__dirname, "gsheet_rest.py"), "append-revisions", "--rows-json", JSON.stringify(rows)];
      try {
        const out = execFileSync("python", argv, {
          encoding: "utf8",
          env: { ...process.env, PYTHONUTF8: "1" },
          maxBuffer: 8 * 1024 * 1024,
        });
        console.log(`\n${out.trim()}`);
      } catch (e) {
        console.error(
          `\n⚠️ Revision log 自动写入失败：${((e.stderr || "") + (e.message || "")).split("\n")[0]}\n` +
            "   entrance 已经改了，**请手动补这一行**。",
        );
      }
    }
  }

  if (fail > 0) process.exit(1);
}

try {
  main();
} catch (e) {
  console.error("ERROR:", e.message || e);
  process.exit(1);
}
