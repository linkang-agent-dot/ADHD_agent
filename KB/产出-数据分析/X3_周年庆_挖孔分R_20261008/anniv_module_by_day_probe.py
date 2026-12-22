import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
ids, mod = m.load_festival_packs()
case = "CASE " + " ".join(f"WHEN o.iap_id='{p}' THEN '{mod[p]}'" for p in ids) + " END"
utcd="date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d')"
inl=",".join(f"'{p}'" for p in ids)
sql=f"""SELECT {case} md, {utcd} d, round(sum({m.REV_EXPR}),0) rev, max(o.created_at) last_ts
FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-08'
AND {utcd} BETWEEN '2026-09-28' AND '2026-10-07' AND o.iap_id IN ({inl}) {m.SERVER_FILTER} GROUP BY 1,2"""
rows=m.query(sql, 5000)
days=[f"2026-09-{d}" for d in (28,29,30)]+[f"2026-10-0{d}" for d in range(1,8)]
tab={}; last={}
for r in rows:
    tab.setdefault(r['md'],{})[r['d']]=r['rev']; last[r['md']]=max(last.get(r['md'],''),r['last_ts'])
print("模块 | "+" ".join(d[5:] for d in days)+" | 最后成交(北京)")
for md in sorted(tab,key=lambda k:-sum(tab[k].values())):
    print(md,"|"," ".join(f"{int(tab[md].get(d,0)):>5}" for d in days),"|",last[md][:16])
