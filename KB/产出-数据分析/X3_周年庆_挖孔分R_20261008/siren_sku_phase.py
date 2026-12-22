import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
ph=("CASE WHEN o.created_at < TIMESTAMP '2026-09-04 08:00:00' THEN 'P0' WHEN o.created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 'P1' "
    "WHEN o.created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 'P2' WHEN o.created_at < TIMESTAMP '2026-09-28 08:00:00' THEN 'P3' ELSE 'P4' END")
inner=f"""SELECT {ph} ph, o.iap_id, d.iap_id_name nm, d.iap_type2 t2, d.iap_price pr, o.user_id uid, {m.REV_EXPR} r
FROM v1090.ods_user_order o JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
WHERE o.pay_status=1 AND d.iap_type='海妖' AND o.partition_date BETWEEN '2026-08-03' AND '2026-10-06'
AND o.created_at >= TIMESTAMP '2026-08-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER}"""
q1=f"SELECT ph, iap_id, nm, t2, pr, count(distinct uid) u, count(*) n, round(sum(r),0) rev FROM ({inner}) t GROUP BY 1,2,3,4,5"
q2=f"SELECT CASE WHEN ph='P0' THEN 'pre' ELSE 'anniv' END w, count(distinct uid) u, round(sum(r),0) rev FROM ({inner}) t GROUP BY 1"
q3=f"""SELECT CASE WHEN o.created_at < TIMESTAMP '2026-09-04 08:00:00' THEN 'pre' ELSE 'anniv' END w, count(distinct o.user_id) u, round(sum({m.REV_EXPR}),0) rev
FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-08-03' AND '2026-10-06'
AND o.created_at >= TIMESTAMP '2026-08-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER} GROUP BY 1"""
out={"sku":m.query(q1,5000),"siren":m.query(q2),"all":m.query(q3)}
json.dump(out,open(sys.argv[1]+"/siren.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(out["sku"]),out["siren"],out["all"])
