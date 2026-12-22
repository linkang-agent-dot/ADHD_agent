# -*- coding: utf-8 -*-
r"""节日日报通用模块：X3 本节日 vs P2 近三节日「分 R 级付费面」实时对比（2026-11-03 用户定：放进每月节日日报实时监控）。

口径（同 KB\产出-数据分析\X3vsP2_节日花费衰减_20261103\）：
- 分层＝节前 90 天全游戏付费，两游戏同一套美元门槛：超R ≥$5k / 大R $2k–5k / 中R $300–2k / 小R <$300（P2 没有官方 R 级表）。
- 横轴＝节日花费 8 档区间；纵轴＝这一层节日付费玩家落在该区间的占比。
- 同期对齐：X3 取开场后已跑的 H 小时；P2 三节日取各自开场后同样 H 小时（H 向下取整到 6 小时，P2 结果按 H 磁盘缓存）。
- X3＝日报自己的节日礼包白名单 + 服段 + REV_EXPR；P2＝全服 iap_type「混合-节日活动」(含 BP/挖矿) pay_price。只比占比不比人数。
- 头三个读数（圣诞目标）：超R 停在 $300 以下占比、大R 花不到 $100 占比、大R 落在 $300–800 占比。

用法（日报脚本里，写文件前加两行；克隆新节日脚本时保留）：
    from _rtier_paysurface import inject_rtier
    html = inject_rtier(html, query, d0_ts=LAUNCH_TS, end_ts=FESTIVAL_END_TS, pack_ids=fest_ids,
                        server_filter=SERVER_FILTER, rev_expr=REV_EXPR, name=FESTIVAL_NAME)
失败只打日志、原样返回 html（不拖垮日报）。
"""
import base64, io, json, os, sys
from datetime import datetime, timedelta

sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_rtier_p2_cache.json")
P2_FEST = {"音乐节": "2026-09-22 00:00:00", "周年庆": "2026-08-12 00:00:00", "7月节": "2026-07-14 00:00:00"}
TIERS = ["超R", "大R", "中R", "小R"]
TIER_DEF = {"超R": "节前90天 ≥$5k", "大R": "$2k–5k", "中R": "$300–2k", "小R": "<$300"}
EDGES = [0, 50, 100, 200, 300, 500, 800, 1300]
LAB = ["<$50", "$50–100", "$100–200", "$200–300", "$300–500", "$500–800", "$800–1300", "$1300+"]
TIER_SQL = "CASE WHEN pre>=5000 THEN '超R' WHEN pre>=2000 THEN '大R' WHEN pre>=300 THEN '中R' ELSE '小R' END"
BAND_SQL = "CASE " + " ".join(f"WHEN rev<{b} THEN {i}" for i, b in enumerate(EDGES[1:])) + f" ELSE {len(EDGES) - 1} END"


def _sql_two_step(fest_cte, pre_cte):
    # 计数和中位数分两段算，避免窗口函数 + GROUP BY 混用
    base = f"WITH f AS ({fest_cte}), p AS ({pre_cte}), x AS (SELECT f.rev, COALESCE(p.pre,0) pre FROM f LEFT JOIN p ON p.u=f.u WHERE f.rev>0)"
    q1 = base + f" SELECT {TIER_SQL} t, {BAND_SQL} b, count(*) n FROM x GROUP BY 1,2"
    q2 = base + f" SELECT {TIER_SQL} t, approx_percentile(rev,0.5) med FROM x GROUP BY 1"
    return q1, q2


def _run(query_fn, fest_cte, pre_cte):
    q1, q2 = _sql_two_step(fest_cte, pre_cte)
    out = {t: {"cnt": [0] * 8, "n": 0, "med": 0.0} for t in TIERS}
    for r in query_fn(q1) or []:
        out[r["t"]]["cnt"][int(r["b"])] += int(r["n"]); out[r["t"]]["n"] += int(r["n"])
    for r in query_fn(q2) or []:
        out[r["t"]]["med"] = float(r["med"] or 0)
    return out


def _pre_cte(db, rev, t0):
    return (f"SELECT o.user_id u, sum({rev}) pre FROM {db}.ods_user_order o WHERE o.pay_status=1 "
            f"AND o.partition_date BETWEEN CAST(date(TIMESTAMP '{t0}' - INTERVAL '91' DAY) AS varchar) AND '{t0[:10]}' "
            f"AND o.created_at >= TIMESTAMP '{t0}' - INTERVAL '90' DAY AND o.created_at < TIMESTAMP '{t0}' GROUP BY 1")


def x3_surface(query, d0_ts, t1_ts, pack_ids, server_filter, rev_expr):
    ids = ",".join(f"'{p}'" for p in pack_ids)
    fest = (f"SELECT o.user_id u, sum({rev_expr}) rev FROM v1090.ods_user_order o WHERE o.pay_status=1 "
            f"AND o.partition_date BETWEEN '{d0_ts[:10]}' AND '{t1_ts[:10]}' "
            f"AND o.created_at >= TIMESTAMP '{d0_ts}' AND o.created_at < TIMESTAMP '{t1_ts}' {server_filter} "
            f"AND o.iap_id IN ({ids}) GROUP BY 1")
    return _run(query, fest, _pre_cte("v1090", rev_expr, d0_ts))


def p2_surface(hours):
    from _datain_api import execute_sql
    try:
        cache = json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        cache = {}
    res = {}
    for name, t0 in P2_FEST.items():
        key = f"{name}|{hours}"
        if key not in cache:
            fest = (f"SELECT o.user_id u, sum(o.pay_price) rev FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id "
                    f"WHERE o.pay_status=1 AND d.iap_type='混合-节日活动' "
                    f"AND o.partition_date BETWEEN '{t0[:10]}' AND CAST(date(TIMESTAMP '{t0}' + INTERVAL '{hours}' HOUR) AS varchar) "
                    f"AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t0}' + INTERVAL '{hours}' HOUR GROUP BY 1")
            cache[key] = _run(lambda s: execute_sql(s, "TRINO_AWS"), fest, _pre_cte("v1041", "o.pay_price", t0))
            tmp = CACHE + ".tmp"
            json.dump(cache, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
            os.replace(tmp, CACHE)
        res[name] = cache[key]
    return res


def _pct(d, lo, hi=None):
    c = d["cnt"]; n = max(d["n"], 1)
    i0 = EDGES.index(lo) if lo in EDGES else 0
    i1 = EDGES.index(hi) if hi in EDGES else 8
    return sum(c[i0:i1]) / n * 100


def _figure(x3, p2, name, hours):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]; plt.rcParams["axes.unicode_minus"] = False
    fg, mut = "#e5e7eb", "#9ca3af"
    fig, axes = plt.subplots(2, 2, figsize=(15, 8.6), facecolor="none")
    xs = np.arange(8)
    for ax, t in zip(axes.flat, TIERS):
        ax.set_facecolor("none")
        a = p2["音乐节"][t]; s = np.array(a["cnt"]) / max(a["n"], 1) * 100
        ax.fill_between(xs, s, color="#ef4444", alpha=0.18, lw=0)
        ax.plot(xs, s, color="#ef4444", lw=2, marker="o", ms=4, label=f"P2 音乐节（{a['n']}人）")
        for f, col in (("周年庆", "#f59e0b"), ("7月节", "#a16207")):
            b = p2[f][t]; ax.plot(xs, np.array(b["cnt"]) / max(b["n"], 1) * 100, color=col, lw=1.3, ls="--", label=f"P2 {f}（{b['n']}人）")
        c = x3[t]; s3 = np.array(c["cnt"]) / max(c["n"], 1) * 100
        ax.plot(xs, s3, color="#60a5fa", lw=2.8, marker="D", ms=5, label=f"X3 {name}（{c['n']}人）")
        for i, v in enumerate(s3):
            ax.text(i, v + 1.2, f"{v:.0f}%", color="#93c5fd", fontsize=9, ha="center", weight="bold")
        ax.set_title(f"{t}　{TIER_DEF[t]}　中位 X3 ${c['med']:,.0f} · P2音乐节 ${a['med']:,.0f}", loc="left", fontsize=12.5, color=fg, weight="bold")
        ax.set_xticks(xs); ax.set_xticklabels(LAB, fontsize=9.5, color=mut); ax.set_yticks([])
        top = max(s.max() if len(s) else 0, s3.max() if len(s3) else 0, 10)
        ax.set_ylim(0, top * 1.28)
        [ax.spines[k].set_visible(False) for k in ("top", "right", "left")]; ax.spines["bottom"].set_color("#374151")
        ax.legend(fontsize=8.5, frameon=False, labelcolor=fg, loc="upper right")
    plt.tight_layout()
    buf = io.BytesIO(); plt.savefig(buf, format="png", dpi=110, transparent=True); plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def render(x3, p2, name, hours, t1_ts):
    rows = [("超R 停在 $300 以下", "超R", 0, 300, False), ("大R 花不到 $100", "大R", 0, 100, False),
            ("大R 落在 $300–800", "大R", 300, 800, True), ("超R 到 $800+", "超R", 800, None, True)]
    tr = ""
    for lab, t, lo, hi, up in rows:
        v3 = _pct(x3[t], lo, hi); v2 = _pct(p2["音乐节"][t], lo, hi); v2b = _pct(p2["周年庆"][t], lo, hi)
        good = (v3 >= v2b) if up else (v3 <= v2b)
        tr += (f"<tr><td>{lab}</td><td style='color:{'#22c55e' if good else '#ef4444'};font-weight:700'>{v3:.0f}%</td>"
               f"<td>{v2:.0f}%</td><td>{v2b:.0f}%</td><td style='color:#9ca3af'>{'越高越好' if up else '越低越好'}</td></tr>")
    img = _figure(x3, p2, name, hours)
    return (f'<div class="section"><div class="section-title">分 R 级付费面：X3 {name} vs P2 近三节日（同期 开场后 {hours}h）</div>'
            f"<div style='font-size:12.5px;color:#9ca3af;margin:4px 0 10px'>分层＝节前 90 天全游戏付费（≥$5k / $2k–5k / $300–2k / &lt;$300，两游戏同门槛）；"
            f"X3 数据到 {t1_ts[5:16]} 北京；P2 三节各取开场后同样 {hours} 小时。颜色按「对 P2 周年庆」判：绿＝不差于、红＝落后。只比占比不比人数。</div>"
            f"<table style='border-collapse:collapse;font-size:13px;margin-bottom:10px' cellpadding='6'>"
            f"<tr style='color:#9ca3af'><th align=left>读数</th><th>X3 {name}</th><th>P2 音乐节</th><th>P2 周年庆</th><th></th></tr>{tr}</table>"
            f"<img alt='分R级付费面' style='width:100%;max-width:1400px' src='data:image/png;base64,{img}'></div>")


def inject_rtier(html, query, d0_ts, end_ts, pack_ids, server_filter, rev_expr, name, now=None):
    try:
        now = now or datetime.now()   # 本机＝北京时间
        t1 = min(now, datetime.strptime(end_ts, "%Y-%m-%d %H:%M:%S"))
        h = int((t1 - datetime.strptime(d0_ts, "%Y-%m-%d %H:%M:%S")).total_seconds() // 3600)
        if h < 6:
            return html
        hp = h // 6 * 6
        t1_ts = (datetime.strptime(d0_ts, "%Y-%m-%d %H:%M:%S") + timedelta(hours=hp)).strftime("%Y-%m-%d %H:%M:%S")
        x3 = x3_surface(query, d0_ts, t1_ts, pack_ids, server_filter, rev_expr)
        p2 = p2_surface(hp)
        block = render(x3, p2, name, hp, t1_ts)
        k = html.find('<div class="section-title">关注点</div>')
        i = html.rfind('<div class="section">', 0, k) if k > 0 else -1
        if i > 0:
            return html[:i] + block + html[i:]
        return html.replace('<div class="footer">', block + '<div class="footer">', 1)
    except Exception as e:
        print(f"[rtier_paysurface] 跳过: {e}")
        return html


if __name__ == "__main__":   # 自测：python -X utf8 _rtier_paysurface.py → 用万圣日报配置出一份独立 HTML
    sys.path.insert(0, HERE)
    import x3_halloween_daily as m
    ids, _ = m.load_festival_packs()
    shell = '<html><body style="background:#0f172a;color:#e5e7eb;font-family:Microsoft YaHei"><div class="footer"></div></body></html>'
    out = inject_rtier(shell, m.query, m.LAUNCH_TS, m.FESTIVAL_END_TS, ids, m.SERVER_FILTER, m.REV_EXPR, m.FESTIVAL_NAME)
    p = os.path.join(os.environ.get("TEMP", HERE), "rtier_selftest.html")
    open(p, "w", encoding="utf-8").write(out); print(p, len(out))
