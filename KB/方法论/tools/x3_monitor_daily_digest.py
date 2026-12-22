# -*- coding: utf-8 -*-
r"""X3 线上监控日报 + 异常即时提醒（钉钉「AI通知」群）：每天 18:00 把登记表里所有在跑的监控汇成一条手机一屏看完的日报；--alert 每小时 :55 查一遍异常，有就立刻发「🔴 X3 监控异常」（同一异常 6 小时内只报一次，恢复了发「已恢复」，夜里 0~8 点攒着 8 点合并发，监控全挂例外）。只读各监控的落盘文件 + Datain 分时取数 + iGame 活动单列表，不改任何监控。
用法：
  python -X utf8 x3_monitor_daily_digest.py [--dry-run]            18:00 日报（计划任务 ClaudeX3MonitorDigest）
  python -X utf8 x3_monitor_daily_digest.py --alert [--dry-run]    异常提醒（计划任务 ClaudeX3MonitorAlert，每小时 :55）
  python -X utf8 x3_monitor_daily_digest.py --replay [天数]         用过去几天的数据回放异常规则，看会报几条（不发、不动状态）
数据源：登记表 KB\产出-数据分析\节日日报_实时\_monitor_registry.json（end_date 过了的自动跳过；新登记的监控至少会查「网页按时刷新」）。
输出：KB\产出-数据分析\节日日报_实时\_monitor_digest\<日期>.md（日报）、alert_<时刻>.md（提醒）、_run.log、_alert_state.json、_history.json。
发送：KB\方法论\tools\webhook_channel.py（只发本人自建「AI通知」群）。阈值都在文件顶部常量里。
"""
import argparse, glob, html as _html, io, json, os, re, ssl, subprocess, sys, time, traceback, urllib.request
import datetime as dt
from pathlib import Path

# ===================== 路径 =====================
KB = r"C:\ADHD_agent\KB"
OUT_DIR = os.path.join(KB, "产出-数据分析", "节日日报_实时")
REGISTRY = os.path.join(OUT_DIR, "_monitor_registry.json")
DIGEST_DIR = os.path.join(OUT_DIR, "_monitor_digest")
LOG = os.path.join(DIGEST_DIR, "_run.log")
ALERT_STATE = os.path.join(DIGEST_DIR, "_alert_state.json")
HISTORY = os.path.join(DIGEST_DIR, "_history.json")
WEBHOOK = os.path.join(KB, "方法论", "tools", "webhook_channel.py")
FESTMON_DIR = r"C:\ADHD_agent\skills\x3-festival-monitor"
PLANS_CACHE = os.path.join(KB, "产出-工具与可视化", "项目工作台", "cache.json")
IGAME_AUTH = Path.home() / ".igame-auth.json"

# ===================== 阈值（可调） =====================
ALERT_DEDUP_H = 6                 # 同一异常多少小时内只报一次
NIGHT_START, NIGHT_END = 0, 8     # 夜里只攒不发（监控全挂例外）
RECOVER_MIN_AGE_H = 1             # 异常至少挂了这么久，消失后才发「已恢复」（防抖）
# 收入/付费人数：最近 REV_WIN_H 个完整小时 vs 前 3 天同时段均值
REV_WIN_H = 3
REV_DROP = 0.50                   # 低于基线 50% 报骤降
REV_SURGE = 2.00                  # 高于基线 200% 报骤升（可能刷单/配置错）
REV_MIN_BASE = 1500               # 基线收入（美元/窗口）低于此不判（夜里量太小）
PAYER_MIN_BASE = 30               # 基线付费人数（按小时去重累加）低于此不判
SURGE_MUTE_AFTER_LAUNCH_H = 12    # 新活动/新周开场后多少小时内不报骤升（开场冲量是正常的）
# 模块突然 0 成交
MODZERO_MIN_PRIOR = 100           # 前 3 个完整日每天都 ≥ $100 才算「之前有量」
# UI plate（UITape）
UI_SPIKE_MULT = 2.0               # 死点率/卡顿率 ≥ 前 3 天的 2 倍
UI_MIN_ABS = 3.0                  # 且本身 ≥ 3%
UI_MIN_TAPS = 1000                # 死点率：当天点按 ≥ 1000 次才判
UI_MIN_ROWS = 300                 # 卡顿率：当天上报行 ≥ 300 才判
# BUG
HIGH_BUG_PRIORITIES = ("最高", "紧急", "高")
# iGame 对排期
IGAME_GRACE_H = 2                 # 排期当天开场后多少小时还没在线单才报「该开没开」
IGAME_STATUS_LIVE = {5, 7}        # 5=上线中 7=生效中
IGAME_STATUS_OK = {4, 5, 7}       # 4=已审核待生效
# 排期名 ↔ iGame 单名不一样时的别名（排期里的词 → iGame 单名里可能出现的词）
PLAN_ALIAS = {"普通大富翁": ["航海之路"], "打飞艇": ["截击", "打飞艇"], "猜酒杯": ["酒窖", "猜酒杯"],
              "异族大富翁": ["猎雪", "异族大富翁"], "返场阶梯": ["典藏"], "换装卡包礼包": ["换装"],
              "跨年折扣": ["折扣券"], "圣诞折扣": ["折扣券"], "转盘礼包": ["幸运转盘"], "鉴藏册": ["鉴藏册"]}
PLAN_STOP = {"圣诞", "礼包", "活动", "草稿", "版", "页签"}
PLAN_SKIP_KW = ("OAP", "网页", "远航赛")   # 不走 iGame 单的（TimeCycle 自动开 / 网页活动）

NOW = dt.datetime.now()


# ===================== 小工具 =====================
def log(msg):
    os.makedirs(DIGEST_DIR, exist_ok=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{dt.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}\n")


def jload(p, default=None):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def jsave(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)


def pdt(s):
    """宽松解析时间字符串（含 ISO / 带时区 / 'YYYY-MM-DD HH:MM'），返回本地 naive。"""
    if not s:
        return None
    s = str(s).strip()
    try:
        d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if d.tzinfo:
            d = d.astimezone(dt.timezone(dt.timedelta(hours=8))).replace(tzinfo=None)
        return d
    except Exception:
        pass
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s[:len(f) + 2].strip(), f)
        except Exception:
            continue
    return None


def age_h(t):
    return None if t is None else (NOW - t).total_seconds() / 3600


def fmt_age(h):
    if h is None:
        return "?"
    return f"{h * 60:.0f} 分钟" if h < 1 else (f"{h:.1f} 小时" if h < 48 else f"{h / 24:.1f} 天")


def money(v):
    v = float(v or 0)
    return f"${v / 1000:,.1f}k" if abs(v) >= 10000 else f"${v:,.0f}"


def pct(a, b):
    if not b:
        return "—"
    return f"{(a / b - 1) * 100:+.0f}%"


def hint_limit(hint, default=None):
    m = re.search(r"超\s*([\d.]+)\s*小时", hint or "")
    return float(m.group(1)) if m else default


def tasks_info(names):
    """一次 PowerShell 读多个计划任务：state / last / rc / next。"""
    names = [n for n in names if n and re.fullmatch(r"[A-Za-z0-9_\-]+", n)]
    if not names:
        return {}
    ps = ("$o=@(); foreach($n in @(" + ",".join(f"'{n}'" for n in names) + ")){ $t=Get-ScheduledTask -TaskName $n -ErrorAction SilentlyContinue;"
          " if($t){$i=$t|Get-ScheduledTaskInfo; $o+=('{0}|{1}|{2}|{3}|{4}' -f $n,$t.State,$i.LastRunTime.ToString('yyyy-MM-dd HH:mm'),$i.LastTaskResult,$i.NextRunTime.ToString('yyyy-MM-dd HH:mm'))}"
          " else {$o+=('{0}|缺失|||' -f $n)} }; $o -join \"`n\"")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=90, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    except Exception as e:
        log(f"读计划任务失败 {e}")
        return {}
    out = {}
    for line in r.strip().splitlines():
        p = line.strip().split("|")
        if len(p) == 5:
            out[p[0]] = {"state": p[1], "last": p[2], "rc": p[3], "next": p[4]}
    return out


def task_problem(info):
    if not info:
        return None
    if info["state"] == "缺失":
        return "计划任务不存在"
    if info["state"] == "Disabled":
        return "计划任务被停用"
    if info["rc"] not in ("0", "267009", "267011", "267008", ""):
        return f"计划任务上次退出码 {info['rc']}（脚本可能报错）"
    return None


# 异常 key 前缀 → 检查组（某组这轮没跑成时，它名下的异常不算「已恢复」）
_GRP = {"rev_drop": "rev", "rev_surge": "rev", "payers_drop": "rev", "payers_surge": "rev", "modzero": "modzero",
        "ui_dead": "ui", "ui_hitch": "ui", "bug": "bugs", "unmapped": "health", "health_stale": "health", "health": "health",
        "stale": "stale", "task": "task", "igame_early": "igame", "igame_missing": "igame", "flag": "flags", "zero": "people",
        "notok": "status", "dup": "status", "logerr": "status"}


def grp_of(key):
    return _GRP.get(key.split(":")[0], "other")


# ===================== 监控项 =====================
class Item:
    """一个监控的读数结果。lines=日报里的 1~3 行；alerts=(key, 什么异常, 你要做, 可恢复)；todo=日报末尾「你要做」。"""

    def __init__(self, reg):
        self.reg = reg
        self.name = reg.get("name", "?")
        sh = re.sub(r"监控(（.*）)?$", "", self.name)
        sh = re.sub(r"节日$", "", sh)
        self.short = self.name if (len(sh) < 2 or sh.endswith("即")) else sh
        self.page = reg.get("page")
        self.limit_h = hint_limit(reg.get("health_hint"))
        self.updated = None
        self.lines, self.alerts, self.todo, self.missing = [], [], [], []
        self.read_ok = True        # 数据读到了没有
        self.stale = False
        self.mname = self.short if self.short.endswith("监控") else self.short + "监控"
        self.red = False
        self.groups_ok = set()     # 本轮成功跑完的检查组（恢复判定只看跑完的组）

    def alert(self, key, what, todo="先不用动", recover=True, red=True, subj=""):
        self.alerts.append({"key": f"{self.short}|{key}", "what": what, "todo": todo, "recover": recover, "mon": self.short,
                            "grp": grp_of(key), "subj": subj})
        if red:
            self.red = True

    def freshness(self, t, src="数据"):
        self.updated = t
        a = age_h(t)
        if t is None:
            self.stale = True
            self.alert("stale", f"{self.mname}{src}读不到更新时间", f"看一下计划任务 {self.reg.get('task')} 和日志")
            return
        if self.limit_h and a > self.limit_h:
            self.stale = True
            self.alert("stale", f"{self.mname}已 {fmt_age(a)}没更新（应 {self.limit_h:g} 小时内）",
                       f"看计划任务 {self.reg.get('task')} 是否卡住/报错")
        self.groups_ok.add("stale")


# ---------- 圣诞（节日日报）----------
def _xmas_module(script):
    sys.path.insert(0, FESTMON_DIR)
    import importlib
    return importlib.import_module(script)


def _html_consts(path, names):
    try:
        h = io.open(path, encoding="utf-8").read()
    except Exception:
        return {}
    out = {}
    for n in names:
        m = re.search(r"^const " + n + r" = (.*);\s*$", h, re.M)
        if m:
            try:
                out[n] = json.loads(m.group(1))
            except Exception:
                pass
    return out


def load_fest_summary(page):
    """优先读节日脚本落的 _summary.json；没有/过旧就从网页里内嵌的 JSON 解析。"""
    sp = page.replace("_latest.html", "_summary.json")
    pm = os.path.getmtime(page) if os.path.exists(page) else 0
    s = jload(sp)
    if s and os.path.getmtime(sp) >= pm - 1800:
        s["_src"] = "summary"
        return s
    c = _html_consts(page, ["allDays", "hourly", "baseline", "compare"])
    if "allDays" not in c:
        return None
    cum = (c.get("compare") or {}).get("cumulative") or {}
    hr = c.get("hourly") or {}
    return {"all_days": c["allDays"], "baseline": c.get("baseline"),
            "hourly_total": ((hr.get("cur") or {}).get("全部") or {}).get("total"),
            "cum": {"win": cum.get("win"), "cur": cum.get("summer"), "bench": cum.get("valentine")},
            "bench_name": (c.get("compare") or {}).get("val_name", "上个节日"), "_src": "html"}


def hourly_orders(M, days_back=4, end=None):
    """节日服段分时：{'YYYY-MM-DD HH': (rev, payers)}，以及最后一个完整小时的结束时刻。payers=每小时去重人数。"""
    end = end or NOW
    a = (end - dt.timedelta(days=days_back, hours=REV_WIN_H + 1)).strftime("%Y-%m-%d %H:00:00")
    b = end.strftime("%Y-%m-%d %H:%M:%S")
    sql = (f"SELECT date_format(date_trunc('hour', o.created_at), '%Y-%m-%d %H') h, count(distinct o.user_id) payers, "
           f"round(sum({M.REV_EXPR}),2) rev, minute(max(o.created_at)) mm FROM v1090.ods_user_order o "
           f"WHERE o.pay_status=1 AND {M.ts_where(a, b)} {M.SERVER_FILTER} GROUP BY 1 ORDER BY 1")
    rows = M.query(sql, limit=24 * (days_back + 2) + 10)
    H = {r["h"]: (float(r["rev"] or 0), int(r["payers"] or 0)) for r in rows}
    if not rows:
        return H, None
    last = rows[-1]
    lh = dt.datetime.strptime(last["h"], "%Y-%m-%d %H")
    done_end = lh + dt.timedelta(hours=1) if int(last["mm"] or 0) >= 55 else lh   # 最后一小时没满就不算
    return H, done_end


def span_payers(M, spans):
    """多个时间段各自的去重付费人数与收入（日报「今天 vs 昨天同时段」用）。spans=[(label,a,b)]"""
    case = " ".join(f"WHEN o.created_at >= TIMESTAMP '{a}' AND o.created_at < TIMESTAMP '{b}' THEN '{lab}'" for lab, a, b in spans)
    lo = min(a for _, a, _ in spans)
    hi = max(b for _, _, b in spans)
    sql = (f"SELECT CASE {case} END k, count(distinct o.user_id) payers, round(sum({M.REV_EXPR}),2) rev "
           f"FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {M.ts_where(lo, hi)} {M.SERVER_FILTER} GROUP BY 1")
    return {r["k"]: (float(r["rev"] or 0), int(r["payers"] or 0)) for r in M.query(sql) if r.get("k")}


def win_sum(H, end, hours):
    rv = py = 0
    for i in range(1, hours + 1):
        k = (end - dt.timedelta(hours=i)).strftime("%Y-%m-%d %H")
        if k not in H:
            return None
        rv += H[k][0]
        py += H[k][1]
    return rv, py


def launch_times(M, plans):
    ts = [pdt(M.LAUNCH_TS)] + [pdt(e[0]) for e in getattr(M, "LAUNCH_EVENTS", [])]
    for _, (s, _) in plans.items():
        ts.append(dt.datetime.combine(s, dt.time(8)))
    return [t for t in ts if t]


def rev_rules(H, end, launches):
    """收入/付费人数 vs 前 3 天同时段。返回 [(key, what, todo)]。"""
    out = []
    cur = win_sum(H, end, REV_WIN_H)
    bases = [win_sum(H, end - dt.timedelta(days=k), REV_WIN_H) for k in (1, 2, 3)]
    if not cur or not all(bases):
        return out
    br = sum(b[0] for b in bases) / 3
    bp = sum(b[1] for b in bases) / 3
    w0 = end - dt.timedelta(hours=REV_WIN_H)
    span = f"{w0:%H}:00~{end:%H}:00"
    muted = any(t <= end and (w0 - t).total_seconds() / 3600 < SURGE_MUTE_AFTER_LAUNCH_H for t in launches)
    for kind, c, b, mn, unit in (("rev", cur[0], br, REV_MIN_BASE, "收入"), ("payers", cur[1], bp, PAYER_MIN_BASE, "付费人数")):
        if b < mn:
            continue
        r = c / b
        cs = money(c) if kind == "rev" else f"{c:,} 人"
        bs = money(b) if kind == "rev" else f"{b:,.0f} 人"
        if r < REV_DROP:
            out.append((f"{kind}_drop", f"节日服段 {span} {unit} {cs}，只有前 3 天同时段（{bs}）的 {r * 100:.0f}%",
                        "看是不是支付/登录出问题，或有活动提前关了"))
        elif r > REV_SURGE and not muted:
            out.append((f"{kind}_surge", f"节日服段 {span} {unit} {cs}，是前 3 天同时段（{bs}）的 {r * 100:.0f}%",
                        "看是不是有礼包配错价/奖励配多了被刷"))
    return out


def modzero_rules(days, plans, launches):
    """某模块前 3 个完整日都有量，最近一个完整日 0 成交（避开活动到期/切期那天）。"""
    out = []
    if len(days) < 4:
        return out
    y = days[-1]
    yd = dt.datetime.strptime(y["date"], "%Y-%m-%d").date()
    switch = {t.date() for t in launches}
    for _, (s, e) in plans.items():
        switch |= {s, e, e + dt.timedelta(days=1)}
    if yd in switch:
        return out
    prev = days[-4:-1]
    for m, v in y["modules"].items():
        ps = [p["modules"].get(m, 0) for p in prev]
        if min(ps) >= MODZERO_MIN_PRIOR and v == 0:
            out.append((f"modzero:{m}:{y['date']}", f"「{m}」{y['date'][5:]} 全天 0 成交，前 3 天每天 {'/'.join(money(x) for x in ps)}",
                        "看这个活动是不是提前关了、礼包是不是下架/售罄"))
    return out


def ui_daily(cache, wins_name):
    days = sorted(cache.get("days", {}))
    agg = {}
    for d in days:
        for r in cache["days"][d].get("qa", []):
            if r.get("rv") != "*" or r.get("win") == "__ALL_OTHER__":
                continue
            a = agg.setdefault((d, r["win"]), dict(taps=0, dead_taps=0, win_rows=0, hitch_rows=0))
            for k in a:
                a[k] += int(r.get(k) or 0)
    comp = [d for d in days if cache["days"][d].get("complete")]
    return days, comp, agg


def _rate(a, n, d):
    return 100.0 * a[n] / a[d] if a and a.get(d) else None


def ui_rules(cache, names, upto=None):
    days, comp, agg = ui_daily(cache, names)
    if upto:
        comp = [d for d in comp if d <= upto]
    out = []
    if len(comp) < 4:
        return out
    d = comp[-1]
    prev = comp[-4:-1]
    for w in sorted({w for _, w in agg}):
        cur = agg.get((d, w))
        if not cur:
            continue
        pa = dict(taps=0, dead_taps=0, win_rows=0, hitch_rows=0)
        for p in prev:
            for k in pa:
                pa[k] += (agg.get((p, w)) or {}).get(k, 0)
        vis = names.get(w, w)
        cd, pd = _rate(cur, "dead_taps", "taps"), _rate(pa, "dead_taps", "taps")
        if cur["taps"] >= UI_MIN_TAPS and pd and cd >= UI_SPIKE_MULT * pd and cd >= UI_MIN_ABS:
            out.append((f"ui_dead:{w}:{d}", f"「{vis}」{d[5:]} 死点率 {cd:.1f}%（{cur['taps']:,} 次点按），前 3 天 {pd:.1f}%，翻了 {cd / pd:.1f} 倍",
                        "开网页 UI plate 看热点格子，多半是按钮/遮罩没响应"))
        ch, ph = _rate(cur, "hitch_rows", "win_rows"), _rate(pa, "hitch_rows", "win_rows")
        if cur["win_rows"] >= UI_MIN_ROWS and ph and ch >= UI_SPIKE_MULT * ph and ch >= UI_MIN_ABS:
            out.append((f"ui_hitch:{w}:{d}", f"「{vis}」{d[5:]} 卡顿率 {ch:.1f}%（{cur['win_rows']:,} 次打开），前 3 天 {ph:.1f}%",
                        "看当天有没有热更/DLC 动到这个界面"))
    return out


def ui_top(cache, names):
    days, comp, agg = ui_daily(cache, names)
    if not comp:
        return None
    d = comp[-1]
    best = None
    for (dd, w), a in agg.items():
        if dd != d or a["taps"] < UI_MIN_TAPS:
            continue
        r = _rate(a, "dead_taps", "taps")
        if best is None or r > best[0]:
            best = (r, w, a["taps"])
    if not best:
        return None
    prev = comp[-4:-1]
    pa = dict(taps=0, dead_taps=0)
    for p in prev:
        a = agg.get((p, best[1])) or {}
        pa["taps"] += a.get("taps", 0)
        pa["dead_taps"] += a.get("dead_taps", 0)
    pr = _rate(pa, "dead_taps", "taps")
    return d, names.get(best[1], best[1]), best[0], best[2], pr


def read_plans(festival):
    c = jload(PLANS_CACHE, {}) or {}
    out = {}
    for k, v in (c.get("plans") or {}).items():
        if festival not in k and "圣夜" not in k:
            continue
        m = re.match(r"(\d{4}-\d{2}-\d{2})\s*~\s*(\d{4}-\d{2}-\d{2})", str(v))
        if not m:
            continue
        out[k.split(" / ", 1)[-1]] = (dt.datetime.strptime(m.group(1), "%Y-%m-%d").date(), dt.datetime.strptime(m.group(2), "%Y-%m-%d").date())
    return out


def check_fest(item, reg, M, mode):
    page = reg["page"]
    health = jload(os.path.join(OUT_DIR, "_monitor_health.json"), {}) or {}
    t = dt.datetime.fromtimestamp(os.path.getmtime(page)) if os.path.exists(page) else None
    item.freshness(t, "网页")
    hc = pdt(health.get("checked_at"))
    if hc and age_h(hc) > 3:
        item.alert("health_stale", f"圣诞健康检查已 {fmt_age(age_h(hc))}没跑", "看计划任务 ClaudeFestmonHealth")
    for iss in health.get("issues") or []:
        if "礼包没归到模块" in iss:
            n = (health.get("packs") or {}).get("unmapped", 0)
            lst = "、".join(f"{p}{('·' + nm) if nm else ''}" for p, nm in ((health.get("packs") or {}).get("unmapped_list") or [])[:4])
            item.alert("unmapped", f"圣诞白名单有 {n} 个新礼包没归模块（{lst}），收入会掉进「其他节日礼包」",
                       f"给这 {n} 个礼包归模块（圣诞补丁 XM_OVERRIDE 加映射后重跑补丁）")
        elif "网页" in iss and "没更新" in iss:
            pass   # 上面 freshness 已报
        else:
            item.alert("health:" + iss[:20], f"圣诞健康检查：{iss}", "看 _monitor_health.json")
    item.groups_ok.add("health")

    s = load_fest_summary(page)
    if not s:
        item.read_ok = False
        item.missing.append("圣诞网页数据")
        item.lines.append("数据读不到（网页里没解析出每日数据）")
        return
    days = s["all_days"]
    plans = read_plans(M.FESTIVAL_NAME)
    launches = launch_times(M, plans)
    today_utc = (NOW - dt.timedelta(hours=8)).strftime("%Y-%m-%d")
    full = [d for d in days if d["date"] < today_utc]

    # 收入/付费分时（Datain）
    H, end = {}, None
    try:
        H, end = hourly_orders(M)
        if end:
            for k, what, todo in rev_rules(H, end, launches):
                item.alert(k, what, todo)
            item.groups_ok.add("rev")
    except Exception as e:
        item.missing.append("分时收入（Datain）")
        log(f"圣诞分时取数失败 {type(e).__name__}: {e}")
    for k, what, todo in modzero_rules(full, plans, launches):
        item.alert(k, what, todo, recover=False)
    item.groups_ok.add("modzero")
    # UI plate
    names = {p[0]: p[1] for p in getattr(M, "UITAPE_PLATES", [])}
    cache = jload(os.path.join(FESTMON_DIR, f"_uitape_plate_cache_{M.FESTIVAL_NAME}.json"))
    if cache:
        for k, what, todo in ui_rules(cache, names):
            item.alert(k, what, todo, recover=False)
        item.groups_ok.add("ui")
    else:
        item.missing.append("UI plate 缓存")
    # 新增高优先级 BUG（X3NEW）
    bc = jload(os.path.join(FESTMON_DIR, f"_xmas_bug_cache.json")) if M.FESTIVAL_NAME == "圣诞" else None
    item._high_bugs = []
    if bc:
        for x in (bc.get("rows") or {}).get("X3NEW", []):
            f = x.get("fields") or {}
            if (f.get("priority") or {}).get("name") in HIGH_BUG_PRIORITIES and "完成" not in ((f.get("status") or {}).get("name") or ""):
                item._high_bugs.append((x["key"], pdt(f.get("created")), f.get("summary", "")))
        item.groups_ok.add("bugs")

    if mode != "digest":
        return
    # ---- 日报行 ----
    tday = days[-1] if days and days[-1]["date"] == today_utc else None
    l1 = ""
    try:
        if end:
            t0 = dt.datetime.combine(NOW.date() if NOW.hour >= 8 else NOW.date() - dt.timedelta(days=1), dt.time(8))
            if end > t0:
                sp = span_payers(M, [("今天", f"{t0:%Y-%m-%d %H:%M:%S}", f"{end:%Y-%m-%d %H:%M:%S}"),
                                     ("昨天", f"{t0 - dt.timedelta(days=1):%Y-%m-%d %H:%M:%S}", f"{end - dt.timedelta(days=1):%Y-%m-%d %H:%M:%S}")])
                a, b = sp.get("今天", (0, 0)), sp.get("昨天", (0, 0))
                l1 = (f"今天 08~{end:%H}点 总收入 {money(a[0])}（较昨天同时段 {pct(a[0], b[0])}），"
                      f"付费 {a[1]:,} 人（{pct(a[1], b[1])}）")
    except Exception as e:
        log(f"圣诞今日对比取数失败 {e}")
    if not l1 and tday:
        l1 = f"今天截至网页数据 总收入 {money(tday['total'])}，付费 {tday['payers']:,} 人（分时对比读不到）"
    if tday:
        top = sorted(tday["modules"].items(), key=lambda x: -x[1])[:2]
        l1 += f"；节日礼包 {money(tday['festival'])}，最多：" + "、".join(f"{m} {money(v)}" for m, v in top if v > 0)
    if l1:
        item.lines.append(l1)
    cum = s.get("cum") or {}
    if cum.get("cur") and cum.get("bench"):
        c, b = cum["cur"], cum["bench"]
        item.lines.append(f"累计节日收入 {money(c['festival'])}，{s.get('bench_name', '上个节日')}同期 {money(b['festival'])}（{pct(c['festival'], b['festival'])}）；"
                          f"节日付费 {c['fest_payers']:,} 人 vs {b['fest_payers']:,} 人")
    if cache:
        ut = ui_top(cache, names)
        if ut:
            d, vis, r, taps, pr = ut
            item.lines.append(f"UI 死点率最高：{vis} {r:.1f}%（{d[5:]}，{taps:,} 次点按；前 3 天 {pr:.1f}%）" if pr is not None
                              else f"UI 死点率最高：{vis} {r:.1f}%（{d[5:]}，{taps:,} 次点按）")
    nb = [(k, sm) for k, tt, sm in item._high_bugs if tt and age_h(tt) <= 24]
    if nb:
        item.lines.append(f"近 24 小时新增高优先级 BUG {len(nb)} 个：" + "；".join(f"{k} {re.sub(r'【[^】]*】', '', sm)[:22]}" for k, sm in nb[:2]))
    item._iga_plans = plans


# ---------- iGame 实际单 vs 排期 ----------
def igame_rows():
    auth = json.loads(IGAME_AUTH.read_text(encoding="utf-8"))
    UI = "https://igame.tap4fun.com"
    H = {"accept": "*/*", "authorization": "Bearer " + auth["token"], "clientid": auth.get("clientId") or auth.get("clientid"),
         "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"), "origin": UI, "referer": UI + "/"}
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    rows = []
    for pi in range(1, 11):
        req = urllib.request.Request("https://webgw-cn.tap4fun.com/ark/activity/list?pageIndex=%d&pageSize=300" % pi, headers=H)
        j = json.loads(urllib.request.urlopen(req, timeout=60, context=ctx).read().decode("utf-8", "replace"))
        d = j.get("data") if isinstance(j, dict) else j
        if not d:
            if pi == 1:
                raise RuntimeError("iGame 返回空（可能登录过期）")
            break
        rows += d
    return rows


def _bj(ms):
    return (dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc) + dt.timedelta(hours=8)).replace(tzinfo=None) if ms else None


def _norm(s):
    return re.sub(r"\s+", "", s or "")


def _rounds(s):
    s = _norm(s)
    r = set()
    for m in re.finditer(r"第(\d+)轮", s):
        r.add("R" + m.group(1))
    for m in re.finditer(r"(?<![A-Za-z])([RPS])(\d)(?!\d)", s):
        r.add(("R" if m.group(1) == "R" else m.group(1)) + m.group(2))
    return r


def _plan_tokens(name):
    core = re.sub(r"[（(][^）)]*[）)]", "", name)
    core = re.sub(r"第\s*\d+\s*轮", "", core)
    core = re.sub(r"(?<![A-Za-z])[RPS]\d(?!\d)", "", core)
    toks = [t for t in re.split(r"[·+/、\s]+", core) if len(t) >= 2 and t not in PLAN_STOP]
    out = set()
    for t in toks:
        out.add(t)
        for k, al in PLAN_ALIAS.items():
            if k in t:
                out.update(al)
    return out


def igame_check(plans, festival):
    """返回 (问题列表[(key, what, todo)], 说明)；读不到抛异常。"""
    rows = igame_rows()
    acts = []
    for r in rows:
        n = r.get("name") or ""
        if festival not in n:
            continue
        st = r.get("startTime") or 0
        et = r.get("endTime") or 0
        acts.append({"id": r.get("id"), "name": n, "status": int(r.get("status") or 0),
                     "st": _bj(st), "et": _bj(et)})
    out = []
    today = NOW.date()
    for pname, (ps, pe) in plans.items():
        if any(k in pname for k in PLAN_SKIP_KW):
            continue
        toks, rnd = _plan_tokens(pname), _rounds(pname)
        if not toks:
            continue
        def hit(a):
            nm = _norm(a["name"])
            if not any(t in nm for t in toks):
                return False
            return not rnd or rnd <= _rounds(a["name"])
        ms = [a for a in acts if hit(a)]
        live = [a for a in ms if a["status"] in IGAME_STATUS_LIVE and a["st"] and a["st"] <= NOW and (not a["et"] or a["et"] >= NOW)]
        # ① 排期还没到，iGame 已经开了
        early = [a for a in live if ps > today and a["st"].date() < ps]
        if early:
            a = early[0]
            ids = "/".join(str(x["id"]) for x in early)
            out.append((f"igame_early:{pname}", f"「{pname}」排期写 {ps:%m-%d} 开，iGame 实际 {a['st']:%m-%d %H:%M} 已上线（单 {ids}）",
                        "改项目工作台排期（或 iGame 撤单）"))
        # ② 排期今天该在线，iGame 没有在线/待生效单
        if ps <= today <= pe and NOW >= dt.datetime.combine(ps, dt.time(8)) + dt.timedelta(hours=IGAME_GRACE_H):
            ok = [a for a in ms if a["status"] in IGAME_STATUS_OK and a["st"] and a["st"] <= NOW and (not a["et"] or a["et"] >= NOW)]
            if not ok:
                gone = sorted((a for a in ms if a["status"] in IGAME_STATUS_OK and a["et"] and a["et"] < NOW), key=lambda a: a["et"])
                if gone:
                    why = f"只有单 {gone[-1]['id']}（{gone[-1]['et']:%m-%d %H:%M} 已到期），后面的单没提"
                elif any(a["status"] == 19 for a in ms):
                    why = "只找到已撤回的单"
                else:
                    why = "没找到对应单" if not ms else "对应单都不在线"
                out.append((f"igame_missing:{pname}", f"「{pname}」排期 {ps:%m-%d}~{pe:%m-%d} 今天该在线，iGame {why}",
                            "去 iGame 补单，或改排期"))
    return out, f"iGame 圣诞单 {len(acts)} 张，对排期 {len(plans)} 项"


# ---------- 远航赛 ----------
def check_regatta(item, reg, mode):
    d = os.path.dirname(reg["page"])
    st = jload(os.path.join(d, "status.json"))
    if not st:
        item.read_ok = False
        item.missing.append("远航赛 status.json")
        item.freshness(dt.datetime.fromtimestamp(os.path.getmtime(reg["page"])) if os.path.exists(reg["page"]) else None, "网页")
        item.lines.append("status.json 读不到")
        return
    item.freshness(pdt(st.get("collected_at")))
    if st.get("ok") is False:
        item.alert("notok", f"远航赛监控上次取数失败：{str(st.get('error') or st.get('checks') or '')[:60]}", "看 monitor.log")
    try:
        tail = io.open(os.path.join(d, "monitor.log"), encoding="utf-8", errors="replace").read()[-6000:].splitlines()
        lastpub = max((i for i, l in enumerate(tail) if "Published" in l), default=-1)
        errs = [l for l in tail[lastpub + 1:] if " ERROR " in l or "Traceback" in l]
        if errs:
            item.alert("logerr", f"远航赛监控日志有报错：{errs[-1][-80:]}", "看 monitor.log")
    except Exception:
        pass
    item.groups_ok.add("status")
    per = jload(os.path.join(st.get("period_dir") or "", "period.json"), {}) or {}
    pend = pdt(per.get("period_end"))
    nxt = pdt(per.get("next_period_start"))
    rs = pdt(per.get("rollout_start"))
    ended = pend and NOW >= pend
    md = ""
    try:
        md = io.open(os.path.join(st.get("period_dir"), "01_付费监控.md"), encoding="utf-8").read()
    except Exception:
        item.missing.append("远航赛付费摘要")
    m = re.search(r"本期累计[^：]*：\*\*(\d+)名买家\s*/\s*(\d+)单\s*/\s*\$([\d,\.]+)\*\*", md)
    label = st.get("period") or per.get("label") or "本期"
    if m:
        buy = f"累计 {m.group(1)} 人买、{money(float(m.group(3).replace(',', '')))}"
    else:
        buy = "累计付费读不到"
    if ended:
        item.lines.append(f"{label}已结束，{buy}；下期 {nxt:%m-%d %H:%M} 开，期间数据停在期末属正常" if nxt else f"{label}已结束，{buy}")
    else:
        item.lines.append(f"{label}进行中，{buy}")
        # 活动人数 -100%：进行中且最近完整日任务完成数为 0、前一天有量
        try:
            snap = jload(os.path.join(st.get("snapshot"), "state.json"), {}) or {}
            per_day = {}
            for r in (snap.get("daily") or {}).get("task_daily", []):
                per_day[r["day"]] = per_day.get(r["day"], 0) + int(r.get("completions") or 0)
            ds = sorted(x for x in per_day if rs and x >= f"{rs:%Y-%m-%d}" and x < f"{NOW:%Y-%m-%d}")
            if len(ds) >= 2 and per_day[ds[-1]] == 0 and per_day[ds[-2]] > 0:
                item.alert("zero", f"远航赛 {ds[-1][5:]} 任务完成数 0（前一天 {per_day[ds[-2]]:,}）", "看活动是不是被关了/服务端报错")
            item.groups_ok.add("people")
        except Exception as e:
            log(f"远航赛人数检查失败 {e}")
    m2 = re.search(r"最新完整日(\S+)全游戏ARPU \$([\d\.]+)，基线 \$([\d\.]+)，变化 ([+\-\d\.]+%)", md)
    if m2:
        item.lines.append(f"101 服全游戏 ARPU {m2.group(1)[5:]} ${m2.group(2)}，比开赛前基线 {m2.group(4)}")


# ---------- 前期服钓鱼 ----------
def check_fishing(item, reg, mode, hist):
    st = jload(os.path.join(OUT_DIR, "_early_fishing_status.json"))
    if not st:
        item.read_ok = False
        item.missing.append("钓鱼 status")
        item.freshness(None)
        item.lines.append("状态文件读不到")
        return
    item.freshness(pdt(st.get("checked_at")))
    if st.get("ok") is False:
        item.alert("notok", f"钓鱼监控上次取数失败：{str(st.get('error') or '')[:60]}", "看 %USERPROFILE%\\_x3_early_fishing_log.txt")
    if int(st.get("dup_orders") or 0) > 0:
        item.alert("dup", f"钓鱼礼包出现 {st['dup_orders']} 笔重复订单", "看网页订单明细，可能是补单/刷单")
    item.groups_ok.add("status")
    prev = (hist.get("fishing") or {})
    rev, buyers = float(st.get("rev") or 0), int(st.get("buyers") or 0)
    if prev.get("checked_at") and prev.get("checked_at") != st.get("checked_at"):
        chg = f"（较上次日报 +{money(rev - prev.get('rev', 0))}、+{buyers - prev.get('buyers', 0)} 人）"
    else:
        chg = "（首次记录，明天起比较）" if not prev else "（数据没刷新，和上次一样）"
    item.lines.append(f"{st.get('servers')} 个服在跑（{st.get('running')} 个进行中、{st.get('done')} 个已结束），"
                      f"钓鱼礼包累计 {money(rev)}、{buyers} 人买{chg}")
    item._hist = {"checked_at": st.get("checked_at"), "rev": rev, "buyers": buyers}
    # 活动人数 -100%：进行中的服，最近一个完整天钓鱼人数 0、前一天有人
    try:
        snaps = sorted(glob.glob(os.path.join(OUT_DIR, "_early_fishing_snapshots", "*.json")))
        sn = jload(snaps[-1]) if snaps else None
        if sn:
            cut = pdt(sn.get("cutoff"))
            run = [i["server"] for i in sn.get("instances", []) if pdt(i["st"]) <= cut <= pdt(i["et"])]
            fd = {}
            for r in (sn.get("data") or {}).get("fish_day", []):
                fd[(r["server_id"], int(r["d"]))] = int(r.get("fishers") or 0)
            for s in run:
                inst = next(i for i in sn["instances"] if i["server"] == s)
                dcur = int((cut - pdt(inst["st"])).total_seconds() // 86400) + 1   # 第几天（1 起）
                last_full = dcur - 1
                if last_full >= 2 and fd.get((s, last_full), 0) == 0 and fd.get((s, last_full - 1), 0) > 0:
                    item.alert(f"zero:{s}", f"钓鱼 {s} 服第 {last_full} 天钓鱼人数 0（前一天 {fd[(s, last_full - 1)]} 人）",
                               "看这个服的活动是不是被关了")
            item.groups_ok.add("people")
    except Exception as e:
        log(f"钓鱼人数检查失败 {e}")


# ---------- 上线即监控 ----------
def check_release(item, reg, mode):
    d = os.path.dirname(reg["page"])
    st = jload(os.path.join(d, "_state.json"))
    if not st:
        item.read_ok = False
        item.missing.append("上线即监控 _state.json")
        item.freshness(None)
        item.lines.append("_state.json 读不到")
        return
    item.freshness(pdt((st.get("last_meta") or {}).get("run_at")))
    evs = [(k, v.get("index") or {}) for k, v in (st.get("events") or {}).items()]
    recent, flagged, unconfirmed = [], [], []
    for k, ix in evs:
        t = pdt(ix.get("time"))
        if t and age_h(t) <= 24:
            recent.append((t, k, ix))
        if ix.get("flags") and not (st["events"][k].get("final")):
            flagged.append((k, ix))
        if ix.get("status") == "未确认上线" and t and age_h(t) <= 72:
            unconfirmed.append((k, ix))
    for k, ix in flagged:
        for i, fl in enumerate(ix["flags"][:3]):
            item.alert(f"flag:{k}:{i}", f"{ix.get('type', '')} {k}（{str(ix.get('time', ''))[5:16].replace('T', ' ')}）标红：{fl}",
                       "开上线即监控网页看这次上线的详情，必要时找发布人回滚/补修", subj=k)
    item.groups_ok.add("flags")
    if mode != "digest":
        return
    nh = sum(1 for _, _, ix in recent if ix.get("type") == "热更")
    nd = sum(1 for _, _, ix in recent if ix.get("type") == "DLC")
    item.lines.append(f"近 24 小时新上线 {len(recent)} 次（热更 {nh}、DLC {nd}），标红 {len(flagged)} 个"
                      + ("" if flagged else "，收入/付费/相关 BUG 都没异常"))
    if unconfirmed:
        ids = "、".join(k for k, _ in unconfirmed[:3])
        item.lines.append(f"有 {len(unconfirmed)} 个 DLC 状态「未确认上线」（{ids}），没进监控")
        item.todo.append(f"确认 DLC {ids} 是否真的发了（发布表补状态后会自动进监控）")


def check_generic(item, reg, mode):
    p = reg.get("page")
    t = dt.datetime.fromtimestamp(os.path.getmtime(p)) if p and os.path.exists(p) else None
    item.freshness(t, "网页")
    item.lines.append("（新登记的监控，只查了网页按时刷新）")


# ===================== 汇总 =====================
def active_registry():
    reg = jload(REGISTRY, []) or []
    out = []
    for r in reg:
        e = r.get("end_date")
        if e:
            try:
                if NOW.date() > dt.datetime.strptime(e, "%Y-%m-%d").date():
                    continue
            except Exception:
                pass
        out.append(r)
    return out


def collect(mode, hist):
    regs = active_registry()
    tinfo = tasks_info([r.get("task") for r in regs])
    items, fest_ctx = [], None
    for r in regs:
        it = Item(r)
        try:
            n = r.get("name", "")
            page = r.get("page") or ""
            if "节日" in n or page.endswith("日报_latest.html") and "X3" in os.path.basename(page) and "钓鱼" not in n:
                health = jload(os.path.join(OUT_DIR, "_monitor_health.json"), {}) or {}
                M = _xmas_module(health.get("script") or "x3_xmas_daily")
                check_fest(it, r, M, mode)
                fest_ctx = (it, M)
            elif "远航" in n:
                check_regatta(it, r, mode)
            elif "钓鱼" in n:
                check_fishing(it, r, mode, hist)
            elif "上线即监控" in n:
                check_release(it, r, mode)
            else:
                check_generic(it, r, mode)
        except Exception as e:
            it.read_ok = False
            it.missing.append(f"{it.short}（{type(e).__name__}）")
            it.lines.append(f"读不到：{type(e).__name__}: {str(e)[:80]}")
            log(f"{it.name} 读取失败：{traceback.format_exc()[-800:]}")
        tp = task_problem(tinfo.get(r.get("task")))
        if tp:
            it.alert("task", f"{it.mname}{tp}", f"看计划任务 {r.get('task')}")
            if "不存在" in tp or "停用" in tp:
                it.stale = True
        it.groups_ok.add("task")
        items.append(it)
    # iGame 对排期（挂在节日项下）
    iga_note = None
    if fest_ctx:
        it, M = fest_ctx
        plans = getattr(it, "_iga_plans", None) or read_plans(M.FESTIVAL_NAME)
        try:
            probs, iga_note = igame_check(plans, M.FESTIVAL_NAME)
            for k, what, todo in probs:
                it.alert(k, what, todo, subj=k.split(":", 1)[1])
            it.groups_ok.add("igame")
        except Exception as e:
            iga_note = f"iGame 读不到（{type(e).__name__}），这轮没比排期"
            it.missing.append("iGame 活动单")
            log(f"iGame 读取失败 {type(e).__name__}: {str(e)[:200]}")
    return items, tinfo, iga_note


# ===================== 日报 =====================
def build_digest(items, tinfo, iga_note):
    title = f"窗口：X3 线上监控日报 {NOW:%m-%d}"
    reds = [i for i in items if i.red or i.stale or not i.read_ok]
    oks = [i for i in items if i not in reds]
    L = [f"# {title}", "", f"{NOW:%H:%M} 生成 · 在跑监控 {len(items)} 个 · 🔴 {len(reds)} 个要注意", ""]
    for it in reds + oks:
        mark = "🔴" if it in reds else "🟢"
        L.append(f"**{mark} {it.short}**")
        L.append("")
        for a in it.alerts[:3]:
            L.append(f"- 🔴 {a['what']}")
        for ln in it.lines[:4]:
            L.append(f"- {ln}")
        L.append("")
    fr = []
    for it in items:
        a = age_h(it.updated)
        if it.stale:
            fr.append(f"🔴{it.short} {fmt_age(a)}没更新" if a is not None else f"🔴{it.short} 读不到")
        else:
            fr.append(f"{it.short} {it.updated:%H:%M}✅" if it.updated else f"{it.short} ?")
    L += ["**刷新情况**：" + " · ".join(fr), ""]
    if iga_note:
        L += [f"**iGame 对排期**：{iga_note}", ""]
    todo = []
    for it in items:
        for a in it.alerts:
            if a["todo"] != "先不用动":
                todo.append((f"{a['subj']}：" if a.get("subj") else "") + a["todo"])
        todo += it.todo
    todo = list(dict.fromkeys(todo))
    more = f"（另有 {len(todo) - 4} 项见上）" if len(todo) > 4 else ""
    L += ["**你要做**：" + ("；".join(todo[:4]) + more if todo else "无"), ""]
    miss = [m for it in items for m in it.missing]
    if miss:
        L += ["读不到的数：" + "、".join(dict.fromkeys(miss)), ""]
    L.append("**网页（本机路径）**")
    L.append("")
    for it in items:
        if it.page:
            L.append(f"- {it.short}：{it.page}")
    return title, "\n".join(L) + "\n"


def send(md_path, title, dry):
    cmd = [sys.executable.replace("pythonw.exe", "python.exe"), "-X", "utf8", WEBHOOK, md_path, "--title", title]
    if dry:
        cmd.append("--dry-run")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    out = (r.stdout or "") + (r.stderr or "")
    ok = r.returncode == 0
    m = re.search(r"'errcode':\s*(\d+)", out)
    log(f"发送 {'(dry-run) ' if dry else ''}{os.path.basename(md_path)} rc={r.returncode} errcode={m.group(1) if m else '-'}")
    return ok, out


def run_digest(dry):
    hist = jload(HISTORY, {}) or {}
    items, tinfo, iga = collect("digest", hist)
    title, md = build_digest(items, tinfo, iga)
    p = os.path.join(DIGEST_DIR, f"{NOW:%Y-%m-%d}.md")
    os.makedirs(DIGEST_DIR, exist_ok=True)
    io.open(p, "w", encoding="utf-8").write(md)
    print(md)
    ok, out = send(p, title, dry)
    print(out.strip()[:300] if not dry else "(dry-run，未发送)")
    if ok and not dry:
        for it in items:
            if getattr(it, "_hist", None) and "钓鱼" in it.name:
                hist["fishing"] = it._hist
        hist["last_digest"] = NOW.strftime("%Y-%m-%d %H:%M")
        jsave(HISTORY, hist)
        seed_alerts(items)
    log(f"日报 {'dry-run' if dry else '发送'} {'成功' if ok else '失败'} → {p}")
    return 0 if ok else 1


# ===================== 异常提醒 =====================
def seed_alerts(items):
    """日报已经说过的异常记成「已报」，每小时提醒不再重复发（异常消失后照常发「已恢复」）。"""
    st = jload(ALERT_STATE, {}) or {}
    active, sent_log = st.setdefault("active", {}), st.setdefault("sent_log", {})
    ts = NOW.strftime("%Y-%m-%d %H:%M")
    for it in items:
        for a in it.alerts:
            if a["key"] not in active:
                active[a["key"]] = dict(a, first=ts, sent=True)
                sent_log[a["key"]] = ts
        if hasattr(it, "_high_bugs") and st.get("seen_bugs") is None:
            st["seen_bugs"] = sorted(k for k, _, _ in it._high_bugs)
    jsave(ALERT_STATE, st)



def run_alert(dry):
    st = jload(ALERT_STATE, {}) or {}
    active = st.setdefault("active", {})      # key -> {what,todo,first,last_sent,recover,mon,sent}
    sent_log = st.setdefault("sent_log", {})  # key -> 上次发出时间（跨恢复也记，防反复横跳）
    queued = st.setdefault("queued", [])      # 夜里攒着的
    seen_bugs = st.get("seen_bugs")
    items, tinfo, _ = collect("alert", {})
    cur = {}
    for it in items:
        for a in it.alerts:
            cur[a["key"]] = a
    # 新增高优先级 BUG
    fest = next((i for i in items if hasattr(i, "_high_bugs")), None)
    if fest is not None:
        keys = {k for k, _, _ in fest._high_bugs}
        if seen_bugs is None:      # 第一次跑：最近 2 小时内建的才算新，其余当已知
            seen_bugs = [k for k, t, _ in fest._high_bugs if not t or age_h(t) > 2]
        for k, t, sm in fest._high_bugs:
            if k not in seen_bugs:
                cur[f"{fest.short}|bug:{k}"] = {"key": f"{fest.short}|bug:{k}", "what": f"新增高优先级 BUG {k}：{sm[:50]}",
                                               "todo": "看一眼单子，确认有人在跟", "recover": False, "mon": fest.short, "grp": "bugs"}
        seen_bugs = sorted(set(seen_bugs) | keys)
        st["seen_bugs"] = seen_bugs
    # 监控全挂：所有在跑监控都过期/读不到
    all_down = items and all(i.stale or not i.read_ok for i in items)
    night = NIGHT_START <= NOW.hour < NIGHT_END
    ts = NOW.strftime("%Y-%m-%d %H:%M")
    new, recovered = [], []
    for k, a in cur.items():
        last = pdt(sent_log.get(k))
        if k in active:
            active[k]["what"] = a["what"]
            continue
        active[k] = dict(a, first=ts, sent=False)
        if last and age_h(last) < ALERT_DEDUP_H:
            active[k]["sent"] = True       # 6 小时内报过（恢复后又出现），不重报
            continue
        new.append(k)
    done_groups = {(i.short, g) for i in items for g in i.groups_ok}
    for k in list(active):
        if k in cur:
            continue
        a = active[k]
        if (a.get("mon"), a.get("grp") or grp_of(k.split("|", 1)[1])) not in done_groups:
            continue                        # 这组这轮没跑成（读不到），不算恢复
        if a.get("recover") and a.get("sent") and (age_h(pdt(a["first"])) or 0) >= RECOVER_MIN_AGE_H:
            recovered.append(dict(a, key=k))
        del active[k]
    for k in new:
        queued.append({"key": k, "what": active[k]["what"], "todo": active[k]["todo"], "at": ts})
        active[k]["sent"] = True
        sent_log[k] = ts
    rec_lines = [r for r in recovered]
    st["last_run"] = ts
    must_send = bool(queued or rec_lines)
    if night and not all_down:
        if must_send:
            st.setdefault("night_rec", []).extend({"key": r["key"], "what": r["what"], "at": ts} for r in rec_lines)
            log(f"夜里攒着：异常 {len(queued)} 条、恢复 {len(rec_lines)} 条")
        jsave(ALERT_STATE, st) if not dry else None
        print(f"夜间，不发。攒着 {len(queued)} 条")
        return 0
    rec_all = st.pop("night_rec", []) + [{"key": r["key"], "what": r["what"], "at": ts} for r in rec_lines]
    qk = {q["key"] for q in queued}
    rec_all = [r for r in rec_all if r.get("key") not in qk]   # 攒着的异常已在正文标「现在已恢复」
    if not queued and not rec_all:
        if not dry:
            jsave(ALERT_STATE, st)
        print("没有新异常")
        log("alert：没有新异常")
        return 0
    # 夜里攒的如果早已恢复，标一下
    L = []
    if queued:
        title = "窗口：🔴 X3 监控异常"
        nightq = any(pdt(q["at"]) < NOW.replace(hour=NIGHT_END, minute=0) and pdt(q["at"]) > NOW - dt.timedelta(hours=10)
                     and NIGHT_START <= pdt(q["at"]).hour < NIGHT_END for q in queued)
        L += [f"# {title}", "", f"{NOW:%m-%d %H:%M} · {len(queued)} 条" + ("（含夜里攒的）" if nightq else ""), ""]
        for q in queued:
            still = "" if q["key"] in active else "（现在已恢复）"
            L.append(f"🔴 {q['what']}{still}")
            L.append("")
            L.append(f"你要做：{q['todo']}")
            L.append("")
    else:
        title = "窗口：✅ X3 监控已恢复"
        L += [f"# {title}", ""]
    for r in rec_all:
        L.append(f"✅ 已恢复：{r['what']}")
        L.append("")
    md = "\n".join(L) + "\n"
    p = os.path.join(DIGEST_DIR, f"alert_{NOW:%Y%m%d_%H%M}.md")
    io.open(p, "w", encoding="utf-8").write(md)
    print(md)
    ok, out = send(p, title, dry)
    print(out.strip()[:300])
    if ok and not dry:
        st["queued"] = []
        jsave(ALERT_STATE, st)
    elif not dry:
        st["night_rec"] = rec_all
        jsave(ALERT_STATE, st)
    return 0 if ok else 1


# ===================== 回放 =====================
def run_replay(ndays):
    """用过去 ndays 天的数据逐小时回放：收入/付费人数、模块 0 成交、UI plate、高优先级 BUG。不发、不写状态。"""
    global NOW
    real_now = NOW
    health = jload(os.path.join(OUT_DIR, "_monitor_health.json"), {}) or {}
    M = _xmas_module(health.get("script") or "x3_xmas_daily")
    plans = read_plans(M.FESTIVAL_NAME)
    launches = launch_times(M, plans)
    H, end = hourly_orders(M, days_back=ndays + 4)
    s = load_fest_summary(os.path.join(OUT_DIR, f"X3{M.FESTIVAL_NAME}日报_latest.html"))
    names = {p[0]: p[1] for p in getattr(M, "UITAPE_PLATES", [])}
    cache = jload(os.path.join(FESTMON_DIR, f"_uitape_plate_cache_{M.FESTIVAL_NAME}.json")) or {}
    bc = jload(os.path.join(FESTMON_DIR, "_xmas_bug_cache.json")) or {}
    start = (real_now - dt.timedelta(days=ndays)).replace(minute=55, second=0, microsecond=0)
    t = start
    fired, sent_log = [], {}
    while t <= real_now:
        e = min(end, t.replace(minute=0)) if end else None
        hits = []
        if e:
            hits += rev_rules(H, e, launches)
        tu = (t - dt.timedelta(hours=8)).strftime("%Y-%m-%d")
        full = [d for d in s["all_days"] if d["date"] < tu]
        hits += modzero_rules(full, plans, launches)
        if cache:
            comp_upto = (t - dt.timedelta(hours=33)).strftime("%Y-%m-%d")   # UTC 日 D 在北京 D+1 09:00 才算完整
            hits += ui_rules(cache, names, upto=comp_upto)
        for x in (bc.get("rows") or {}).get("X3NEW", []):
            f = x.get("fields") or {}
            c = pdt(f.get("created"))
            if (f.get("priority") or {}).get("name") in HIGH_BUG_PRIORITIES and c and t - dt.timedelta(hours=1) < c <= t:
                hits.append((f"bug:{x['key']}", f"新增高优先级 BUG {x['key']}：{f.get('summary', '')[:40]}", ""))
        for k, what, _ in hits:
            last = sent_log.get(k)
            if last and (t - last).total_seconds() / 3600 < ALERT_DEDUP_H:
                continue
            if k.startswith(("modzero", "ui_")) and k in sent_log:
                continue
            sent_log[k] = t
            fired.append((t, k, what))
        t += dt.timedelta(hours=1)
    print(f"回放 {start:%m-%d %H:%M} ~ {real_now:%m-%d %H:%M}（{ndays} 天，每小时一次，同一异常 {ALERT_DEDUP_H}h 去重）：共 {len(fired)} 条")
    byk = {}
    for t, k, what in fired:
        byk.setdefault(k.split(":")[0], 0)
        byk[k.split(":")[0]] += 1
        print(f"  {t:%m-%d %H:%M}  {what}")
    print("按类：", byk)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alert", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replay", type=int, nargs="?", const=5)
    a = ap.parse_args()
    os.makedirs(DIGEST_DIR, exist_ok=True)
    try:
        if a.replay:
            return run_replay(a.replay)
        if a.alert:
            return run_alert(a.dry_run)
        return run_digest(a.dry_run)
    except Exception:
        log("整体失败：" + traceback.format_exc()[-1500:])
        raise


if __name__ == "__main__":
    if sys.stdout is None:   # pythonw 下没有控制台
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
        sys.stderr = sys.stdout
    else:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.exit(main())
