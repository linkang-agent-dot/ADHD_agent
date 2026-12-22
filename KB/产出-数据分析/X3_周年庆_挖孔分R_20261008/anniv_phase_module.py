import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
ids, mod = m.load_festival_packs()
case = "CASE " + " ".join(f"WHEN o.iap_id='{p}' THEN '{mod[p]}'" for p in ids) + " ELSE NULL END"
inl=",".join(f"'{p}'" for p in ids)
ph="CASE WHEN o.created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 'P1' WHEN o.created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 'P2' WHEN o.created_at < TIMESTAMP '2026-09-28 08:00:00' THEN 'P3' ELSE 'P4' END"
inner=f"SELECT {ph} ph, CASE WHEN o.iap_id IN ({inl}) THEN {case} END md, o.user_id uid, {m.REV_EXPR} r FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06' AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER}"
q1=f"SELECT ph, md, count(distinct uid) u, round(sum(r),0) rev FROM ({inner}) t WHERE md IS NOT NULL GROUP BY ph, md"
q2=f"SELECT ph, count(distinct uid) u, round(sum(r),0) rev, count(distinct CASE WHEN md IS NOT NULL THEN uid END) fu, round(sum(CASE WHEN md IS NOT NULL THEN r ELSE 0 END),0) frev FROM ({inner}) t GROUP BY ROLLUP(ph)"
out={"mod":m.query(q1,5000),"ph":m.query(q2)}
json.dump(out,open(sys.argv[1]+"/phase.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(out["mod"]),out["ph"])
