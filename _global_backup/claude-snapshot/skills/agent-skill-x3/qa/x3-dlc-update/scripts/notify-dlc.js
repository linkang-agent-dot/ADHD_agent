#!/usr/bin/env node
/*
 * X3 DLC 钉钉发布通知。
 * webhook / @手机号 默认从同目录 config.json 读取（X3 自己的群，绝不复用 X2 的）。
 *
 * 默认预览模式（仅打印），需 --send 才真正发出。
 *
 * 用法：
 *   node notify-dlc.js --env beta \
 *     --versions "安卓包——\nhotfix：1.0.12345\n\niOS包——\nhotfix：1.0.12346" \
 *     --content "线上bug修复：\n1、X3-xxxxx ...\n2、..."
 *   ... --send   # 真正发送
 *
 * 参数：
 *   --env       beta / gold / goldus1...；用于标题环境名。默认 beta。
 *   --versions  渠道/版本块，支持 \n。渠道名用 —— 结尾，多渠道用 \n\n 分隔。
 *   --content   更新内容块，支持 \n。必须从发布表 G 列完整读取，不可省略。
 *   --content-label 更新内容段的分隔标签，默认「更新内容：」；停服部署通知经它传「━━ 更新内容 ━━」与其他节标题统一。
 *   --webhook   覆盖 config.json 的 webhook。
 *   --at        覆盖被 @ 的手机号。多个用逗号分隔（config at_mobile 同此格式）。
 *   --title     自定义完整标题（覆盖默认 ✅【X3 <Env>】dlc更新成功）。
 *               ⚠️ 钉钉机器人关键词按群不同且区分大小写：正式发布群是 `entrance`，测试群才是小写 `dlc`
 *               （config.json 的 dingtalk.keyword / dingtalk.test）。走 config 默认 webhook 时脚本会自动
 *               校验并把关键词补进标题；用 --webhook 或 .env 的 X3_DLC_DINGTALK_WEBHOOK 指向别的群时，
 *               标题里必须自己带上那个群的关键词（脚本无从判断是哪个群，只会打印提醒）。
 *   --test-group      发到 config.dingtalk.test 的测试群（webhook/at/关键词自动切）。
 *                     ⚠️ 那是发布负责人的私人群，**别人没有**，不是必经步骤。
 *   --self-test       验证脚本逻辑专用：webhook 强制指向本地黑洞，带 --send 也绝不发到真实群。
 *                     ⚠️ 自测闸门一律用它或 --test-group，**禁止拿正式群当靶子**（2026-09-18 实证发了两条垃圾消息）。
 *   --send      显式发送；不带时仅打印预览。
 *
 * ⚠️ 正式群闸门（代码级，不是文档约束）：
 *   走 config 默认 webhook（=正式群）且带 --send 时，必须先跑过一次**不带 --send 的预览**
 *   （预览会把全文打到终端，落戳记；戳记在系统临时目录 x3-dlc-notify-teststamp.json，
 *   6 小时有效，**内容改一个字就失效**）。
 *   正确顺序：不带 --send 预览 → 把全文给用户过目 → 原样加 --send 发出。
 *   2026-09-20 改口径：原来要求"先发测试群"，但测试群是发布负责人的私人群、别人没有，
 *   那样闸门对其他人就是死路；改成"预览过即可"，人人能走通，防误发的效果一样。
 *
 * 钉钉坑（沿用 X2 经验）：msgtype 用 text；text 内容禁止任何 markdown 语法
 * （###/---/** 等），否则钉钉严格渲染模式会让 \n 换行失效。
 */
const https = require("https");
const crypto = require("crypto");
const os = require("os");
const fs = require("fs");
const path = require("path");
const { loadDotenv } = require("./dotenv");

const SKILL_DIR = path.join(__dirname, "..");

// 在 main() 里调用，让失败走统一的 ERROR: 单行输出而不是模块级未捕获栈。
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
      a[key] = "true";
    } else {
      a[key] = next;
      i++;
    }
  }
  return a;
}

// ---- 正式群闸门 ----------------------------------------------------------
// 起因：2026-09-18 把消息直接打进正式群（不可撤回），当时"先给人看过"只是文档约束。
// 改为代码级：走 config 默认 webhook（=正式群）且带 --send 时，必须先跑过一次同内容的预览。
// 2026-09-20 把通行证从"发过测试群"放宽成"预览过"——测试群是某个人的私人群，别人没有。
const STAMP = path.join(os.tmpdir(), "x3-dlc-notify-teststamp.json");
const STAMP_TTL_MS = 6 * 3600 * 1000;

function bodyHash(versions, content) {
  return crypto.createHash("sha256").update(`${versions}\0${content}`).digest("hex").slice(0, 16);
}
function writeStamp(hash) {
  try {
    fs.writeFileSync(STAMP, JSON.stringify({ hash, at: Date.now() }), "utf8");
  } catch (e) {
    console.error(`[提醒] 预览戳记写入失败（${e.message}），发正式群时闸门会拦住，重跑一次预览即可`);
  }
}
function readStamp() {
  try {
    return JSON.parse(fs.readFileSync(STAMP, "utf8"));
  } catch {
    return null;
  }
}
// 返回 null 放行，返回字符串=拒绝理由
function checkStamp(hash) {
  const st = readStamp();
  if (!st) return "这条内容还没预览过（无戳记）";
  if (st.hash !== hash) return "预览过的内容与本次不一致（版本块或更新内容有改动），要重新预览";
  const age = Date.now() - (st.at || 0);
  if (age > STAMP_TTL_MS) return `预览戳记已过期（${Math.round(age / 3600000)} 小时前），要重新预览`;
  return null;
}

function send(webhook, payload) {
  return new Promise((resolve, reject) => {
    const req = https.request(
      webhook,
      { method: "POST", headers: { "Content-Type": "application/json" } },
      (res) => {
        let data = "";
        res.on("data", (c) => (data += c));
        res.on("end", () => {
          try {
            resolve(JSON.parse(data));
          } catch {
            resolve(data);
          }
        });
      },
    );
    req.on("error", reject);
    req.write(JSON.stringify(payload));
    req.end();
  });
}

async function main() {
  const args = parseArgs(process.argv.slice(2));

  const CONFIG = loadConfig();
  loadDotenv(SKILL_DIR);

  const dt = CONFIG.dingtalk || {};
  // --self-test（2026-09-18 新增）：验证闸门/排版逻辑专用。强制把 webhook 指向本地黑洞端口，
  // 于是带不带 --send 都绝不会打到任何真实钉钉群。起因：当天自测闸门时拿正式群当靶子，
  // 连发两条 V/C 垃圾消息并 @ 了两位负责人——其中一条还是我自己加参数绕过刚写的闸门发的（那个逃生口已删）。
  const selfTest = args["self-test"] === "true";
  // --test-group：直接取 config.dingtalk.test 的群，省得手抄 webhook / 抄错关键词（2026-09-18 新增）
  const toTestGroup = args["test-group"] === "true";
  if (toTestGroup && !(dt.test && dt.test.webhook)) {
    throw new Error("--test-group 需要 config.json 的 dingtalk.test.webhook，当前未配置");
  }
  // 群来源：--test-group > --webhook > .env > config.json 默认（正式发布群）
  const fromArg = !toTestGroup && !!(args.webhook && args.webhook !== "true");
  const fromEnv = !toTestGroup && !fromArg && !!process.env.X3_DLC_DINGTALK_WEBHOOK;
  const webhook = toTestGroup
    ? dt.test.webhook
    : fromArg
      ? args.webhook
      : process.env.X3_DLC_DINGTALK_WEBHOOK || dt.webhook;
  const atRaw = toTestGroup
    ? dt.test.at_mobile
    : args.at && args.at !== "true"
      ? args.at
      : process.env.X3_DLC_DINGTALK_AT || dt.at_mobile;
  // 支持多个 @：config 可为数组或逗号分隔字符串（如 "15988048922,18980984176"）
  const atMobiles = (
    Array.isArray(atRaw) ? atRaw : String(atRaw || "").split(/[,，]/)
  )
    .map((s) => String(s).trim())
    .filter((s) => s && !s.includes("<"));

  if (selfTest) {
    console.error("[self-test] webhook 已强制指向 127.0.0.1:1（黑洞），本次绝不会发到任何真实群。");
  }

  if (!webhook || String(webhook).includes("<")) {
    throw new Error(
      "钉钉 webhook 未配置：请在 config.json 的 dingtalk.webhook 填 X3 发布群机器人地址，或在 .env 填 X3_DLC_DINGTALK_WEBHOOK（勿复用 X2 群）",
    );
  }

  const envRaw = args.env && args.env !== "true" ? args.env : "beta";
  const env = envRaw.charAt(0).toUpperCase() + envRaw.slice(1);
  const versions = (
    args.versions === "true" || !args.versions ? "" : args.versions
  ).replace(/\\n/g, "\n");
  const content = (
    args.content === "true" || !args.content ? "" : args.content
  ).replace(/\\n/g, "\n");
  // 内容段分隔标签：默认「更新内容：」保持旧调用方原样；停服部署通知传「━━ 更新内容 ━━」。
  const contentLabel =
    args["content-label"] && args["content-label"] !== "true"
      ? args["content-label"].replace(/\\n/g, "\n")
      : "更新内容：";
  const doSend = args.send === "true";

  // 钉钉机器人关键词过滤区分大小写（2026-07-20 实测：正式群=entrance，测试群=小写 dlc；不含关键词报 310000 且消息不会进群）。
  const defaultTitle = `✅【X3 ${env}】dlc更新成功`;
  let title =
    args.title && args.title !== "true"
      ? args.title.replace(/\\n/g, "\n")
      : defaultTitle;
  // 只有走 config 默认 webhook（= 已知是正式群）时才自动校验并补关键词。
  // --webhook / .env 覆盖指向的是哪个群、关键词是什么，脚本无从判断，补错反而会顶掉正确关键词，
  // 所以改为只提醒，由调用方自己保证标题含该群关键词。
  const keyword = toTestGroup ? "dlc" : fromArg || fromEnv ? null : dt.keyword;
  if (keyword) {
    if (
      !title.includes(keyword) &&
      !versions.includes(keyword) &&
      !content.includes(keyword)
    ) {
      title = `${title}（${keyword}已生效）`;
    }
  } else {
    console.error(
      `[提醒] webhook 由 ${fromArg ? "--webhook" : ".env"} 覆盖，未自动补关键词。` +
        "请确认标题含该群的机器人关键词（测试群=小写 dlc，正式群=entrance），否则钉钉回 310000 且消息不进群。",
    );
  }

  const lines = [title, versions, "", contentLabel, content];
  if (atMobiles.length) lines.push(atMobiles.map((m) => `@${m}`).join(" "));
  const text = lines.join("\n");

  const payload = {
    msgtype: "text",
    text: { content: text },
    at: atMobiles.length ? { atMobiles, isAtAll: false } : { isAtAll: false },
  };

  if (!doSend) {
    // 预览就落戳记：这是「发正式群前必须让人看过内容」这道闸的通行证。
    // 2026-09-20 改：原来只有 --test-group 才落戳记，但测试群是某个人的私人群、
    // 别人根本没有——那样闸门对其他人就是死路。改成"预览过即可"，人人能走通。
    writeStamp(bodyHash(versions, content + "\0" + contentLabel));
    console.log("DRY_RUN（未发送，加 --send 才真正发出）");
    console.log("---");
    console.log(text);
    console.log("---");
    console.log("↑ 把这段给用户过目，确认后再加 --send 发出。");
    return;
  }

  // ---- 闸门：正式群必须先预览过同一份内容 ----
  // 2026-09-20 口径改了：原来要求"先发测试群"，但测试群是发布负责人的私人群、
  // 别人没有，那样闸门对其他人是死路。现在只要**跑过一次不带 --send 的预览**即可通行
  // （预览会把全文打到终端，由人过目）。有测试群的人照旧可以 --test-group，同样落戳记。
  const hash = bodyHash(versions, content + "\0" + contentLabel);
  const isOfficial = !toTestGroup && !fromArg && !fromEnv; // 走 config 默认 webhook = 正式群
  if (isOfficial) {
    const why = checkStamp(hash);
    if (why) {
      console.error(`⛔ 拒绝发正式群：${why}。`);
      console.error("   发正式群前必须让人看过这条内容。先去掉 --send 跑一次预览：");
      console.error('     node notify-dlc.js --env <env> --versions "..." --content "..."');
      console.error("   把打印出来的全文给用户过目，确认后原样加 --send 重跑本条。");
      console.error("   （改了任何一个字都要重新预览——戳记按内容哈希算）");
      process.exit(2);
    }
  }

  const res = await send(selfTest ? "https://127.0.0.1:1/blackhole" : webhook, payload);
  console.log(JSON.stringify(res));
  if (res.errcode !== 0) {
    console.error("发送失败:", res.errmsg);
    process.exit(1);
  }
  if (toTestGroup) {
    writeStamp(hash);
    console.log("已发【测试群】。下一步：把测试群里的实际排版给用户看，确认后去掉 --test-group 重跑发正式群。");
  } else {
    console.log("钉钉通知发送成功");
  }
}

main().catch((e) => {
  console.error("ERROR:", e.message || e);
  process.exit(1);
});
