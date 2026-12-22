# -*- coding: utf-8 -*-
"""X3 DLC 环境体检 —— 开工前跑一次，把"跑到一半才发现"的问题提前暴露。

🔴 全程只读：不发钉钉、不改 entrance、不触发构建。体检脚本自己制造事故就没意义了。

用法：
    python doctor.py             # 全量（含一致性核对，约 40 秒）
    python doctor.py --quick     # 跳过一致性核对与口径漂移，只查依赖/配置/登录/连通（约 10 秒）

退出码：有 ✗（阻断）时 1，否则 0。

检测不到的（别指望它给你全部的安全感）：
  · 钉钉 webhook 是否真的有效 —— 除非真发一条，否则测不出来，只能检查配置项存在
  · 这波在 beta 验没验过 —— beta 条目按母包版本分，不同人配不同条目，
    没有单一的"beta 当前版本"可比。要确认只能问人：谁、在哪个母包上、验的哪个版本
  · 母包版本对不对 —— 只有装包的人知道
  · 打包会不会失败 —— 那要真跑 Jenkins
  · 这一波该走哪种发布模式 —— 人的决策，见 references/release-modes.md
"""
import argparse
import json
import re
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []  # (level, title, detail, fix)   level: ok / warn / fail / info


def add(level, title, detail="", fix=""):
    RESULTS.append((level, title, detail, fix))


def load_config():
    with open(os.path.join(SKILL_DIR, "config.json"), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- 依赖
def check_deps():
    try:
        import requests  # noqa: F401
        add("ok", "Python requests")
    except ImportError:
        add("fail", "Python requests 缺失", "build-dlc.py 用它", "pip install -r requirements.txt")

    import subprocess
    try:
        v = subprocess.run(["node", "-v"], capture_output=True, text=True, shell=True, timeout=30)
        add("ok", "Node %s" % (v.stdout or "").strip()) if v.returncode == 0 else add(
            "fail", "Node 不可用", (v.stderr or "")[:80], "装 Node"
        )
    except Exception as e:
        add("fail", "Node 不可用", str(e)[:80], "装 Node")

    # 2026-11 起不再需要 mcporter：TGS 走 scripts/tgs-mcp-call.js（Node 18+ 内置 fetch）
    try:
        v = subprocess.run(["node", "-e", "process.stdout.write(String(typeof fetch))"],
                           capture_output=True, text=True, shell=False, timeout=30)
        if (v.stdout or "").strip() != "function":
            add("fail", "Node 版本过低（缺内置 fetch）", "tgs-mcp-call.js 需要 Node 18+", "升级 Node 到 18 以上")
    except Exception:
        pass


# ---------------------------------------------------------------- 配置
def check_config(cfg):
    chans = [c for c in cfg.get("channels", []) if not str(c.get("bundle_id", "")).startswith("<")]
    act = [c for c in chans if not c.get("excluded")]
    if act:
        add("ok", "config.json", "%d 个渠道在用（%d 个 excluded）" % (len(act), len(chans) - len(act)))
    else:
        add("fail", "config.json 没有可用渠道", "", "检查 channels")

    # 平台字段——缺了会导致那个渠道被跳过（见 update-dlc.js 的 mainFor）
    bad = [c["bundle_id"] for c in act if str(c.get("platform", "")).lower() not in ("android", "ios")]
    if bad:
        add("warn", "有渠道的 platform 字段不是 android/ios", "、".join(bad),
            "补好 platform，否则 update-dlc.js 会跳过它们并计 fail")

    add("info", "TGS 通道 = tgs-mcp-call.js", "读用户级 MCP 配置直连（mcp-tgs v0.0.9+，不再需要 mcporter）")


MAIN_BRANCHES = ("qa", "dev", "master")


def _find_repo():
    """定位 x3-project 仓库根：--repo > 从 cwd 往上找 .git > 常见路径。"""
    import subprocess
    d = os.getcwd()
    for _ in range(6):
        if os.path.isdir(os.path.join(d, ".git")) and os.path.isdir(os.path.join(d, "client")):
            return d
        nd = os.path.dirname(d)
        if nd == d:
            break
        d = nd
    for g in ("D:/x3-project", os.path.expanduser("~/x3-project")):
        if os.path.isdir(os.path.join(g, "client")):
            return g
    return None


def check_config_exported(branch, repo=None):
    """🔴 打包前必查：这个分支上最新提交的配置改动，产物导进仓库没有。

    今天（2026-09-20）就是卡在这儿——有人改了 tsv，导表 job 之后才单独推产物，
    中间那段时间打包会漏掉配置。

    判据（**不要 grep .bytes，那是 LFS 指针，任何 key 都搜不到**）：
      主判据 = 最后一次 tsv 改动的 commit，是否是最后一次产物提交的**祖先**
               （是 = 导表时已经带上了它）；
      补充   = 该分支最近一次导表 job 成功的时间是否晚于那次 tsv 提交
               （应对"导表跑了但产物无变化、没产生新 commit"的情况）。
    只管 qa / dev / master 三个主分支，其他分支不走导表流程，跳过。
    """
    import subprocess
    if branch not in MAIN_BRANCHES:
        add("info", "配置导表检查已跳过", "分支 %s 不在 qa/dev/master 里，不走导表流程" % branch)
        return
    repo = repo or _find_repo()
    if not repo:
        add("warn", "配置导表未检查", "找不到 x3-project 仓库根", "用 --repo <路径> 指定")
        return

    def git(*a, timeout=180):
        return subprocess.run(["git"] + list(a), cwd=repo, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)

    git("fetch", "origin", branch, "--quiet")  # 不 fetch 会拿过期数据下结论
    ref = "origin/" + branch
    tsv = git("log", "-1", "--format=%H|%h|%ad|%an|%s", "--date=format:%m-%d %H:%M",
              ref, "--", "gdconfig/**/*.tsv").stdout.strip()
    art = git("log", "-1", "--format=%H|%h|%ad", "--date=format:%m-%d %H:%M",
              ref, "--", "client/Assets/Res/Config/ProtoGen").stdout.strip()
    if not tsv:
        add("ok", "配置导表 (%s)" % branch, "该分支没有 tsv 改动历史")
        return
    if not art:
        add("warn", "配置导表 (%s)" % branch, "找不到 ProtoGen 产物提交记录")
        return
    t_sha, t_short, t_date, t_who, t_msg = (tsv.split("|", 4) + [""] * 5)[:5]
    a_sha, a_short, a_date = (art.split("|", 2) + [""] * 3)[:3]

    covered = git("merge-base", "--is-ancestor", t_sha, a_sha).returncode == 0
    if covered:
        add("ok", "配置导表 (%s)" % branch,
            "最后一次 tsv 改动 %s(%s) 已被产物提交 %s(%s) 覆盖" % (t_short, t_date, a_short, a_date))
        return
    add("fail", "配置导表 (%s)：有 tsv 改动还没导进仓库" % branch,
        "tsv %s %s %s「%s」\n     产物最后一次提交 %s %s，**不包含它**"
        % (t_short, t_date, t_who, t_msg[:36], a_short, a_date),
        "先跑 X3导配置（branch=%s）把产物导进来，再打包——"
        "否则这波包的配置是旧的。若确认那次 tsv 改动不产生产物变化（如只改注释），可忽略" % branch)


MCP_ENVS = ("beta", "goldus1", "goldus3", "goldus5", "dev")
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")


def _user_mcp_sources():
    """用户级 MCP 配置候选（与 tgs-mcp-call.js 查找顺序一致）。"""
    home = os.path.expanduser("~")
    srcs = []
    if os.environ.get("TGS_MCP_CONFIG"):
        srcs.append(("TGS_MCP_CONFIG", os.environ["TGS_MCP_CONFIG"]))
    force = os.environ.get("TGS_MCP_CLIENT", "").lower()
    if force in ("", "claude"):
        srcs.append(("Claude Code", os.path.join(home, ".claude.json")))
    if force in ("", "cursor"):
        srcs.append(("Cursor", os.path.join(home, ".cursor", "mcp.json")))
    return srcs


def check_mcp_conf():
    """用户级 MCP 配置里 mcp-tgs-<env> 配没配（mcp-tgs v0.0.9 步骤 2）。返回已配环境列表。
    URL 是固定的、可代写；X-TGS-ACCESS-KEY 用 uuidgen 生成一次长期复用（它就是登录凭据）。"""
    found = {}
    for tag, f in _user_mcp_sources():
        if not os.path.exists(f):
            continue
        try:
            servers = json.load(open(f, encoding="utf-8")).get("mcpServers", {}) or {}
        except Exception as e:
            add("warn", "%s MCP 配置解析失败" % tag, str(e)[:80], f)
            continue
        for env in MCP_ENVS:
            n = "mcp-tgs-" + env
            if n in servers and env not in found:
                found[env] = (tag, servers[n])
    if not found:
        add("fail", "用户级 MCP 配置里没有任何 mcp-tgs-* 服务器",
            "已查：" + "、".join(f for _, f in _user_mcp_sources()),
            "按 mcp-tgs SKILL.md 步骤 2 在 Claude Code(~/.claude.json) / Cursor(~/.cursor/mcp.json) 用户级配置添加；跟 AI 说一声可代写")
        return []
    bad = [("mcp-tgs-" + e) for e, (_, v) in found.items()
           if not UUID_RE.match(str((v.get("headers") or {}).get("X-TGS-ACCESS-KEY", "")))]
    miss = [("mcp-tgs-" + e) for e in ("beta", "goldus3") if e not in found]
    if bad:
        add("fail", "X-TGS-ACCESS-KEY 缺失或不是 UUID", "、".join(bad), "uuidgen 生成一个填进 headers（生成一次长期复用）")
    lvl = "warn" if miss else "ok"
    add(lvl, "MCP 已配 TGS server", "、".join("mcp-tgs-%s(%s)" % (e, t) for e, (t, _) in sorted(found.items())),
        ("缺 " + "、".join(miss) + "，发对应环境前先补") if miss else "")
    return sorted(found)


# ---------------------------------------------------------------- 登录态 / 连通
def tgs_query(env, bundle_id, timeout=120):
    """只读查询，返回 (ok, payload_or_msg)。未登录时 msg 带登录 URL。走 tgs-mcp-call.js。"""
    import subprocess
    args = json.dumps({"command": "客户端入口配置查询", "gameid": "x3",
                       "params": {"bundle_id": bundle_id}}, ensure_ascii=False)
    helper = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tgs-mcp-call.js")
    p = subprocess.run(["node", helper, "mcp-tgs-" + env, "gateway2", args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", shell=False, timeout=timeout)
    raw = (p.stdout or "") + (p.stderr or "")
    if "Login required" in raw:
        i = raw.find("https://console.tap4hub.com/login")
        url = "见 tgs-mcp-call 输出"
        if i >= 0:
            url = raw[i:].split('"')[0].split()[0]
            # 返回是 JSON 文本，里面的换行是字面的反斜杠+n 两个字符，.split() 切不掉
            for sep in ("\\n", "\\r", "\\t"):
                url = url.split(sep)[0]
        return False, ("未登录|" + url)
    s, e = raw.find("{"), raw.rfind("}")
    if s < 0:
        return False, raw[:150]
    try:
        outer = json.loads(raw[s:e + 1])
        if "error" in outer and "content" not in outer:
            return False, str(outer["error"])[:150]
        txt = outer.get("content", [{}])[0].get("text", "")
        return True, json.loads(txt) if txt else outer
    except Exception as ex:
        return False, "解析失败 %s" % str(ex)[:80]


def check_tgs_login(servers):
    got = {}
    for env in [s for s in servers if s in ("beta", "goldus3")]:
        ok, data = tgs_query(env, "com.a3.tavernlegend.googleplay")
        if ok:
            add("ok", "TGS %s 已登录" % env)
            got[env] = data
        elif str(data).startswith("未登录|"):
            add("fail", "TGS %s 未登录" % env, "", "浏览器打开：" + str(data).split("|", 1)[1])
        else:
            add("warn", "TGS %s 查询异常" % env, str(data)[:110])
    return got


def check_sheets():
    try:
        import gsheet_rest as R
        R.read("X3_2026!A1:A1")
        add("ok", "Google Sheets 凭据有效")
        return True
    except Exception as e:
        m = str(e)
        if "invalid_grant" in m:
            add("fail", "Google Sheets 凭据过期", "", "python scripts/reauth_gsheet.py，把打印的 URL 给用户点开")
        else:
            add("fail", "Google Sheets 不可用", m[:110],
                "检查 X3_DLC_GSHEET_SERVER_CWD 指向的 MCP 目录是否存在")
        return False


def check_jenkins(cfg):
    import base64
    for key, alias in (("res_bundle", "110.29 res_bundle"), ("full_package", "78.75 整包(备用)")):
        j = (cfg.get("jenkins") or {}).get(key) or {}
        url, auth = j.get("url"), j.get("auth", "")
        if not url:
            continue
        user, _, pw = auth.partition("/")
        req = urllib.request.Request(url.rstrip("/") + "/api/json?tree=jobs[name]{0,1}")
        req.add_header("Authorization", "Basic " + base64.b64encode(
            ("%s:%s" % (user.strip(), pw.strip())).encode()).decode())
        try:
            urllib.request.urlopen(req, timeout=25)
            add("ok", "Jenkins %s 可达且凭据有效" % alias)
        except urllib.error.HTTPError as e:
            lvl = "fail" if key == "res_bundle" else "warn"
            add(lvl, "Jenkins %s HTTP %s" % (alias, e.code), "",
                "核 config.jenkins.%s.auth" % key)
        except Exception as e:
            lvl = "fail" if key == "res_bundle" else "warn"
            add(lvl, "Jenkins %s 不可达" % alias, str(e)[:80])


def check_cdn(gold_entities):
    """探测能力自检：拿线上正在用的版本号探，应 200；不存在的版本应 404。
    不带 -k / 关吊销检查时本机会撞 CRYPT_E_REVOCATION_OFFLINE 全返 000，看着像资源没上。"""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    def head(u):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, method="HEAD"),
                                          timeout=20, context=ctx).status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception:
            return 0

    ent = next((e for e in gold_entities if str(e.get("client_version")) == "0.10.*"), None)
    if not ent:
        add("info", "CDN 探测未做", "没拿到线上 0.10.* 条目")
        return
    cdn = ent.get("cdn_url")
    try:
        cdn = json.loads(cdn) if isinstance(cdn, str) else cdn
    except Exception:
        pass
    dom = str((cdn or {}).get("GLOBAL", "")).split(";")[0]
    ver = next((b["version"] for b in (ent.get("bundle_source") or []) if b["name"] == "main"), None)
    if not dom or not ver:
        add("info", "CDN 探测未做", "取不到域名或版本号")
        return
    hit, miss = head("%s/android/manifest/main/%s" % (dom, ver)), head("%s/android/manifest/main/9999" % dom)
    if hit == 200 and miss == 404:
        add("ok", "CDN 探测能力正常", "线上版本 %s=200，不存在版本=404" % ver)
    elif hit == 0:
        add("fail", "CDN 全返 000", "证书吊销检查离线",
            "curl 要带 -k --ssl-no-revoke；Python 侧用 ssl.CERT_NONE")
    else:
        add("warn", "CDN 探测结果异常", "已知版本 %s=%s，不存在版本=%s（期望 200 / 404）" % (ver, hit, miss))


def check_jenkins_busy(cfg):
    """有没有别人正在跑构建——今天 09-19 那波就是别人打的，事先不知道。"""
    import base64
    j = (cfg.get("jenkins") or {}).get("res_bundle") or {}
    url, auth = j.get("url"), j.get("auth", "")
    if not url:
        return
    user, _, pw = auth.partition("/")
    hdr = "Basic " + base64.b64encode(("%s:%s" % (user.strip(), pw.strip())).encode()).decode()

    def get(path):
        req = urllib.request.Request(url.rstrip("/") + path)
        req.add_header("Authorization", hdr)
        return json.loads(urllib.request.urlopen(req, timeout=25).read().decode("utf-8"))

    busy = []
    try:
        for job in ("x3_android_res_bundle", "x3_ios_res_bundle", "x3-android-aab", "x3-ios"):
            d = get("/job/%s/api/json?tree=builds[number,building]{0,1}" % job)
            b = (d.get("builds") or [{}])[0]
            if b.get("building"):
                busy.append("%s #%s" % (job, b.get("number")))
        q = get("/queue/api/json?tree=items[task[name]]")
        from collections import Counter
        raw_q = [i.get("task", {}).get("name", "?") for i in q.get("items", [])
                 if any(k in str(i.get("task", {}).get("name", "")) for k in ("res_bundle", "aab", "x3-ios", "导配置"))]
        qn = ["%s×%d" % (k, v) if v > 1 else k for k, v in Counter(raw_q).items()]
    except Exception as e:
        add("info", "Jenkins 占用情况未查到", str(e)[:70])
        return
    if busy or qn:
        add("warn", "Jenkins 上有构建在跑/排队",
            "在跑：%s；排队：%s" % ("、".join(busy) or "无", "、".join(qn) or "无"),
            "可能是别人正在发版，动手前先对齐")
    else:
        add("ok", "Jenkins 空闲", "相关 job 均无在跑/排队")


# ---------------------------------------------------------------- 一致性 / 口径
def _main_of(entities, cv):
    e = next((x for x in entities if str(x.get("client_version")) == cv), None)
    if not e:
        return None
    return next((b["version"] for b in (e.get("bundle_source") or []) if b["name"] == "main"), None)


def check_consistency(gold_gp, gold_ios):
    """Revision log / 发布表 末行 vs 线上现值。不下判断，报事实 + 报操作人。"""
    try:
        import gsheet_rest as R
    except Exception:
        return
    a = _main_of(gold_gp, "0.10.*")
    i = _main_of(gold_ios, "0.10.*")
    add("info", "线上 goldus3 主条目", "安卓 %s / iOS %s" % (a, i))

    # Revision log —— 判断"发过没有"只能看这张
    try:
        rl = R.read("X3_Revision log!A1:G200")
        last = next((r for r in reversed(rl) if r and r[0].strip()), None)
        if last:
            last = (last + [""] * 7)[:7]
            hit = (a and a in last[3]) and (i and i in last[3] or not i)
            msg = "R%d  %s  %s  %s" % (len(rl), last[0], last[5], last[3])
            if hit:
                add("ok", "Revision log 末行与线上一致", msg)
            else:
                add("warn", "Revision log 末行 ≠ 线上现值", msg + "  ← 线上是 安卓 %s / iOS %s" % (a, i),
                    "有一波发了线上没登记（TGS 无操作审计，事后查不出是谁，只能去版本群问）")
    except Exception as e:
        add("info", "Revision log 未核", str(e)[:70])

    # 发布表 —— 先看 D 列：整包发布那行本来就不该等于 dlc 主条目
    try:
        rows = R.read("X3_2026!A1:H200")
        n = len(rows)
        last = (rows[-1] + [""] * 8)[:8]
        who, when, typ, ver = last[1], last[2], last[3], last[5].replace("\n", " / ")
        head = "R%d  %s  %s  %s  %s" % (n, who, when, typ, ver[:60])
        if "整包" in typ:
            add("info", "发布表末行是整包发布，不与 dlc 主条目比", head)
        elif a and a in last[5]:
            add("ok", "发布表末行与线上一致", head)
        else:
            add("warn", "发布表末行 ≠ 线上现值", head,
                "表比线上新＝这波还没发；线上比表新＝有人没走流程。找 %s 对齐" % who)
    except Exception as e:
        add("info", "发布表未核", str(e)[:70])


def check_scope_drift(cfg, gold_gp):
    """config.branches 会纳入、但现值明显落后的条目——发布前容易被漏看。"""
    br = (cfg.get("branches") or {}).get("dev_merge_mj") or {}
    remark = br.get("channel_remark_contains")
    if not remark:
        return
    main_ver = _main_of(gold_gp, "0.10.*")
    lag = []
    for e in gold_gp:
        cv = str(e.get("client_version"))
        if cv.startswith("0.10.") or cv in ("default",):
            continue
        if remark in str(e.get("channel") or ""):
            v = next((b["version"] for b in (e.get("bundle_source") or []) if b["name"] == "main"), None)
            if v and main_ver and v != main_ver:
                lag.append("%s(id=%s) 现值 %s" % (cv, e.get("id"), v))
    if lag:
        add("warn", "有条目会被 --branch 纳入但现值落后",
            "；".join(lag) + "  ← 主条目 %s" % main_ver,
            "它靠 channel 备注「%s」纳入，不是 cv 匹配，容易漏看。发布前确认要不要跟着更" % remark)


# ---------------------------------------------------------------- 输出
ICON = {"ok": "✓", "warn": "⚠", "fail": "✗", "info": "ℹ"}


def report():
    print("─" * 66)
    order = {"fail": 0, "warn": 1, "ok": 2, "info": 3}
    for lvl, title, detail, fix in sorted(RESULTS, key=lambda r: order[r[0]]):
        print("%s %s%s" % (ICON[lvl], title, ("  " + detail) if detail else ""))
        if fix:
            print("    → %s" % fix)
    nf = sum(1 for r in RESULTS if r[0] == "fail")
    nw = sum(1 for r in RESULTS if r[0] == "warn")
    print("─" * 66)
    print("%d 项通过 / %d 阻断 / %d 警告" % (sum(1 for r in RESULTS if r[0] == "ok"), nf, nw)
          + ("        🔴 阻断项修完再开工" if nf else ""))
    return 1 if nf else 0


def main():
    ap = argparse.ArgumentParser(description="X3 DLC 环境体检（只读）")
    ap.add_argument("--quick", action="store_true", help="跳过一致性核对与口径漂移")
    ap.add_argument("--branch", default="master",
                    help="要打包的分支，决定配置导表检查针对哪条线（qa/dev/master，其他分支跳过）。默认 master")
    ap.add_argument("--repo", default=None, help="x3-project 仓库根，默认自动找")
    args = ap.parse_args()

    t0 = time.time()
    print("X3 DLC 环境体检%s  分支=%s        %s" % ("（quick）" if args.quick else "", args.branch,
                                                  datetime.now().strftime("%Y-%m-%d %H:%M")))
    cfg = load_config()
    check_deps()
    check_config(cfg)
    check_config_exported(args.branch, args.repo)
    servers = check_mcp_conf()
    logged = check_tgs_login(servers)
    check_sheets()
    check_jenkins(cfg)
    check_jenkins_busy(cfg)

    gp = ios = []
    gold = logged.get("goldus3")
    if gold:
        gp = gold.get("entities", []) if isinstance(gold, dict) else []
        check_cdn(gp)
        if not args.quick:
            ok2, d2 = tgs_query("goldus3", "com.a3.tavernlegend.appstore")
            ios = d2.get("entities", []) if ok2 and isinstance(d2, dict) else []
            check_consistency(gp, ios)
            check_scope_drift(cfg, gp)

    code = report()
    print("耗时 %.0f 秒" % (time.time() - t0))
    sys.exit(code)


if __name__ == "__main__":
    main()
