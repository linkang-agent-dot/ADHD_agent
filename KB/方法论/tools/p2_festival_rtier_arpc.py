# -*- coding: utf-8 -*-
r"""P2 节日 ARPC × R 级（多节日同长窗口横比）。

用法:
  python p2_festival_rtier_arpc.py --starts 2025-11-13,2026-10-21,2026-11-19 --days 14 [--names 去年黑五,万圣26,今年黑五]
口径:
  R 级 = 节前 90 天全游戏付费：超R>=5000 / 大R 2000-5000 / 中R 300-2000 / 小R 1-300 / 节前0。
    v1041 没有 R 级快照表，跨节日比较统一用这套。
  节日收入 = dim_iap.iap_type='混合-节日活动'（含 BP 和挖矿），pay_status=1，sum(pay_price)，partition_date 是北京日期。
  ARPC = 节日收入 ÷ 窗口内该层全游戏去重付费人数；渗透 = 节日付费人数 ÷ 节前该层付费人数。
产出: 每个节日 × 每层的 节前基数 / 窗口全游戏付费人数 / 节日付费人数 / 渗透 / 节日收入 / ARPC / ARPC每天 / 节日占该层总付费。
首用: KB\产出-数据分析\P2_2026黑五_付费效果_开局14天_20261203.md
"""
import argparse, json, os, subprocess, sys
from datetime import date, timedelta

QT = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py"
TIERS = {1: "超R", 2: "大R", 3: "中R", 4: "小R", 5: "节前0"}


def q(sql):
    out = subprocess.run([sys.executable, QT, "--sql", sql, "--limit", "100000"], capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    j = json.loads(out[out.index("{"):])
    return j.get("rows") or j.get("data") or []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--starts", required=True, help="各节日起始日，逗号分隔")
    ap.add_argument("--days", type=int, required=True, help="每个节日取开局多少天")
    ap.add_argument("--names", default="")
    a = ap.parse_args()
    starts = [date.fromisoformat(s) for s in a.starts.split(",")]
    names = a.names.split(",") if a.names else [str(s) for s in starts]
    vals = ",".join(f"({i},DATE '{s}')" for i, s in enumerate(starts))
    lo = min(starts) - timedelta(days=90)
    hi = max(starts) + timedelta(days=a.days - 1)
    d1 = a.days - 1
    rows = q(f"""
WITH w(n,s) AS (VALUES {vals}),
pre AS (SELECT w.n, o.user_id, sum(o.pay_price) p FROM v1041.ods_user_order o
  JOIN w ON date(o.partition_date) BETWEEN w.s - INTERVAL '90' DAY AND w.s - INTERVAL '1' DAY
  WHERE o.pay_status=1 AND o.partition_date BETWEEN '{lo}' AND '{hi}' GROUP BY 1,2),
win AS (SELECT w.n, o.user_id, sum(o.pay_price) a,
  sum(CASE WHEN d.iap_type='混合-节日活动' THEN o.pay_price ELSE 0 END) f
  FROM v1041.ods_user_order o LEFT JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
  JOIN w ON date(o.partition_date) BETWEEN w.s AND w.s + INTERVAL '{d1}' DAY
  WHERE o.pay_status=1 AND o.partition_date BETWEEN '{min(starts)}' AND '{hi}' GROUP BY 1,2),
u AS (SELECT coalesce(p.n,x.n) n, coalesce(p.p,0) p, coalesce(x.a,0) a, coalesce(x.f,0) f
  FROM pre p FULL JOIN win x ON p.n=x.n AND p.user_id=x.user_id),
t AS (SELECT n, CASE WHEN p>=5000 THEN 1 WHEN p>=2000 THEN 2 WHEN p>=300 THEN 3 WHEN p>0 THEN 4 ELSE 5 END tier, p, a, f FROM u)
SELECT n, tier, count(CASE WHEN p>0 THEN 1 END) base, count(CASE WHEN a>0 THEN 1 END) allp,
  count(CASE WHEN f>0 THEN 1 END) fp, sum(f) fr, sum(a) ar FROM t GROUP BY 1,2 ORDER BY 1,2""")
    print("节日 | 层 | 节前基数 | 窗口全游戏付费人数 | 节日付费人数 | 渗透 | 节日收入 | ARPC | ARPC/天 | 节日占该层总付费")
    tot = {}
    for r in rows:
        n, k = int(r["n"]), int(r["tier"])
        fr, ar, allp, base = r["fr"] or 0, r["ar"] or 0, r["allp"], r["base"]
        t = tot.setdefault(n, [0, 0, 0])
        t[0] += allp; t[1] += fr; t[2] += ar
        pen = f"{r['fp'] / base * 100:.0f}%" if base else "-"
        arpc = fr / allp if allp else 0
        share = f"{fr / ar * 100:.0f}%" if ar else "-"
        print(f"{names[n]} | {TIERS[k]} | {base} | {allp} | {r['fp']} | {pen} | ${fr / 1e4:.1f}万 | ${arpc:.0f} | ${arpc / a.days:.2f} | {share}")
    for n, (allp, fr, ar) in sorted(tot.items()):
        print(f"{names[n]} | 合计 | - | {allp} | - | - | ${fr / 1e4:.1f}万 | ${fr / allp:.0f} | ${fr / allp / a.days:.2f} | {fr / ar * 100:.0f}%")


if __name__ == "__main__":
    main()
