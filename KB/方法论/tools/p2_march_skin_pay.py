# -*- coding: utf-8 -*-
r"""P2 行军皮肤 / 行军特效（航迹）历史付费额度（2026-11-02 圣诞行军外显抽奖定价用）。
用法: python -X utf8 p2_march_skin_pay.py [起始日=2025-06-01] [结束日=2026-10-31]
口径: v1041.ods_user_order × dim_iap，pay_status=1，iap_id_name 含 行军/航迹/拖尾；按 (月, 礼包名) 汇总收入/买家/人均/单价，
     再按玩家汇总「同一个月在行军外显上一共花多少」的分布（= 愿意为一套行军外显付的额度）。
☠ 不要拉用户明细回本地（服务端截断 5 万行），全部服务端聚合。
"""
import sys, json, subprocess, os
QT = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py"
S = sys.argv[1] if len(sys.argv) > 1 else "2025-06-01"
E = sys.argv[2] if len(sys.argv) > 2 else "2026-10-31"


def q(sql):
    out = subprocess.run([sys.executable, QT, "--limit", "40000", "--sql", sql], capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    return json.loads(out[out.index("{"):])["data"]


F = ("(d.iap_id_name LIKE '%行军%' OR d.iap_id_name LIKE '%航迹%' OR d.iap_id_name LIKE '%拖尾%')"
     " AND d.iap_id_name NOT LIKE '%表情%'")
base = f"""o AS (SELECT substr(o.partition_date,1,7) m, d.iap_id_name nm, d.iap_price p, o.user_id u, o.pay_price v
  FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
  WHERE o.pay_status=1 AND o.partition_date BETWEEN '{S}' AND '{E}' AND {F})"""
print("## 按月 × 礼包（收入≥$3k）| 单价 | 收入 | 买家 | 人均 | 人均单数")
for r in q(f"WITH {base} SELECT m, nm, max(p) p, round(sum(v)) r, count(distinct u) b, count(*) c FROM o GROUP BY 1,2 HAVING sum(v)>=3000 ORDER BY 1, 4 DESC"):
    print(f"{r['m']} | {r['nm']} | ${float(r['p'] or 0):.2f} | ${float(r['r']):,.0f} | {r['b']} | ${float(r['r'])/int(r['b']):.0f} | {int(r['c'])/int(r['b']):.1f}")
print("\n## 每月每人在行军外显上的总花费分布（人数）| 月 | 买家 | 人均 | P50 | P75 | P90 | ≥$20 | ≥$50 | ≥$100 | ≥$200")
for r in q(f"""WITH {base}, pu AS (SELECT m, u, sum(v) s FROM o GROUP BY 1,2)
  SELECT m, count(*) n, round(avg(s),1) a, approx_percentile(s,0.5) p50, approx_percentile(s,0.75) p75, approx_percentile(s,0.9) p90,
   sum(CASE WHEN s>=20 THEN 1 ELSE 0 END) g20, sum(CASE WHEN s>=50 THEN 1 ELSE 0 END) g50,
   sum(CASE WHEN s>=100 THEN 1 ELSE 0 END) g100, sum(CASE WHEN s>=200 THEN 1 ELSE 0 END) g200
  FROM pu GROUP BY 1 HAVING count(*)>=100 ORDER BY 1"""):
    n = int(r["n"])
    print(f"{r['m']} | {n} | ${float(r['a']):.0f} | ${float(r['p50']):.0f} | ${float(r['p75']):.0f} | ${float(r['p90']):.0f} | "
          f"{int(r['g20'])/n*100:.0f}% | {int(r['g50'])/n*100:.0f}% | {int(r['g100'])/n*100:.0f}% | {int(r['g200'])/n*100:.0f}%")
