# -*- coding: utf-8 -*-
"""P2 三节日前 17 天「超R」(节前90天付费≥$5k) 节日花费按模块(iap_type2)与礼包名拆：看音乐节超R为何留存特别平。
运行：python -X utf8 q_p2_chaoR_mod.py  → 打印 + p2_chaoR_mod.json"""
import sys, json, os, re
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
OUT = os.path.dirname(os.path.abspath(__file__))
FEST = {"音乐节": "2026-09-22", "周年庆": "2026-08-12", "7月节": "2026-07-14"}
res = {}
for name, d0 in FEST.items():
    T0 = f"{d0} 00:00:00"
    base = f"""WITH p AS (SELECT o.user_id u FROM v1041.ods_user_order o WHERE o.pay_status=1
  AND o.partition_date BETWEEN CAST(date(TIMESTAMP '{T0}' - INTERVAL '91' DAY) AS varchar) AND '{d0}'
  AND o.created_at >= TIMESTAMP '{T0}' - INTERVAL '90' DAY AND o.created_at < TIMESTAMP '{T0}' GROUP BY 1 HAVING sum(o.pay_price)>=5000),
f AS (SELECT o.user_id u, d.iap_type2 m, regexp_replace(d.iap_id_name,'-?schema.*$','') nm, o.pay_price v FROM v1041.ods_user_order o
  JOIN v1041.dim_iap d ON d.iap_id=o.iap_id JOIN p ON p.u=o.user_id
  WHERE o.pay_status=1 AND d.iap_type='混合-节日活动'
  AND o.partition_date BETWEEN '{d0}' AND CAST(date(TIMESTAMP '{T0}' + INTERVAL '17' DAY) AS varchar)
  AND o.created_at >= TIMESTAMP '{T0}' AND o.created_at < TIMESTAMP '{T0}' + INTERVAL '17' DAY)"""
    mod = execute_sql(base + " SELECT m, count(distinct u) b, round(sum(v),0) s FROM f GROUP BY 1 ORDER BY 3 DESC", "TRINO_AWS") or []
    tot = execute_sql(base + " SELECT count(distinct u) b, round(sum(v),0) s FROM f", "TRINO_AWS")[0]
    nm = execute_sql(base + " SELECT m, nm, count(distinct u) b, round(sum(v),0) s FROM f GROUP BY 1,2 ORDER BY 4 DESC LIMIT 25", "TRINO_AWS") or []
    res[name] = {"tot": tot, "mod": mod, "nm": nm}
    print(f"\n## {name} 超R 节日付费 {tot['b']} 人 ${float(tot['s']):,.0f}  人均 ${float(tot['s'])/int(tot['b']):,.0f}")
    for r in mod[:14]:
        print(f"  {r['m']} | {r['b']}人 | ${float(r['s']):,.0f} | 占{float(r['s'])/float(tot['s'])*100:.0f}% | 人均/超R ${float(r['s'])/int(tot['b']):,.0f}")
    print("  -- Top 礼包")
    for r in nm[:12]:
        print(f"  {r['m']} · {r['nm']} | {r['b']}人 | ${float(r['s']):,.0f}")
json.dump(res, open(os.path.join(OUT, "p2_chaoR_mod.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
