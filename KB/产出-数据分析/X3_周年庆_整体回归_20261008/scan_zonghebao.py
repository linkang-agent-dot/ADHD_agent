"""漏圈扫描②：周年窗口内 dim_iap.iap_type=综合包 的全部在售 iap，标出未计入节日包清单的（常驻复用包会漏在这里）。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
gt=json.load(open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_整体回归_20261008\gt.json",encoding="utf-8"))
ids=set(gt["pack_module"])
rows=m.query(f"""SELECT o.iap_id, max(d.iap_id_name) nm, max(d.iap_type2) t2, max(d.iap_price) pr, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev,
 min(o.created_at) f, max(o.created_at) l FROM v1090.ods_user_order o JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06'
 AND o.created_at>=TIMESTAMP '2026-09-04 08:00:00' AND o.created_at<TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER}
 AND d.iap_type='综合包' GROUP BY 1 ORDER BY 6 DESC""",500)
for r in rows: print('节日内' if r['iap_id'] in ids else '★未计入', r['iap_id'], r['nm'], r['t2'], r['pr'], r['u'], r['rev'], str(r['f'])[5:16], str(r['l'])[5:16])
