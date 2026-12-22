# -*- coding: utf-8 -*-
"""每日充值任务第 2 档的增量收入估算（按天）→ gt_cum_rev.json（11-19 用户要）。
模型（推一把）：多出来的达成人天 = (黑五达成率 − 万圣同门槛自然达成率) × 黑五付费人天（分 R 级算再加总，负数按 0）。
  每个被推过线的人：原本会花「万圣差一点没过线」那档的钱（当天节日积分在 [门槛/2, 门槛) 的人均节日花费 s_near），
  被推过线后花「黑五刚过线」那档的钱（当天节日积分在 [门槛, 2×门槛) 的人均节日花费 s_hit）⇒ 每人增量 = s_hit − s_near。
  中性估计 = 多出人天 × (s_hit − s_near)；上限 = 多出人天 × s_hit（假设被推的人原本一分不花）。÷ 窗口天数 = 每天。
只是量级估计：黑五整体人均也比万圣高（第一章），多出的达成不全是任务拉的 ⇒ 中性估计本身也偏高。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python -X utf8 <本目录>/compute_cum_rev.py <本目录>
"""
import sys, json, os, csv, io, subprocess, importlib, datetime as dt
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
OUT = sys.argv[1]
import x3_blackfriday_daily as B
gc = json.load(open(os.path.join(OUT, "gt_cum.json"), encoding="utf-8")); TK = {t["ao"]: t for t in gc["tasks"]}
raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", "origin/dev_festival:gdconfig/tsv/ActvOnline__ActvOnline.tsv"], capture_output=True).stdout.decode("utf-8")
A = list(csv.reader(io.StringIO(raw), delimiter="\t")); WI = A[5].index("RechargePointPackWhitelist")
WL = {r[0]: [p for p in r[WI].split("|") if p] for r in A[6:] if r and r[0] in ("103911", "103912", "100614", "100646")}
PAIRS = [("103912", "103907", "103912", "100614"), ("103911", "103908", "103911", "100646")]
RB = B.RLEVEL_ORDER

def bands(t, wl_ao):
    m = importlib.import_module("x3_blackfriday_daily" if t["fest"] == "黑五" else "x3_halloween_daily")
    d0 = dt.date.fromisoformat(t["d0"]); d1 = d0 + dt.timedelta(days=t["n"]); T = t["t2"]
    J = f"LEFT JOIN {B.rl_join(t['asof'])} rl ON o.user_id = rl.user_id LEFT JOIN {B.ltv_join(t['asof'])} lt ON o.user_id = lt.user_id"
    wl = ",".join(repr(p) for p in WL[wl_ao])
    sql = f"""WITH ud AS (SELECT o.user_id, {B.RCLASS} rb, substr(cast(o.created_at - INTERVAL '8' HOUR AS varchar),1,10) d,
        sum(CASE WHEN o.iap_id IN ({wl}) THEN round(o.pay_price*10) ELSE 0 END) pts,
        sum(CASE WHEN o.iap_id IN ({wl}) THEN o.pay_price ELSE 0 END) fs
      FROM v1090.ods_user_order o {J}
      WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.created_at >= TIMESTAMP '{d0} 08:00:00' AND o.created_at < TIMESTAMP '{d1} 08:00:00'
        AND o.partition_date BETWEEN '{d0 - dt.timedelta(days=1)}' AND '{d1 + dt.timedelta(days=1)}' {m.SERVER_FILTER} GROUP BY 1,2,3)
    SELECT rb, CASE WHEN pts >= {T} AND pts < {2*T} THEN 'hit' WHEN pts >= {T//2} AND pts < {T} THEN 'near' END band, count(*) n, sum(fs) fs
    FROM ud WHERE pts >= {T//2} AND pts < {2*T} GROUP BY 1,2"""
    out = {}
    for r in m.query(sql, 100):
        for k in (r["rb"], "合计"):
            x = out.setdefault(k, {}).setdefault(r["band"], [0, 0.0]); x[0] += int(r["n"]); x[1] += float(r["fs"])
    return out

res = {}
for bf, hw, wb, wh in PAIRS:
    b, h = TK[bf], TK[hw]; bb, hb = bands(b, wb), bands(h, wh)
    s_hit = bb["合计"]["hit"][1] / bb["合计"]["hit"][0]; s_near = hb["合计"]["near"][1] / hb["合计"]["near"][0]   # 用合计档，分 R 样本太小
    rows = {}; tot_extra = 0
    for rb in RB:
        ab, ah = b["agg"][rb], h["agg"][rb]
        rb_ = ab["t2"] / ab["payer_days"] if ab["payer_days"] else 0; rh_ = ah["t2"] / ah["payer_days"] if ah["payer_days"] else 0
        extra = max(0.0, (rb_ - rh_) * ab["payer_days"]); tot_extra += extra
        rows[rb] = {"extra_userdays": round(extra, 1), "extra_per_day": round(extra / b["n"], 1),
                    "rev_mid_per_day": round(extra * (s_hit - s_near) / b["n"], 0), "rev_hi_per_day": round(extra * s_hit / b["n"], 0)}
    fest_rev_day = None
    res[bf] = {"threshold_usd": b["t2"] / 10, "days": b["n"], "s_hit": round(s_hit, 2), "s_near": round(s_near, 2),
               "n_hit": bb["合计"]["hit"][0], "n_near_hw": hb["合计"]["near"][0], "tiers": rows,
               "total": {"extra_per_day": round(tot_extra / b["n"], 1), "rev_mid_per_day": round(tot_extra * (s_hit - s_near) / b["n"], 0),
                         "rev_hi_per_day": round(tot_extra * s_hit / b["n"], 0)}}
    print(bf, res[bf]["s_hit"], res[bf]["s_near"], res[bf]["total"])
json.dump(res, open(os.path.join(OUT, "gt_cum_rev.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
