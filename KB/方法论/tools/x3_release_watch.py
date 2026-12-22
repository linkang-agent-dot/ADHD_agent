# -*- coding: utf-8 -*-
"""X3「上线即监控」：读 gold 每次服务器热更 / 客户端 DLC 的发布记录 → 自动解析上了什么 → 盯上线前后数据 → 出报告。

不靠人指定监控对象：发布记录本身就是监控清单。全程只读（主仓只 git show/log/diff/rev-parse；表格只读；不发钉钉）。

三路发布记录（去重合并成一条事件流）
  1. 团队发布表 Google Sheet（'X3_服务器热更' + DLC 页签 'X3_2026'）：复用 x3-svr-hotfix/record-release.py 的
     读取路径。无 OAuth token 时用它的 ChromeSheetsDriver（kadmin-browser 登录态 + gviz CSV，只读 fetch_rows）。
     ☠ 若 kadmin-browser 已在运行（可能有人正在用它热更），本轮跳过读表，不去复用/关闭别人的窗口。
  2. 本机热更证据目录 KB/_自动流水/服务器热更/*/release-trace.json
  3. GitLab CI（x3/x3-project, id 2859）master 上的 publish_android_dlc_m4 / publish_ios_dlc_m4(/backup)，
     check_android_dlc_cdn 通过才算上了线上 CDN。不用 Jenkins（已停用）。

每个事件解析「受影响对象」：base..head 的 git diff（热更=发布记录 原版本..目标版本；DLC=上一个 gold DLC 提交..本次）
  → gdconfig tsv 行级变更（ActvOnline 活动 ID、Pack 礼包 ID、引用 Pack 的列里增删的礼包号、其它表行数）
  → 客户端功能目录 / 服务端模块（热更只算服务端+配置，客户端改动另列「不随热更生效」）
  → Jira 单号（提交信息 + 更新内容）、修复项与模块关键词。

数据（D-3~D0 对 D0~D+3，按小时滚动到 D+3 封版）
  - 礼包：v1090.ods_user_order（口径同 x3_xmas_daily：pay_status=1，usd 取 actual_charge 其余 pay_price）
  - 活动：v1090.ods_user_activity_result attribute1='{"activityCfgID":<ActvOnline ID>}' 的去重人数（结算/领奖口径）
  - 修复：AI(component=X3)/CS(component=X3)/X3NEW 三源 Jira 新增单里命中模块关键词的单数
  - DLC：GameBoot_UpdateResManifestAfter.res_version 拉到本次 DLC 号的设备数
  对比口径：上线后已过 E 小时 → 基线=上线前同一钟点起、同样长度的窗口（E≤24h 取前 3 天均值，24~48h 取 D-2，48~72h 取 D-3）。

异常（先简单）：受影响礼包合计 收入 或 付费人数 较基线跌 ≥30%；或某关键词 BUG 单数 ≥ 基线期望 2 倍且 ≥3 单。标红。

用法：
  pythonw -X utf8 x3_release_watch.py --once           # 计划任务：拉记录→处理未封版事件→刷新报告与 index
  python  -X utf8 x3_release_watch.py --dry            # 只列事件流与解析结果，不查数、不写文件
  python  -X utf8 x3_release_watch.py --once --only gold-1797833838,dlc-00288f709e1   # 只处理指定事件
  python  -X utf8 x3_release_watch.py --once --since "2026-12-21 00:00"               # 改起始监控时间
输出：KB/产出-数据分析/上线即监控/<日期>_<事件>/report.html + data.json，汇总 index.html；状态 _state.json；日志 _run.log
"""
import argparse
import csv
import html
import importlib.util
import io
import json
import math
import os
import re
import subprocess
import sys
import time
import traceback
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

# ============ 路径与常量 ============
REPO = r"C:\x3-project"
HOTFIX_SCRIPTS = Path(REPO) / ".agents/skills/x3-svr-hotfix/scripts"
DLC_SCRIPTS = r"C:\Users\linkang\.claude\skills\agent-skill-x3\qa\x3-dlc-update\scripts"
ENV_FILE = Path(r"C:\Users\linkang\.claude\skills\agent-skill-x3\.env")
EVIDENCE_ROOT = Path(r"C:\ADHD_agent\KB\_自动流水\服务器热更")
OUT_ROOT = Path(r"C:\ADHD_agent\KB\产出-数据分析\上线即监控")
STATE_FILE = OUT_ROOT / "_state.json"
LOG_FILE = OUT_ROOT / "_run.log"
LOCK_FILE = OUT_ROOT / "_run.lock"
DATAIN_DIR = r"C:\ADHD_agent\skills\ai-to-sql\scripts"
FESTMON_DIR = r"C:\ADHD_agent\skills\x3-festival-monitor"
GITLAB_API = "https://git.tap4fun.com/api/v4/projects/2859"
HOTFIX_TAB = "X3_服务器热更"
HOTFIX_GID = "1900875412"
DLC_TAB = "X3_2026"
DLC_GID = "1826769578"
DATASOURCE = "TRINO_HF"
WATCH_HOURS = 72
DEFAULT_SINCE = "2026-12-21 00:00"
DROP_TH = 0.30
BUG_MULT = 2.0
BUG_MIN = 3
REV_EXPR = "(CASE WHEN o.currency_type = 'usd' THEN o.actual_charge ELSE o.pay_price END)"
LIVE_STATUSES = {"成功", "部分完成"}

# 修复类关键词词表（与节日 BUG 汇总词表合并；只收功能名，泛词「活动/礼包/排行榜/宝箱」绝不进）
EXTRA_WORDS = [
    "信物", "升星", "晋升", "远航", "公会远航", "拼图", "女仆俱乐部", "俱乐部", "配色", "染色", "皮肤",
    "英雄聊天", "海螺", "语音卡", "鉴宝", "酒馆", "礼物工坊", "纪念册", "大富翁", "异族大富翁", "棋盘",
    "累充", "联盟帮助", "盟友帮助", "回声研究", "潮汐巨兽", "战令", "引导", "暂停下载", "资源下载",
    "医院", "补兵", "兵站", "主城", "首领", "限时抢购",
]
BLACK_WORDS = {"活动", "礼包", "排行榜", "宝箱", "奖励", "任务", "问题", "修复", "显示", "异常",
               "互动", "皮肤", "引导", "聊天", "换装", "邮件", "红点", "主城", "累充"}
SERVER_MODULE_CN = {"HeroChat": "英雄聊天", "Hero": "英雄", "Trigger": "触发/任务计数", "Soldier": "兵站/医院",
                    "Activity": "活动", "Pack": "礼包", "Guild": "公会", "Union": "联盟", "Mail": "邮件"}

LOG_LINES = []


def log(msg):
    line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    LOG_LINES.append(line)
    try:
        print(line)
    except Exception:
        pass


def load_env():
    """把 agent-skill-x3/.env 里缺的键补进 os.environ（只在本进程内用，不打印）。"""
    if not ENV_FILE.exists():
        return
    for raw in ENV_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
        if "=" not in raw or raw.strip().startswith("#"):
            continue
        k, v = raw.split("=", 1)
        k, v = k.strip(), v.strip().strip("'\"")
        if k and v and k not in os.environ:
            os.environ[k] = v


# ============ git（只读） ============
def git(*args, timeout=120, binary=False):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True, timeout=timeout,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])} 失败: {r.stderr.decode('utf-8', 'replace')[:200]}")
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def resolve_sha(s):
    if not s:
        return None
    try:
        return git("rev-parse", "--verify", "--quiet", f"{s.strip()}^{{commit}}").strip() or None
    except Exception:
        return None


def tsv_rows_at(rev, rel):
    try:
        data = git("show", f"{rev}:{rel}", binary=True, timeout=120)
    except Exception:
        return None
    return list(csv.reader(io.StringIO(data.decode("utf-8", "replace")), delimiter="\t"))


def split_tsv(rows):
    """→ (hdr 字段名行, ref 引用表行, {id: row})。字段名行=首格为 ID 的行，引用行固定第 3 行。"""
    if not rows:
        return [], [], {}
    hi = next((i for i, r in enumerate(rows[:12]) if r and r[0].strip().lower() == "id"), 0)
    hdr = rows[hi]
    ref = rows[2] if len(rows) > 2 and hi >= 3 else []
    body = {}
    for r in rows[hi + 1:]:
        if r and r[0].strip() and not r[0].startswith("#"):
            body.setdefault(r[0].strip(), r)
    return hdr, ref, body


TOKEN_RE = re.compile(r"\d{4,}")


def diff_tsv(base, head, rel):
    old = tsv_rows_at(base, rel)
    new = tsv_rows_at(head, rel)
    hdr, ref, nb = split_tsv(new or [])
    _, _, ob = split_tsv(old or [])
    added = [k for k in nb if k not in ob]
    removed = [k for k in ob if k not in nb]
    changed = [k for k in nb if k in ob and nb[k] != ob[k]]
    pack_cols = {i for i, h in enumerate(hdr)
                 if (i < len(ref) and ref[i].strip() in ("Pack",)) or "packwhitelist" in h.lower()}
    pack_tokens, cols_changed = set(), {}
    for k in changed:
        o, n = ob[k], nb[k]
        for i in range(max(len(o), len(n))):
            a = o[i] if i < len(o) else ""
            b = n[i] if i < len(n) else ""
            if a != b:
                name = hdr[i] if i < len(hdr) and hdr[i] else f"col{i}"
                cols_changed[name] = cols_changed.get(name, 0) + 1
                if i in pack_cols:
                    pack_tokens |= set(TOKEN_RE.findall(a)) ^ set(TOKEN_RE.findall(b))
    for k in added:
        for i in pack_cols:
            if i < len(nb[k]):
                pack_tokens |= set(TOKEN_RE.findall(nb[k][i]))
    return {"table": rel.split("/")[-1].replace(".tsv", ""), "added": added, "removed": removed,
            "changed": changed, "cols": cols_changed, "pack_tokens": sorted(pack_tokens),
            "names": {k: (nb.get(k) or ob.get(k)) for k in (added + removed + changed)[:400]}, "hdr": hdr}


def client_module(p):
    seg = p.split("/")
    if any(x in seg for x in ("Tests", "Editor", "Tools")) or p.endswith(".meta") or "/Packages/" in p:
        return None
    if "Scripts" in seg:
        i = seg.index("Scripts")
        rest = [s for s in seg[i + 1:-1] if s not in ("UI", "Hotfix", "CSSharedHotfix", "Common", "Logic", "Server~")]
        return rest[0] if rest else (seg[i + 1] if len(seg) > i + 2 else None)
    if "Res" in seg:
        i = seg.index("Res")
        if seg[i + 1:i + 2] == ["Config"]:
            return None  # ProtoGen 配置字节，归配置表
        return "/".join(seg[i + 1:i + 3]) if len(seg) > i + 3 else None
    return None


def server_module(p):
    seg = p.split("/")
    if "Tests" in seg or not p.endswith(".cs"):
        return None
    for anchor in ("PlayerMeta", "Modules", "Module", "Systems", "Handler", "Handlers"):
        if anchor in seg:
            i = seg.index(anchor)
            if len(seg) > i + 2:
                return seg[i + 1]
            return re.sub(r"(Meta|Handler|System|Module)?\.cs$", "", seg[-1]).split(".")[0]
    return seg[-2] if len(seg) > 2 else None


JIRA_RE = re.compile(r"\b(X3NEW|AI|CS|PF|X3)-(\d{3,})\b")


def load_pack_index(head):
    rows = tsv_rows_at(head, "gdconfig/tsv/Pack__Pack.tsv")
    hdr, _, body = split_tsv(rows or [])
    ni = hdr.index("列1") if "列1" in hdr else 2
    return {k: (r[ni] if ni < len(r) else "") for k, r in body.items() if k.isdigit()}


def load_actv_index(head):
    rows = tsv_rows_at(head, "gdconfig/tsv/ActvOnline__ActvOnline.tsv")
    hdr, _, body = split_tsv(rows or [])
    out = {}
    for k, r in body.items():
        if k.isdigit():
            out[k] = {"name": r[2] if len(r) > 2 else "", "inner": r[1] if len(r) > 1 else ""}
    return out


def vocab():
    words = set(EXTRA_WORDS)
    try:
        sys.path.insert(0, FESTMON_DIR)
        import _xmas_bug_digest as bd
        words |= {w for w in list(bd.MODULE) + list(bd.STRONG) if re.search(r"[\u4e00-\u9fff]", w)}
    except Exception as e:
        log(f"WARN 读节日词表失败: {e}")
    return {w for w in words if len(w) >= 2 and w not in BLACK_WORDS}


def parse_event(ev):
    """git diff base..head → 受影响对象。"""
    base, head = resolve_sha(ev.get("base")), resolve_sha(ev.get("head"))
    res = {"base": base, "head": head, "errors": []}
    if not head:
        res["errors"].append(f"目标提交 {ev.get('head')} 本地不存在（主仓只读，不 fetch），无法解析 diff")
        return res
    if not base:
        res["errors"].append(f"基线提交 {ev.get('base')} 缺失，无法解析 diff")
        return res
    files = [l.split("\t") for l in git("diff", "--name-status", "--no-renames", base, head).splitlines() if l]
    paths = [f[-1] for f in files]
    log_txt = git("log", "--no-merges", "--format=%H\x1f%s", f"{base}..{head}")
    commits = []
    for line in log_txt.splitlines():
        if "\x1f" not in line:
            continue
        h, s = line.split("\x1f", 1)
        try:
            fl = [x for x in git("diff-tree", "--no-commit-id", "--name-only", "-r", h).splitlines() if x]
        except Exception:
            fl = []
        commits.append({"sha": h[:11], "subject": s, "server": any(x.startswith("server/") for x in fl),
                        "gdconfig": any(x.startswith("gdconfig/") for x in fl),
                        "client": any(x.startswith("client/") for x in fl)})
    is_hotfix = ev["type"] == "热更"
    tsvs = [p for p in paths if p.startswith("gdconfig/tsv/") and p.endswith(".tsv") and "/i18n/" not in p]
    tables, pack_ids, actv_ids = [], set(), set()
    pidx = load_pack_index(head)
    aidx = load_actv_index(head)
    for rel in tsvs:
        try:
            d = diff_tsv(base, head, rel)
        except Exception as e:
            res["errors"].append(f"{rel} 解析失败: {e}")
            continue
        t = d["table"]
        n = len(d["added"]) + len(d["removed"]) + len(d["changed"])
        if not n:
            continue
        tables.append({"table": t, "added": len(d["added"]), "removed": len(d["removed"]),
                       "changed": len(d["changed"]), "cols": d["cols"],
                       "ids": (d["added"] + d["changed"] + d["removed"])[:30]})
        if t.startswith("Pack__"):
            pack_ids |= {k for k in d["added"] + d["changed"] if k in pidx}
        pack_ids |= {k for k in d["pack_tokens"] if k in pidx}
        if t == "ActvOnline__ActvOnline":
            actv_ids |= set(d["added"] + d["changed"])
    client_mods, server_mods = {}, {}
    for p in paths:
        if p.startswith("client/"):
            m = client_module(p)
            if m:
                client_mods[m] = client_mods.get(m, 0) + 1
        elif p.startswith("server/"):
            m = server_module(p)
            if m:
                server_mods[m] = server_mods.get(m, 0) + 1
    rel_commits = [c for c in commits if (c["server"] or c["gdconfig"])] if is_hotfix else \
                  [c for c in commits if (c["client"] or c["gdconfig"])]
    text_pool = (ev.get("content") or "") + "\n" + "\n".join(c["subject"] for c in rel_commits)
    jira = sorted({f"{a}-{b}" for a, b in JIRA_RE.findall(text_pool)})
    content = ev.get("content") or ""
    fix_items = []
    m = re.search(r"线上bug修复[:：](.*?)(体验与配置更新|玩法优化|运营活动|实验配置|启动优化|$)", content, re.S)
    if m:
        fix_items = [x.strip(" ；;。") for x in re.split(r"\d+[、.]", m.group(1)) if x.strip(" ；;。")]
    fix_items += [c["subject"] for c in rel_commits if re.search(r"修复|客诉|fix|Fix|hotfix", c["subject"])
                  and c["subject"] not in fix_items]
    words = vocab() | {v["name"] for k, v in aidx.items() if k in actv_ids and len(v["name"]) >= 3}
    fix_text = "\n".join(fix_items)
    kws = sorted({w for w in words if w in fix_text}, key=lambda w: (-len(w), w))
    # 去掉被更长词包含的短词（「聊天」被「英雄聊天」覆盖）
    kws = [w for w in kws if not any(w != o and w in o for o in kws)][:12]
    res.update({
        "files": len(paths), "commits": len(commits), "relevant_commits": rel_commits[:80],
        "tables": tables,
        "activities": [{"id": a, "name": aidx.get(a, {}).get("name", ""), "inner": aidx.get(a, {}).get("inner", "")[:60]}
                       for a in sorted(actv_ids)],
        "packs": [{"id": p, "name": pidx.get(p, "")} for p in sorted(pack_ids, key=lambda x: int(x))],
        "client_modules": sorted(client_mods.items(), key=lambda x: -x[1])[:40],
        "server_modules": sorted(server_mods.items(), key=lambda x: -x[1])[:40],
        "jira": jira, "fix_items": fix_items[:20], "keywords": kws,
        "client_note": "热更只生效服务端与配置；范围内客户端改动需随 DLC/整包才到玩家" if is_hotfix and client_mods else "",
    })
    return res


# ============ 来源 1：发布表（只读） ============
def _load_record_release():
    os.environ.setdefault("X3_DLC_UPDATE_SCRIPTS", DLC_SCRIPTS)
    spec = importlib.util.spec_from_file_location("x3_record_release", str(HOTFIX_SCRIPTS / "record-release.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def read_sheets():
    """→ (hotfix_rows, dlc_rows, note)。OAuth 优先；没有则 browser-fallback（只 gviz 读）。"""
    rr = _load_record_release()
    try:
        rest, _ = rr.dlc_modules()
        hot = rest.read(f"'{HOTFIX_TAB}'!A1:L3000")
        dlc = rest.read(f"'{DLC_TAB}'!A1:J5000")
        return hot, dlc, "OAuth(Sheets API)"
    except Exception as e:
        oauth_err = f"{type(e).__name__}: {str(e)[:120]}"
    # browser-fallback：若 kadmin-browser 已有实例在跑，不碰（可能有人在用它热更/写表）
    sys.path.insert(0, str(HOTFIX_SCRIPTS))
    import hotfix_cli as h
    _, _, profile = rr._select_browser_and_profile(h)
    try:
        port = int((Path(profile) / "DevToolsActivePort").read_text().splitlines()[0])
        if h._cdp_alive(port):
            raise RuntimeError(f"OAuth 不可用({oauth_err})；kadmin-browser 正在运行(可能有人在用)，本轮不复用以免打断")
    except (OSError, ValueError, IndexError):
        pass
    with rr.ChromeSheetsDriver(rr._dlc_ssid(), gid=HOTFIX_GID) as d:
        hot = d.fetch_rows("A1:L3000")
        d.gid = DLC_GID
        dlc = d.fetch_rows("A1:J5000")
    return hot, dlc, f"browser-fallback(gviz 只读；OAuth 不可用: {oauth_err})"


def _iso(s):
    s = (s or "").strip()
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo:
            dt = dt.astimezone(tz=None).replace(tzinfo=None)  # 本机=北京
        return dt
    except Exception:
        return None


def hotfix_events_from_rows(rows, src):
    out = {}
    hdr = rows[0] if rows else []
    for r in rows[1:]:
        r = list(r) + [""] * (12 - len(r))
        bid = r[0].strip()
        if not bid.startswith("gold-"):
            continue
        out[bid] = {"id": bid, "type": "热更", "time": r[1].strip(), "env": r[2].strip(), "operator": r[3].strip(),
                    "scope": r[4].strip(), "base": r[5].strip(), "head": r[6].strip(), "build_release": r[7].strip(),
                    "content": r[8].strip(), "status": r[9].strip(), "verification": r[10].strip(),
                    "evidence": r[11].strip(), "sources": [src]}
    return out


def hotfix_events_from_evidence():
    out = {}
    for p in EVIDENCE_ROOT.glob("*/release-trace.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            log(f"WARN 证据文件读不了 {p}: {e}")
            continue
        if d.get("env") != "gold" or not str(d.get("batch_id", "")).startswith("gold-"):
            continue
        out[d["batch_id"]] = {"id": d["batch_id"], "type": "热更", "time": d.get("time", ""), "env": "gold",
                              "operator": d.get("operator", ""), "scope": d.get("scope", ""), "base": d.get("base", ""),
                              "head": d.get("head", ""), "build_release": d.get("build_release", ""),
                              "content": d.get("content", ""), "status": d.get("status", ""),
                              "verification": d.get("verification", ""), "evidence": str(p.parent),
                              "sources": ["本机证据目录"]}
    return out


def dlc_rows_parse(rows, now):
    """DLC 页签：A版本 B负责人 C日期(12.21) D分类 E服务器 F范围(含 0.10.xxxx) G内容 H备注(含 master sha / GitLab job)。"""
    out = []
    for i, r in enumerate(rows, 1):
        r = list(r) + [""] * (10 - len(r))
        if "DLC" not in r[3]:
            continue
        m = re.match(r"\s*(\d{1,2})\.(\d{1,2})", r[2])
        if not m:
            continue
        mon, day = int(m.group(1)), int(m.group(2))
        year = now.year if mon <= now.month else now.year - 1
        vers = re.findall(r"0\.10\.\d{4}", r[5])
        shas = [s for s in re.findall(r"\b[0-9a-f]{10,40}\b", r[7])]
        jobs = re.findall(r"\b(1\d{5})\b", r[7])
        out.append({"row": i, "date": f"{year}-{mon:02d}-{day:02d}", "owner": r[1], "kind": r[3], "range": r[5],
                    "content": r[6], "note": r[7], "versions": vers, "shas": shas, "jobs": jobs})
    return out


# ============ 来源 3：GitLab CI ============
def gl(path, raw=False, timeout=90):
    tok = os.environ.get("GITLAB_TAP4FUN_TOKEN") or os.environ.get("X3_GITLAB_TOKEN")
    if not tok:
        raise RuntimeError("缺 GITLAB_TAP4FUN_TOKEN")
    req = urllib.request.Request(GITLAB_API + path, headers={"PRIVATE-TOKEN": tok})
    b = urllib.request.urlopen(req, timeout=timeout).read()
    return b.decode("utf-8", "replace") if raw else json.loads(b)


PUBLISH_RE = re.compile(r"^publish_(android|ios)_dlc_(m4|backup)$")


def gitlab_dlc_jobs(since_dt, cache):
    """扫 success job（按 id 倒序）直到早于 since；只留 master 上的 DLC 发布。cache: job_id→解析结果。"""
    found = []
    for page in range(1, 60):
        js = gl(f"/jobs?scope[]=success&per_page=100&page={page}")
        if not js:
            break
        for j in js:
            if not PUBLISH_RE.match(j["name"]) or j.get("ref") != "master":
                continue
            jid = str(j["id"])
            if jid not in cache:
                info = {"job": j["id"], "name": j["name"], "plat": "android" if "android" in j["name"] else "ios",
                        "sha": j["commit"]["id"], "finished_at": j.get("finished_at"), "pipeline": j["pipeline"]["id"]}
                try:
                    tr = gl(f"/jobs/{j['id']}/trace", raw=True)
                    vs = re.findall(r"0\.10\.\d{4}", tr)
                    info["version"] = max(set(vs), key=vs.count) if vs else None
                except Exception as e:
                    info["version"] = None
                    info["trace_err"] = str(e)[:100]
                info["cdn"] = None
                if info["plat"] == "android":
                    try:
                        pj = gl(f"/pipelines/{j['pipeline']['id']}/jobs?per_page=100")
                        c = [x for x in pj if x["name"] == "check_android_dlc_cdn"]
                        info["cdn"] = (c[0]["status"] == "success") if c else None
                    except Exception:
                        pass
                cache[jid] = info
            found.append(cache[jid])
        oldest = _iso(js[-1]["created_at"])
        if oldest and oldest < since_dt - timedelta(days=1):
            break
    return found


def build_dlc_events(sheet_rows, jobs, since_dt):
    """一次 DLC 发布 = 一个构建提交。发布表登记 或 master+CDN 校验通过 才算 gold。"""
    by_sha = {}
    for j in sorted(jobs, key=lambda x: x["finished_at"] or ""):
        sha = j["sha"]
        e = by_sha.setdefault(sha, {"sha": sha, "jobs": [], "versions": set(), "sheet": [], "cdn": None})
        e["jobs"].append(j)
        if j.get("version"):
            e["versions"].add(j["version"])
        if j["plat"] == "android" and j.get("cdn") is not None:
            e["cdn"] = bool(e["cdn"]) or j["cdn"]
    for r in sheet_rows:
        full = [resolve_sha(s) for s in r["shas"]]
        full = [f for f in full if f]
        if not full:
            # 只有版本号：按版本号对 GitLab job
            hit = [s for s, e in by_sha.items() if set(r["versions"]) & e["versions"]]
            full = hit[:1]
        if not full:
            continue
        sha = full[0]
        e = by_sha.setdefault(sha, {"sha": sha, "jobs": [], "versions": set(), "sheet": [], "cdn": None})
        e["sheet"].append(r)
        e["versions"] |= set(r["versions"])
    events = []
    for sha, e in by_sha.items():
        gold = bool(e["sheet"]) or e["cdn"] is True
        andr = [j for j in e["jobs"] if j["plat"] == "android"]
        t = None
        if e["jobs"]:
            t = _iso(sorted((andr or e["jobs"]), key=lambda j: j["finished_at"])[0]["finished_at"])
        time_note = ""
        if not t and e["sheet"]:
            t = datetime.strptime(e["sheet"][0]["date"] + " 12:00", "%Y-%m-%d %H:%M")
            time_note = "发布表只有日期，时间按 12:00 计"
        if not t or t < since_dt - timedelta(hours=WATCH_HOURS + 24):
            continue
        content = "\n".join(r["content"] for r in e["sheet"])
        vers = sorted(e["versions"])
        srcs = (["团队发布表(DLC)"] if e["sheet"] else []) + (["GitLab CI"] if e["jobs"] else [])
        events.append({"id": f"dlc-{sha[:11]}", "type": "DLC", "time": t.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
                       "env": "gold" if gold else "未确认", "head": sha, "base": None, "content": content,
                       "versions": vers, "status": "成功" if gold else "未确认上线",
                       "status_note": "" if gold else "仅 master 构建发布 job，未见 CDN 校验通过且未登记发布表",
                       "time_note": time_note,
                       "jobs": [{k: j[k] for k in ("job", "name", "version", "cdn", "finished_at")} for j in e["jobs"]],
                       "sheet_rows": [r["row"] for r in e["sheet"]], "sources": srcs,
                       "operator": ",".join(sorted({r["owner"] for r in e["sheet"] if r["owner"]})),
                       "scope": "; ".join(r["range"].replace("\n", " ") for r in e["sheet"])[:300]})
    # base = 上一个 gold DLC 的构建提交（按时间）
    gold_list = sorted([x for x in events if x["env"] == "gold"], key=lambda x: x["time"])
    prev = None
    for x in sorted(events, key=lambda x: x["time"]):
        x["base"] = prev
        if x["env"] == "gold":
            prev = x["head"]
    return events, gold_list


# ============ 数据 ============
_execute_sql = None


def q(sql):
    global _execute_sql
    if _execute_sql is None:
        sys.path.insert(0, DATAIN_DIR)
        from _datain_api import execute_sql
        _execute_sql = execute_sql
    for k in range(6):
        try:
            return _execute_sql(sql.strip().rstrip(";"), DATASOURCE) or []
        except RuntimeError as e:
            if "Too many queued" not in str(e) or k == 5:
                raise
            time.sleep(15 * (k + 1))


_WM = None


def data_watermark(now):
    """数仓按整点批次入仓（实测滞后约 1~2h）：取 ods_user_order 最大 created_at，向下取整到整点作为可用数据上界。"""
    global _WM
    if _WM is None:
        try:
            r = q(f"SELECT max(created_at) m FROM v1090.ods_user_order WHERE partition_date >= '{now - timedelta(days=1):%Y-%m-%d}'")
            m = datetime.strptime(str(r[0]["m"])[:19], "%Y-%m-%d %H:%M:%S") + timedelta(minutes=1)
            _WM = m.replace(minute=0, second=0, microsecond=0)
        except Exception as e:
            log(f"WARN 取数仓水位失败({e})，按当前时间-2h")
            _WM = (now - timedelta(hours=2)).replace(minute=0, second=0, microsecond=0)
    return _WM


def windows(d0, now, wm=None):
    """→ (E 小时, post 窗, [基线窗...])。上界=min(整点 now, 数仓水位, D0+72h)。"""
    end = min(now.replace(minute=0, second=0, microsecond=0), wm or now, d0 + timedelta(hours=WATCH_HOURS))
    E = int((end - d0).total_seconds() // 3600)
    if E < 1:
        return 0, None, []
    d = math.ceil(E / 24)
    K = max(1, 3 // d)
    post = (d0, d0 + timedelta(hours=E))
    bases = [(d0 - timedelta(hours=24 * d * k), d0 - timedelta(hours=24 * d * k) + timedelta(hours=E)) for k in range(1, K + 1)]
    return E, post, bases


def _ts(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def _case(post, bases, col="o.created_at"):
    parts = [f"WHEN {col} >= TIMESTAMP '{_ts(post[0])}' AND {col} < TIMESTAMP '{_ts(post[1])}' THEN 'post'"]
    for i, (a, b) in enumerate(bases, 1):
        parts.append(f"WHEN {col} >= TIMESTAMP '{_ts(a)}' AND {col} < TIMESTAMP '{_ts(b)}' THEN 'b{i}'")
    return "CASE " + " ".join(parts) + " END"


def _pd_range(post, bases):
    lo = min([post[0]] + [a for a, _ in bases]) - timedelta(days=1)
    hi = post[1] + timedelta(days=1)
    return f"partition_date BETWEEN '{lo:%Y-%m-%d}' AND '{hi:%Y-%m-%d}'"


def _cmp(post_v, base_vs):
    b = sum(base_vs) / len(base_vs) if base_vs else 0
    ch = (post_v - b) / b if b else None
    return {"post": round(post_v, 2), "base": round(b, 2), "chg": None if ch is None else round(ch, 4)}


def pack_metrics(packs, post, bases):
    ids = ",".join(f"'{p}'" for p in packs)
    pd = _pd_range(post, bases).replace("partition_date", "o.partition_date")
    sql = f"""
    SELECT w, iap_id, count(*) orders, count(distinct user_id) payers, sum(rev) rev FROM (
      SELECT {_case(post, bases)} w, o.iap_id, o.user_id, {REV_EXPR} rev
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {pd} AND o.iap_id IN ({ids})
    ) t WHERE w IS NOT NULL GROUP BY GROUPING SETS ((w, iap_id), (w))"""
    rows = q(sql)
    agg, per = {}, {}
    for r in rows:
        key = r["w"]
        v = {"orders": int(r["orders"] or 0), "payers": int(r["payers"] or 0), "rev": float(r["rev"] or 0)}
        if r.get("iap_id") is None:
            agg[key] = v
        else:
            per.setdefault(str(r["iap_id"]), {})[key] = v
    bk = [f"b{i}" for i in range(1, len(bases) + 1)]

    def summarize(d):
        z = {"orders": 0, "payers": 0, "rev": 0.0}
        return {m: _cmp(d.get("post", z)[m], [d.get(b, z)[m] for b in bk]) for m in ("orders", "payers", "rev")}
    return summarize(agg), {p: summarize(d) for p, d in per.items()}


def total_metrics(post, bases):
    pd = _pd_range(post, bases).replace("partition_date", "o.partition_date")
    sql = f"""SELECT w, count(*) orders, count(distinct user_id) payers, sum(rev) rev FROM (
      SELECT {_case(post, bases)} w, o.user_id, {REV_EXPR} rev FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND {pd}) t WHERE w IS NOT NULL GROUP BY w"""
    d = {r["w"]: {"orders": int(r["orders"] or 0), "payers": int(r["payers"] or 0), "rev": float(r["rev"] or 0)}
         for r in q(sql)}
    z = {"orders": 0, "payers": 0, "rev": 0.0}
    bk = [f"b{i}" for i in range(1, len(bases) + 1)]
    return {m: _cmp(d.get("post", z)[m], [d.get(b, z)[m] for b in bk]) for m in ("orders", "payers", "rev")}


def pack_hourly(packs, d0, end):
    ids = ",".join(f"'{p}'" for p in packs)
    a = d0 - timedelta(hours=WATCH_HOURS)
    sql = f"""SELECT date_format(date_trunc('hour', o.created_at), '%Y-%m-%d %H') h, count(*) orders,
      count(distinct o.user_id) payers, sum({REV_EXPR}) rev FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND o.partition_date BETWEEN '{a - timedelta(days=1):%Y-%m-%d}' AND '{end + timedelta(days=1):%Y-%m-%d}'
      AND o.created_at >= TIMESTAMP '{_ts(a)}' AND o.created_at < TIMESTAMP '{_ts(end)}' AND o.iap_id IN ({ids})
      GROUP BY 1 ORDER BY 1"""
    return [{"h": r["h"], "orders": int(r["orders"] or 0), "payers": int(r["payers"] or 0),
             "rev": round(float(r["rev"] or 0), 2)} for r in q(sql)]


def actv_metrics(actvs, post, bases):
    attrs = ",".join("'{\"activityCfgID\":%s}'" % a for a in actvs)
    sql = f"""SELECT w, attribute1 a, count(distinct user_id) u FROM (
      SELECT {_case(post, bases, 'created_at')} w, attribute1, user_id FROM v1090.ods_user_activity_result
      WHERE {_pd_range(post, bases)} AND attribute1 IN ({attrs})) t
      WHERE w IS NOT NULL GROUP BY w, attribute1"""
    d = {}
    for r in q(sql):
        m = re.search(r"(\d+)", r["a"] or "")
        if m:
            d.setdefault(m.group(1), {})[r["w"]] = int(r["u"] or 0)
    bk = [f"b{i}" for i in range(1, len(bases) + 1)]
    return {a: _cmp(d.get(a, {}).get("post", 0), [d.get(a, {}).get(b, 0) for b in bk]) for a in actvs}


def dlc_adoption(versions, d0, end):
    if not versions:
        return {}
    # res_version 只存末段数字（0.10.5161 → '5161'）
    nums = sorted({v.split(".")[-1] for v in versions})
    sql = f"""SELECT json_extract_scalar(json_attrs,'$.res_version') rv, count(distinct json_extract_scalar(json_attrs,'$.deviceId')) n
      FROM v1090.ods_pb_client_application_log WHERE partition_date BETWEEN '{d0:%Y-%m-%d}' AND '{end + timedelta(days=1):%Y-%m-%d}'
      AND event_name='GameBoot_UpdateResManifestAfter' AND created_at >= TIMESTAMP '{_ts(d0)}' AND created_at < TIMESTAMP '{_ts(end)}'
      GROUP BY 1"""
    rows = {str(r["rv"]): int(r["n"] or 0) for r in q(sql)}
    out = {f"0.10.{n}": rows.get(n, 0) for n in nums}
    out["_启动设备合计"] = sum(rows.values())
    return out


# ---- Jira ----
_JIRA_POOL = None


def jira_pool(since_dt):
    """三源 Jira（AI/CS 限 component=X3，X3NEW 全量）since 起新增单；一次运行只拉一次。复用节日 BUG 汇总的拉取。"""
    global _JIRA_POOL
    if _JIRA_POOL is not None:
        return _JIRA_POOL
    sys.path.insert(0, FESTMON_DIR)
    import _xmas_bug_digest as bd
    s = since_dt.strftime("%Y-%m-%d %H:%M")
    srcs = {"AI": f'project=AI AND component=X3 AND created>="{s}" ORDER BY created DESC',
            "CS": f'project=CS AND component=X3 AND created>="{s}" ORDER BY created DESC',
            "X3NEW": f'project=X3NEW AND created>="{s}" ORDER BY created DESC'}
    pool = []
    for k, jql in srcs.items():
        for i in bd._search_all(jql, cap=4000):
            f = i.get("fields") or {}
            created = f.get("created", "")
            try:
                ct = datetime.strptime(created[:19], "%Y-%m-%dT%H:%M:%S")
            except Exception:
                continue
            text = (f.get("summary") or "") + "\n" + (f.get("description") or "")[:3000]
            pool.append({"src": k, "key": i["key"], "created": ct, "summary": f.get("summary") or "",
                         "type": ((f.get("issuetype") or {}).get("name") or ""), "text": text})
    _JIRA_POOL = pool
    return pool


def jira_issue(key):
    sys.path.insert(0, FESTMON_DIR)
    import _xmas_bug_digest as bd
    try:
        d = bd._get(f"issue/{key}?fields=summary,status,created,issuetype")
        f = d.get("fields") or {}
        return {"key": key, "summary": f.get("summary", ""), "status": (f.get("status") or {}).get("name", ""),
                "created": (f.get("created") or "")[:16]}
    except Exception as e:
        return {"key": key, "err": str(e)[:80]}


def bug_metrics(keywords, d0, E, pool):
    pre_a = d0 - timedelta(hours=WATCH_HOURS)
    post_b = d0 + timedelta(hours=E)
    out = []
    for w in keywords:
        hits = [x for x in pool if w.lower() in x["text"].lower()]
        row = {"kw": w}
        for src in ("AI", "CS", "X3NEW", "合计"):
            hs = [x for x in hits if src == "合计" or x["src"] == src]
            pre = sum(1 for x in hs if pre_a <= x["created"] < d0)
            post = [x for x in hs if d0 <= x["created"] < post_b]
            exp = pre * E / WATCH_HOURS
            row[src] = {"pre72": pre, "post": len(post), "expect": round(exp, 2),
                        "flag": len(post) >= BUG_MIN and len(post) >= BUG_MULT * max(exp, 0.5)}
            if src == "合计":
                row["samples"] = [{"key": x["key"], "src": x["src"], "summary": x["summary"][:80],
                                   "created": x["created"].strftime("%m-%d %H:%M")} for x in post[:8]]
        out.append(row)
    return out


# ============ 报告 ============
def pct(c):
    return "—" if c is None else f"{c*100:+.0f}%"


def money(v):
    return f"${v:,.0f}"


CSS = """body{font-family:-apple-system,'Microsoft YaHei',sans-serif;margin:24px;color:#1f2328;background:#fafafa}
h1{font-size:22px}h2{font-size:17px;margin-top:28px;border-bottom:1px solid #ddd;padding-bottom:4px}
table{border-collapse:collapse;margin:8px 0;font-size:13px;background:#fff}td,th{border:1px solid #d0d7de;padding:4px 8px;vertical-align:top}
th{background:#f3f4f6}.bad{color:#cf222e;font-weight:600}.good{color:#1a7f37}.muted{color:#6e7781;font-size:12px}
.tag{display:inline-block;padding:1px 6px;border-radius:8px;background:#eef;margin:1px;font-size:12px}
.flag{background:#ffebe9}.box{background:#fff;border:1px solid #d0d7de;border-radius:6px;padding:10px 14px;margin:8px 0}
pre{white-space:pre-wrap;font-size:12px}svg{background:#fff;border:1px solid #d0d7de}"""


def esc(s):
    return html.escape(str(s if s is not None else ""))


def spark(hourly, d0):
    if not hourly:
        return "<p class=muted>无小时数据</p>"
    W, H, P = 900, 180, 30
    xs = [datetime.strptime(r["h"], "%Y-%m-%d %H") for r in hourly]
    t0 = d0 - timedelta(hours=WATCH_HOURS)
    span = WATCH_HOURS * 2
    mx = max(r["rev"] for r in hourly) or 1
    pts = " ".join(f"{P + (x - t0).total_seconds() / 3600 / span * (W - 2 * P):.1f},{H - P - r['rev'] / mx * (H - 2 * P):.1f}"
                   for x, r in zip(xs, hourly))
    xd0 = P + WATCH_HOURS / span * (W - 2 * P)
    return (f"<svg width={W} height={H}><polyline fill=none stroke='#0969da' stroke-width=1.5 points='{pts}'/>"
            f"<line x1={xd0} y1={P/2} x2={xd0} y2={H-P} stroke='#cf222e' stroke-dasharray='4'/>"
            f"<text x={xd0+4} y={P} font-size=11 fill='#cf222e'>上线 D0</text>"
            f"<text x={P} y={H-8} font-size=11>D-3</text><text x={W-P-30} y={H-8} font-size=11>D+3</text>"
            f"<text x={P} y={14} font-size=11>小时收入峰值 {money(mx)}</text></svg>")


def render_event(ev, data):
    a = data.get("parse", {})
    m = data.get("metrics", {})
    flags = data.get("flags", [])
    h = [f"<!DOCTYPE html><html><head><meta charset=utf-8><title>上线即监控 · {esc(ev['id'])}</title><style>{CSS}</style></head><body>",
         f"<p class=muted><a href='../index.html'>← 返回全部事件</a> · 生成于 {esc(data['generated_at'])}</p>",
         f"<h1>{esc(ev['type'])} {esc(ev['id'])} <span class=muted>{esc(ev['time'])}</span></h1>"]
    if flags:
        h.append("<div class='box flag'><b class=bad>异常</b><ul>" + "".join(f"<li>{esc(f)}</li>" for f in flags) + "</ul></div>")
    st = data.get("watch", {})
    h.append(f"<div class=box>状态：{esc(ev.get('status'))} · 观察进度：上线后 {st.get('E', 0)}h / {WATCH_HOURS}h"
             f"{'（已封版）' if st.get('final') else '（每小时滚动）'} · 数仓水位 {esc(st.get('watermark', ''))} · 对比基线：{esc(st.get('baseline_desc', ''))}<br>"
             f"记录来源：{esc(' + '.join(ev.get('sources', [])))} · 操作人：{esc(ev.get('operator', ''))}<br>"
             f"范围：{esc(ev.get('scope', ''))}<br>"
             + (f"DLC 号：{esc(', '.join(ev.get('versions', [])))}<br>" if ev.get("versions") else "")
             + f"diff：{esc((a.get('base') or '')[:11])}..{esc((a.get('head') or '')[:11])}（{a.get('files', 0)} 文件，{a.get('commits', 0)} 提交）"
             + (f"<br><span class=muted>{esc(ev.get('time_note'))}</span>" if ev.get("time_note") else "") + "</div>")
    h.append(f"<h2>更新内容（发布记录原文）</h2><pre>{esc(ev.get('content') or '（发布记录无内容）')}</pre>")
    for e in a.get("errors", []):
        h.append(f"<p class=bad>{esc(e)}</p>")
    # 受影响对象
    h.append("<h2>受影响对象（自动解析）</h2>")
    if a.get("client_note"):
        h.append(f"<p class=muted>{esc(a['client_note'])}</p>")
    h.append("<table><tr><th>类别</th><th>对象</th></tr>")
    h.append("<tr><td>活动（ActvOnline）</td><td>" + ("".join(f"<span class=tag>{esc(x['id'])} {esc(x['name'])}</span>" for x in a.get("activities", [])) or "—") + "</td></tr>")
    pk = a.get("packs", [])
    h.append(f"<tr><td>礼包（Pack，{len(pk)}）</td><td>" + ("".join(f"<span class=tag>{esc(x['id'])} {esc(x['name'][:16])}</span>" for x in pk[:80]) + (f" …共 {len(pk)} 个" if len(pk) > 80 else "") or "—") + "</td></tr>")
    h.append("<tr><td>配置表</td><td>" + ("<br>".join(f"{esc(t['table'])}：改 {t['changed']} / 增 {t['added']} / 删 {t['removed']}　<span class=muted>列 {esc(', '.join(list(t['cols'])[:6]))}</span>" for t in a.get("tables", [])) or "—") + "</td></tr>")
    h.append("<tr><td>服务端模块</td><td>" + (" ".join(f"<span class=tag>{esc(k)}{('·' + SERVER_MODULE_CN[k]) if k in SERVER_MODULE_CN else ''} ({n})</span>" for k, n in a.get("server_modules", [])) or "—") + "</td></tr>")
    h.append("<tr><td>客户端功能目录</td><td>" + (" ".join(f"<span class=tag>{esc(k)} ({n})</span>" for k, n in a.get("client_modules", [])) or "—") + "</td></tr>")
    h.append("<tr><td>Jira 单</td><td>" + ("<br>".join(f"{esc(j['key'])} {esc(j.get('summary', j.get('err', '')))} <span class=muted>{esc(j.get('status', ''))}</span>" for j in data.get("jira_detail", [])) or "—") + "</td></tr>")
    h.append("<tr><td>修复项</td><td>" + ("<br>".join(esc(x) for x in a.get("fix_items", [])) or "—") + "</td></tr>")
    h.append("<tr><td>追踪关键词</td><td>" + (" ".join(f"<span class=tag>{esc(k)}</span>" for k in a.get("keywords", [])) or "—") + "</td></tr></table>")
    # 数据
    if not st.get("E") and "bugs" not in m:
        h.append(f"<h2>数据</h2><p class=muted>数仓水位 {esc(st.get('watermark'))}：上线后尚无完整 1 小时数据入仓（数仓按整点批次入仓、滞后约 1~2 小时），下一轮自动补。</p>")
    else:
        if not st.get("E"):
            h.append(f"<p class=muted>数仓水位 {esc(st.get('watermark'))}：礼包/活动数据上线后尚无完整 1 小时入仓（整点批次、滞后约 1~2 小时），下一轮自动补；BUG 单为实时数据（已过 {esc(st.get('bug_hours'))}h）。</p>")
        if "total" in m:
            t = m["total"]
            h.append(f"<h2>全游戏参照（同窗口）</h2><p>收入 {money(t['rev']['post'])} vs 基线 {money(t['rev']['base'])}（{pct(t['rev']['chg'])}）；"
                     f"付费人数 {t['payers']['post']:.0f} vs {t['payers']['base']:.0f}（{pct(t['payers']['chg'])}）"
                     f"<span class=muted>　大盘本身在动时，受影响对象的变化要扣掉大盘再看</span></p>")
        if "packs_agg" in m:
            g = m["packs_agg"]
            cls = lambda c: "bad" if c is not None and c <= -DROP_TH else ("good" if c is not None and c > 0 else "")
            h.append(f"<h2>受影响礼包（{len(pk)} 个）</h2><table><tr><th></th><th>上线后</th><th>基线</th><th>变化</th></tr>"
                     + "".join(f"<tr><td>{n}</td><td>{fmt(g[k]['post'], k)}</td><td>{fmt(g[k]['base'], k)}</td><td class={cls(g[k]['chg'])}>{pct(g[k]['chg'])}</td></tr>"
                               for k, n in (("rev", "收入"), ("payers", "付费人数"), ("orders", "成交笔数")))
                     + "</table>"
                     + ("<p class=muted>基线为 0：这批礼包在上线前同时段没有成交（多为本次才开卖的新包），无法做前后对比，只看绝对值与小时曲线。</p>" if g["rev"]["base"] == 0 else ""))
            h.append(spark(m.get("packs_hourly", []), _iso(ev["time"])))
            per = m.get("packs_per", {})
            names = {x["id"]: x["name"] for x in pk}
            top = sorted(per.items(), key=lambda kv: -(kv[1]["rev"]["post"] + kv[1]["rev"]["base"]))[:30]
            if top:
                h.append("<p class=muted>按收入前 30 个礼包（基线 ≥$100 且跌 ≥30% 标红）</p><table><tr><th>礼包</th><th>收入 后/基线</th><th>变化</th><th>付费人数 后/基线</th><th>笔数 后/基线</th></tr>")
                for pid, v in top:
                    bad = v["rev"]["base"] >= 100 and v["rev"]["chg"] is not None and v["rev"]["chg"] <= -DROP_TH
                    h.append(f"<tr class={'flag' if bad else ''}><td>{esc(pid)} {esc(names.get(pid, '')[:20])}</td><td>{money(v['rev']['post'])} / {money(v['rev']['base'])}</td>"
                             f"<td>{pct(v['rev']['chg'])}</td><td>{v['payers']['post']:.0f} / {v['payers']['base']:.1f}</td><td>{v['orders']['post']:.0f} / {v['orders']['base']:.1f}</td></tr>")
                h.append("</table>")
        elif pk:
            h.append("<h2>受影响礼包</h2><p class=muted>本轮未取到数</p>")
        if a.get("activities"):
            h.append("<h2>受影响活动（ods_user_activity_result 去重人数：活动结算/领奖口径，不等于打开人数）</h2>")
            am = m.get("actv", {})
            if am:
                h.append("<table><tr><th>活动</th><th>上线后</th><th>基线</th><th>变化</th></tr>")
                for x in a["activities"]:
                    v = am.get(x["id"])
                    if v:
                        note = "（上线后 0 人：多半已到期/切期，非异常判据）" if v["post"] == 0 and v["base"] > 0 else ""
                        h.append(f"<tr><td>{esc(x['id'])} {esc(x['name'])} <span class=muted>{esc(x.get('inner', '')[:40])}</span></td><td>{v['post']:.0f}</td><td>{v['base']:.1f}</td><td>{pct(v['chg'])}<span class=muted>{note}</span></td></tr>")
                h.append("</table><p class=muted>人数为 0 的活动可能是不产生结算记录的类型（如累充白名单只改礼包范围），没有对应参与表时以礼包数据为准。</p>")
            else:
                h.append("<p class=muted>本轮未取到数</p>")
        if "dlc_adoption" in m:
            ad = m["dlc_adoption"]
            got = sum(v for k, v in ad.items() if not k.startswith("_"))
            h.append("<h2>DLC 拉取（GameBoot_UpdateResManifestAfter.res_version）</h2><p" + (" class=bad" if got == 0 else "") + ">"
                     + "；".join(f"{esc(k)}：{v} 台设备" for k, v in ad.items())
                     + ("<br>上线后窗口内没有设备拉到本次 DLC 号——DLC 可能尚未对玩家放量（版本策略/GoldUS3 未切），玩家侧数据变化不能归因到本次 DLC。" if got == 0 else "")
                     + "</p>")
        if "bugs" in m:
            h.append("<h2>修复类：同模块 BUG 新增单（AI客服 / 客诉 CS / X3NEW）</h2><p class=muted>上线前 72h 计数按观察时长折算为期望值；上线后 ≥ 期望×2 且 ≥3 单标红。</p>"
                     "<table><tr><th>关键词</th><th>AI 后/期望</th><th>CS 后/期望</th><th>X3NEW 后/期望</th><th>合计 后/期望（前72h）</th><th>上线后样例</th></tr>")
            for r in m["bugs"]:
                cells = "".join(f"<td class={'bad' if r[s]['flag'] else ''}>{r[s]['post']} / {r[s]['expect']}</td>" for s in ("AI", "CS", "X3NEW"))
                tot = r["合计"]
                h.append(f"<tr><td>{esc(r['kw'])}</td>{cells}<td class={'bad' if tot['flag'] else ''}>{tot['post']} / {tot['expect']}（{tot['pre72']}）</td>"
                         f"<td class=muted>{'<br>'.join(esc(s['key'] + ' ' + s['summary']) for s in r.get('samples', [])[:4])}</td></tr>")
            h.append("</table>")
        if data.get("metric_errors"):
            h.append("<p class=bad>取数失败：" + esc("；".join(data["metric_errors"])) + "</p>")
    h.append("<h2>口径</h2><ul class=muted><li>礼包：v1090.ods_user_order pay_status=1，iap_id=Pack ID，收入 USD（usd 取 actual_charge，其余 pay_price），全服。</li>"
             "<li>基线：上线前同钟点起、同长度窗口（E≤24h 取前 3 天均值；24~48h 取 D-2 起；48~72h 取 D-3 起）。</li>"
             "<li>活动：ods_user_activity_result.attribute1 activityCfgID=ActvOnline ID 的去重 user_id。</li>"
             "<li>BUG：Jira AI/CS 限 component=X3，X3NEW 全量；关键词在 summary+description 中子串匹配。</li></ul></body></html>")
    return "".join(h)


def fmt(v, k):
    return money(v) if k == "rev" else f"{v:,.1f}".rstrip("0").rstrip(".")


def render_index(items, meta):
    h = [f"<!DOCTYPE html><html><head><meta charset=utf-8><title>X3 上线即监控</title><style>{CSS}</style></head><body>",
         "<h1>X3 上线即监控</h1>",
         f"<p class=muted>读 gold 热更 / DLC 发布记录自动建监控，每小时 :45 刷新 · 最近运行 {esc(meta['run_at'])}</p>",
         "<div class=box>记录来源本轮状态：<br>" + "<br>".join(f"{esc(k)}：{esc(v)}" for k, v in meta["sources"].items()) + "</div>",
         "<table><tr><th>上线时间</th><th>类型</th><th>事件</th><th>内容一句话</th><th>受影响对象</th><th>礼包收入 前后</th><th>付费人数 前后</th><th>BUG</th><th>进度</th></tr>"]
    for it in sorted(items, key=lambda x: x["time"], reverse=True):
        cls = "flag" if it.get("flags") else ""
        link = f"<a href='{esc(it['dir'])}/report.html'>{esc(it['id'])}</a>" if it.get("dir") else esc(it["id"])
        h.append(f"<tr class={cls}><td>{esc(it['time'][:16].replace('T', ' '))}</td><td>{esc(it['type'])}</td><td>{link}<br><span class=muted>{esc(it.get('status', ''))}</span></td>"
                 f"<td>{esc(it.get('summary', ''))}</td><td>{esc(it.get('objs', ''))}</td><td>{esc(it.get('rev', '—'))}</td><td>{esc(it.get('payers', '—'))}</td>"
                 f"<td>{esc(it.get('bug', '—'))}</td><td>{esc(it.get('progress', ''))}{'<br><b class=bad>' + esc('；'.join(it['flags'])) + '</b>' if it.get('flags') else ''}</td></tr>")
    h.append("</table><p class=muted>标红：受影响礼包收入或付费人数较上线前同时段跌 ≥30%，或同模块 BUG 单数翻倍（≥3 单）。</p></body></html>")
    return "".join(h)


def one_line(ev):
    c = re.sub(r"\s+", " ", ev.get("content") or "")
    return (c[:90] + "…") if len(c) > 90 else (c or "（无内容）")


# ============ 主流程 ============
def collect(args, state, now, since_dt):
    meta = {}
    hot_sheet, dlc_sheet = {}, []
    try:
        for k in range(2):
            try:
                hot_rows, dlc_rows, how = read_sheets()
                break
            except Exception as e:
                if k == 1 or "正在运行" in str(e):
                    raise
                log(f"WARN 读发布表第 1 次失败({type(e).__name__}: {str(e)[:80]})，10s 后重试")
                time.sleep(10)
        hot_sheet = hotfix_events_from_rows(hot_rows, "团队发布表")
        dlc_sheet = dlc_rows_parse(dlc_rows, now)
        state["sheet_cache"] = {"at": now.isoformat(timespec="seconds"), "hot": hot_rows[-400:], "dlc": dlc_rows[-200:]}
        meta["团队发布表"] = f"已读（{how}）：热更 {len(hot_rows) - 1} 行，DLC 页签 {len(dlc_rows)} 行"
    except Exception as e:
        c = state.get("sheet_cache")
        reason = f"{type(e).__name__}: {str(e)[:200]}"
        if c:
            hot_sheet = hotfix_events_from_rows(c["hot"], "团队发布表(缓存)")
            dlc_sheet = dlc_rows_parse(c["dlc"], now)
            meta["团队发布表"] = f"本轮读不到（{reason}），沿用 {c['at']} 的缓存"
        else:
            meta["团队发布表"] = f"读不到（{reason}），用证据目录 + GitLab 兜底"
        log("WARN 发布表: " + meta["团队发布表"])
    ev_local = hotfix_events_from_evidence()
    meta["本机证据目录"] = f"已读：gold 批次 {len(ev_local)} 个"
    # 合并热更：发布表为主，证据目录补空字段
    hot = {}
    for bid in set(hot_sheet) | set(ev_local):
        a, b = hot_sheet.get(bid), ev_local.get(bid)
        if a and b:
            for k, v in b.items():
                if k != "sources" and not a.get(k):
                    a[k] = v
            a["sources"] = a["sources"] + b["sources"]
            hot[bid] = a
        else:
            hot[bid] = a or b
    hot = {k: v for k, v in hot.items() if v.get("env") == "gold" and _iso(v["time"]) and _iso(v["time"]) >= since_dt}
    try:
        jobs = gitlab_dlc_jobs(since_dt, state.setdefault("gl_jobs", {}))
        meta["GitLab CI"] = f"已读：master DLC 发布 job {len(jobs)} 个（{', '.join(sorted({str(j.get('version')) for j in jobs}))}）"
    except Exception as e:
        jobs = [j for j in state.get("gl_jobs", {}).values()]
        meta["GitLab CI"] = f"读不到（{type(e).__name__}: {str(e)[:150]}），用缓存 {len(jobs)} 个 job"
        log("WARN GitLab: " + meta["GitLab CI"])
    dlc_all, _ = build_dlc_events(dlc_sheet, jobs, since_dt)
    dlc = [d for d in dlc_all if _iso(d["time"]) >= since_dt]
    events = list(hot.values()) + dlc
    return sorted(events, key=lambda e: e["time"]), meta


def ev_dir(ev):
    d = _iso(ev["time"])
    return f"{d:%Y-%m-%d}_{ev['id']}"


def process(ev, now, state, args):
    d0 = _iso(ev["time"])
    st = state.setdefault("events", {}).setdefault(ev["id"], {"first_seen": now.isoformat(timespec="seconds")})
    out_dir = OUT_ROOT / ev_dir(ev)
    data = {"event": ev, "generated_at": now.strftime("%Y-%m-%d %H:%M"), "metric_errors": []}
    if st.get("parse") and st.get("parse_head") == ev.get("head") and st.get("parse_base") == ev.get("base"):
        parse = st["parse"]
    else:
        parse = parse_event(ev)
        st.update({"parse": parse, "parse_head": ev.get("head"), "parse_base": ev.get("base")})
    data["parse"] = parse
    live = ev.get("status") in LIVE_STATUSES and ev.get("env") == "gold"
    wm = None if args.dry else data_watermark(now)
    E, post, bases = windows(d0, now, wm)
    final = wm is not None and wm >= d0 + timedelta(hours=WATCH_HOURS)
    data["watch"] = {"E": E, "final": final, "watermark": wm.strftime("%m-%d %H:%M") if wm else "",
                     "baseline_desc": "" if not bases else "、".join(f"{a:%m-%d %H:%M}~{b:%m-%d %H:%M}" for a, b in bases)
                     + f"（{'均值' if len(bases) > 1 else '单窗'}）；上线后窗 {post[0]:%m-%d %H:%M}~{post[1]:%m-%d %H:%M}"}
    m = {}
    if args.dry:
        return data, st
    if live and E >= 1:
        pk = [p["id"] for p in parse.get("packs", [])]
        try:
            m["total"] = total_metrics(post, bases)
        except Exception as e:
            data["metric_errors"].append(f"大盘: {e}")
        if pk:
            try:
                m["packs_agg"], m["packs_per"] = pack_metrics(pk, post, bases)
                m["packs_hourly"] = pack_hourly(pk, d0, post[1])
            except Exception as e:
                data["metric_errors"].append(f"礼包: {e}")
        ac = [a["id"] for a in parse.get("activities", [])]
        if ac:
            try:
                m["actv"] = actv_metrics(ac, post, bases)
            except Exception as e:
                data["metric_errors"].append(f"活动: {e}")
        if ev["type"] == "DLC":
            try:
                m["dlc_adoption"] = dlc_adoption(ev.get("versions", []), d0, post[1])
            except Exception as e:
                data["metric_errors"].append(f"DLC 拉取: {e}")
    # Jira 是实时的，不受数仓水位限制：按实际已过时长算
    Eb = min(float(WATCH_HOURS), (now - d0).total_seconds() / 3600)
    if live and not args.dry and parse.get("keywords") and Eb >= 0.5:
        try:
            pool = jira_pool(state["_pool_since"])
            m["bugs"] = bug_metrics(parse["keywords"], d0, Eb, pool)
            data["watch"]["bug_hours"] = round(Eb, 1)
        except Exception as e:
            data["metric_errors"].append(f"Jira: {e}")
    data["metrics"] = m
    data["jira_detail"] = st.get("jira_detail") or [jira_issue(k) for k in parse.get("jira", [])[:15]]
    st["jira_detail"] = data["jira_detail"]
    flags = []
    if E >= 2 and "packs_agg" in m:
        g = m["packs_agg"]
        for k, n in (("rev", "收入"), ("payers", "付费人数")):
            if g[k]["base"] > 0 and g[k]["chg"] is not None and g[k]["chg"] <= -DROP_TH:
                flags.append(f"受影响礼包{n}较上线前同时段 {pct(g[k]['chg'])}（{fmt(g[k]['post'], k)} vs {fmt(g[k]['base'], k)}）")
    for r in m.get("bugs", []):
        if r["合计"]["flag"]:
            flags.append(f"「{r['kw']}」BUG 新增 {r['合计']['post']} 单，期望 {r['合计']['expect']}（翻倍）")
    ad = m.get("dlc_adoption")
    if ad is not None and E >= 2 and sum(v for k, v in ad.items() if not k.startswith("_")) == 0:
        flags.append("DLC 发布后 %dh 无设备拉到本次 DLC 号（未放量？）" % E)
    if not live:
        flags_note = f"未监控：状态「{ev.get('status')}」/ 环境「{ev.get('env')}」"
        data["skip_note"] = flags_note
    data["flags"] = flags
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (out_dir / "report.html").write_text(render_event(ev, data), encoding="utf-8")
    g = m.get("packs_agg")
    bug_flag = [r["kw"] for r in m.get("bugs", []) if r["合计"]["flag"]]
    st.update({
        "final": final, "last_run": now.isoformat(timespec="seconds"), "dir": out_dir.name,
        "index": {"id": ev["id"], "type": ev["type"], "time": ev["time"], "status": ev.get("status"),
                  "dir": out_dir.name, "summary": one_line(ev),
                  "objs": f"活动{len(parse.get('activities', []))} · 礼包{len(parse.get('packs', []))} · 表{len(parse.get('tables', []))} · "
                          f"服务端{len(parse.get('server_modules', []))} · 客户端{len(parse.get('client_modules', []))} · Jira{len(parse.get('jira', []))}",
                  "rev": (f"{money(g['rev']['post'])} / {money(g['rev']['base'])}（{pct(g['rev']['chg'])}）" if g['rev']['base'] else f"{money(g['rev']['post'])}（上线前未开卖，无基线）") if g else "—",
                  "payers": f"{g['payers']['post']:.0f} / {g['payers']['base']:.0f}（{pct(g['payers']['chg'])}）" if g else "—",
                  "bug": ("翻倍：" + "、".join(bug_flag)) if bug_flag else (f"{len(m.get('bugs', []))} 个关键词无异常" if m.get("bugs") else "—"),
                  "progress": data.get("skip_note") or (f"{E}h/{WATCH_HOURS}h" + (" 封版" if final else "")),
                  "flags": flags}})
    return data, st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="跑一轮：拉记录→处理→出报告")
    ap.add_argument("--dry", action="store_true", help="只列事件与解析，不查数不写文件")
    ap.add_argument("--only", default="", help="只处理这些事件 id（逗号分隔，如 gold-1797833838,dlc-00288f709e1）")
    ap.add_argument("--since", default="", help='起始监控时间（北京），默认取状态文件里的 watch_since，首次为 ' + DEFAULT_SINCE)
    ap.add_argument("--force", action="store_true", help="已封版事件也重算")
    args = ap.parse_args()
    if not (args.once or args.dry):
        ap.error("需要 --once 或 --dry")
    load_env()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    if args.once and not args.dry:
        if LOCK_FILE.exists() and time.time() - LOCK_FILE.stat().st_mtime < 3000:
            log("上一轮还在跑（锁未过期），本轮跳过")
            return
        LOCK_FILE.write_text(str(os.getpid()))
    try:
        _run(args)
    except Exception:
        log("ERROR " + traceback.format_exc())
        raise
    finally:
        if args.once and not args.dry:
            LOCK_FILE.unlink(missing_ok=True)
            with LOG_FILE.open("a", encoding="utf-8") as f:
                f.write("\n".join(LOG_LINES) + "\n")


def _run(args):
    now = datetime.now()
    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {}
    if args.since:
        state["watch_since"] = args.since
    since_dt = datetime.strptime(state.setdefault("watch_since", DEFAULT_SINCE), "%Y-%m-%d %H:%M")
    events, meta = collect(args, state, now, since_dt)
    only = {x.strip() for x in args.only.split(",") if x.strip()}
    log(f"事件流 {len(events)} 个：" + "；".join(f"{e['id']}({e['type']},{e['time'][:16]},{e.get('status')})" for e in events))
    todo = []
    for ev in events:
        st = state.get("events", {}).get(ev["id"], {})
        if only and ev["id"] not in only:
            continue
        if st.get("final") and not args.force and not args.dry:
            continue
        todo.append(ev)
    if todo:
        state["_pool_since"] = min(_iso(e["time"]) for e in todo) - timedelta(hours=WATCH_HOURS)
    for ev in todo:
        log(f"处理 {ev['id']} …")
        try:
            data, st = process(ev, now, state, args)
            p = data["parse"]
            log(f"  解析：活动 {[a['id'] for a in p.get('activities', [])]}；礼包 {len(p.get('packs', []))} 个；"
                f"表 {[t['table'] for t in p.get('tables', [])]}；服务端 {p.get('server_modules')}；客户端 {[k for k, _ in p.get('client_modules', [])][:10]}；"
                f"Jira {p.get('jira')}；关键词 {p.get('keywords')}；错误 {p.get('errors')}")
            if not args.dry:
                log(f"  数据：{json.dumps({k: v for k, v in data['metrics'].items() if k in ('packs_agg', 'total', 'actv', 'dlc_adoption')}, ensure_ascii=False)[:600]}"
                    f"；异常 {data['flags']}；取数错误 {data['metric_errors']}")
        except Exception as e:
            log(f"  失败 {ev['id']}: {type(e).__name__}: {e}\n{traceback.format_exc()[-800:]}")
    if args.dry:
        return
    state.pop("_pool_since", None)
    items = [v["index"] for v in state.get("events", {}).values() if v.get("index")]
    meta_full = {"run_at": now.strftime("%Y-%m-%d %H:%M"), "sources": meta}
    (OUT_ROOT / "index.html").write_text(render_index(items, meta_full), encoding="utf-8")
    state["last_meta"] = meta_full
    # 别让缓存无限长
    gj = state.get("gl_jobs", {})
    if len(gj) > 400:
        state["gl_jobs"] = dict(sorted(gj.items(), key=lambda kv: int(kv[0]))[-300:])
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    os.replace(tmp, STATE_FILE)
    log(f"完成：index {OUT_ROOT / 'index.html'}；来源 {meta}")


if __name__ == "__main__":
    main()
