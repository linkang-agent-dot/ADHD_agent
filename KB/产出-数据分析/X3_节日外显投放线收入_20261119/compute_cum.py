# -*- coding: utf-8 -*-
"""每日充值任务（每日豪礼）达成率：黑五新增第 2 档 vs 万圣只有第 1 档 → gt_cum.json（11-19 用户要，作为投放线报告单独一章）。
配置事实（origin/dev_festival，ActvKVKTask__ActvKvkTask + ActvOnline + Pack__PackPrice）：
  第 1 档（两期都有）：TaskType 901 Count 1 Param 105 = 当天买 1 个 ≥$4.99 价位的任意礼包（不限节日包）
  第 2 档（黑五新增）：TaskType 902 = 当天节日白名单礼包充值积分（每单 round(pay_price×10)）
      103912 随黑五累充（Group 3908）：500 分 = $50/天；103911 随罗盘累充（Group 3912）：200 分 = $20/天；白名单 = AO 行 RechargePointPackWhitelist（=100652/100653 同一份 266 包）
  万圣对照：103907 随万圣累充（Group 3907）、103908 随万圣罗盘累充（Group 3904），都只有第 1 档
达成按订单重算（UTC 日切，每日任务按 UTC 0 点重置）；领奖记录 ods_user_activity_result 只有 activityCfgID、分不出档，只做总量对账。
窗口：只取整 UTC 日；同天数对比 = 各任务开启后前 N 个整天（黑五 103912 6 天、103911 3 天；万圣取同样天数）。
R 级 = 各节日开始前一天官方快照 + 累充兜底（同 compute_r.py）。服段 = 各节日日报 SERVER_FILTER。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python -X utf8 <本目录>/compute_cum.py <本目录>
"""
import sys, json, os, csv, io, subprocess, importlib, datetime as dt
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
OUT = sys.argv[1]
import x3_blackfriday_daily as B
raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", "origin/dev_festival:gdconfig/tsv/ActvOnline__ActvOnline.tsv"], capture_output=True).stdout.decode("utf-8")
A = list(csv.reader(io.StringIO(raw), delimiter="\t")); H = A[5]; WI = H.index("RechargePointPackWhitelist")
WL = {r[0]: [p for p in r[WI].split("|") if p] for r in A[6:] if r and r[0] in ("103911", "103912", "100614", "100646")}
# 万圣没有第 2 档：用同门槛 + 万圣自己的累充白名单（100614 万圣累充 / 100646 罗盘累充 P1）算「自然达成」作对照基线
TASKS = [  # ao, 节日, 对应累充, 首个整 UTC 日, 天数, 第 2 档积分(None=无)
    dict(ao="103912", fest="黑五", name="随黑五累充", d0="2026-11-13", n=6, t2=500, mod="x3_blackfriday_daily", asof="2026-11-12"),
    dict(ao="103911", fest="黑五", name="随罗盘累充", d0="2026-11-16", n=3, t2=200, mod="x3_blackfriday_daily", asof="2026-11-12"),
    dict(ao="103907", fest="万圣", name="随万圣累充", d0="2026-10-17", n=6, t2=500, wl_from="100614", cf=True, mod="x3_halloween_daily", asof="2026-10-15"),
    dict(ao="103908", fest="万圣", name="随万圣罗盘累充", d0="2026-10-19", n=3, t2=200, wl_from="100646", cf=True, mod="x3_halloween_daily", asof="2026-10-15"),
]
# 万圣 103907 首日 10-16 是开场当天（07:46 UTC 才开）不是整天 ⇒ 从 10-17 起算 6 天；103908 10-19 整天开
RB = B.RLEVEL_ORDER
out = {"rlevel_order": RB, "tasks": []}
for t in TASKS:
    m = importlib.import_module(t["mod"])
    d0 = dt.date.fromisoformat(t["d0"]); d1 = d0 + dt.timedelta(days=t["n"])
    # created_at 是北京时间；UTC 日 = created_at - 8h
    W = (f"o.created_at >= TIMESTAMP '{d0} 08:00:00' AND o.created_at < TIMESTAMP '{d1} 08:00:00' "
         f"AND o.partition_date BETWEEN '{d0 - dt.timedelta(days=1)}' AND '{d1 + dt.timedelta(days=1)}'")
    wl = WL.get(t.get("wl_from", t["ao"])) if t["t2"] else None
    fest_pts = (f"sum(CASE WHEN o.iap_id IN ({','.join(repr(p) for p in wl)}) THEN round(o.pay_price*10) ELSE 0 END)" if wl else "0")
    J = f"LEFT JOIN {B.rl_join(t['asof'])} rl ON o.user_id = rl.user_id LEFT JOIN {B.ltv_join(t['asof'])} lt ON o.user_id = lt.user_id"
    sql = f"""WITH ud AS (
      SELECT o.user_id, {B.RCLASS} rb, substr(cast(o.created_at - INTERVAL '8' HOUR AS varchar),1,10) d,
        max(CASE WHEN o.pay_price >= 4.99 THEN 1 ELSE 0 END) t1, {fest_pts} pts, sum(o.pay_price) rev
      FROM v1090.ods_user_order o {J}
      WHERE o.pay_status=1 AND o.actual_charge > 0 AND {W} {m.SERVER_FILTER}
      GROUP BY 1,2,3)
    SELECT rb, d, count(*) payers, sum(t1) t1, sum(CASE WHEN pts >= {t['t2'] or 10**9} THEN 1 ELSE 0 END) t2,
      sum(CASE WHEN t1=1 OR pts >= {t['t2'] or 10**9} THEN 1 ELSE 0 END) any_, round(sum(rev),0) rev
    FROM ud GROUP BY 1,2 ORDER BY 2,1"""
    rows = m.query(sql, 500)
    claims = m.query(f"""SELECT substr(cast(created_at - INTERVAL '8' HOUR AS varchar),1,10) d, count(*) n, count(DISTINCT user_id) u
      FROM v1090.ods_user_activity_result r WHERE r.partition_date BETWEEN '{d0 - dt.timedelta(days=1)}' AND '{d1 + dt.timedelta(days=1)}'
      AND r.created_at >= TIMESTAMP '{d0} 08:00:00' AND r.created_at < TIMESTAMP '{d1} 08:00:00'
      AND json_extract_scalar(r.attribute1,'$.activityCfgID')='{t['ao']}' {m.SERVER_FILTER.replace('o.server_id', 'r.server_id')}
      GROUP BY 1 ORDER BY 1""", 50)
    days = sorted({r["d"] for r in rows})
    assert len(days) == t["n"], (t["ao"], days)
    agg = {rb: {"payer_days": 0, "t1": 0, "t2": 0, "any": 0} for rb in RB + ["合计"]}
    byday = {}
    for r in rows:
        for k in (r["rb"], "合计"):
            a = agg[k]; a["payer_days"] += int(r["payers"]); a["t1"] += int(r["t1"]); a["t2"] += int(r["t2"]); a["any"] += int(r["any_"])
        b = byday.setdefault(r["d"], {"payers": 0, "t1": 0, "t2": 0}); b["payers"] += int(r["payers"]); b["t1"] += int(r["t1"]); b["t2"] += int(r["t2"])
    cl = {c["d"]: {"n": int(c["n"]), "u": int(c["u"])} for c in claims}
    for d, b in byday.items(): b["claims"] = cl.get(d, {"n": 0, "u": 0})
    out["tasks"].append({**{k: v for k, v in t.items() if k != "mod"}, "days": days, "agg": agg, "byday": byday, "wl_n": len(wl) if wl else 0})
    print(t["ao"], t["fest"], {k: (v["payer_days"], v["t1"], v["t2"]) for k, v in agg.items()})
    print("   claims vs 达成:", {d: (byday[d]["t1"] + (0 if t.get("cf") else byday[d]["t2"]), byday[d]["claims"]["n"]) for d in days})   # 万圣第 2 档是反事实，不进领奖对账分母
json.dump(out, open(os.path.join(OUT, "gt_cum.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("ok")
