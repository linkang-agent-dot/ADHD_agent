import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
q=f"""SELECT date_format(date_trunc('week', o.created_at - INTERVAL '8' HOUR),'%Y-%m-%d') wk,
 round(sum(CASE WHEN d.iap_type='海妖' THEN {m.REV_EXPR} ELSE 0 END),0) siren,
 round(sum(CASE WHEN d.iap_type='海妖' AND d.iap_id_name LIKE '传说海妖%' THEN {m.REV_EXPR} ELSE 0 END),0) legend,
 round(sum({m.REV_EXPR}),0) total,
 count(distinct CASE WHEN d.iap_type='海妖' THEN o.user_id END) su
FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-06-28' AND '2026-10-08' AND o.created_at >= TIMESTAMP '2026-06-29 08:00:00' {m.SERVER_FILTER}
GROUP BY 1 ORDER BY 1"""
for r in m.query(q): print(r['wk'], r['siren'], r['legend'], r['total'], f"{r['siren']/r['total']:.1%}", r['su'])
q2=f"""SELECT d.iap_id_name nm, min(o.created_at) f FROM v1090.ods_user_order o JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND d.iap_id_name LIKE '传说海妖%' AND o.partition_date>='2026-05-01' {m.SERVER_FILTER} GROUP BY 1"""
for r in m.query(q2): print(r)
