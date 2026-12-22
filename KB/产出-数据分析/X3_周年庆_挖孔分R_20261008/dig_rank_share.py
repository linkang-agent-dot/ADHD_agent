import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
dig="'13701','13702','13703','13704','13705','2108501',"+",".join(f"'{i}'" for i in list(range(208501,208508))+list(range(208511,208526))+[208531,208532,208533,208561,208562])
sv=m.SERVER_FILTER.replace("o.server_id","a.server_id")
q=f"""WITH sh AS (SELECT a.user_id, max(a.server_id) server_id, sum(TRY_CAST(a.change_count AS bigint)) used
  FROM v1090.ods_user_asset a WHERE a.asset_id='Item_8501001' AND a.change_type='2' AND a.partition_date BETWEEN '2026-09-27' AND '2026-10-06'
  AND a.created_at >= TIMESTAMP '2026-09-28 08:00:00' AND a.created_at < TIMESTAMP '2026-10-05 08:00:00' {sv} GROUP BY 1),
sp AS (SELECT o.user_id, sum({m.REV_EXPR}) usd FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '2026-09-28 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' AND o.iap_id IN ({dig}) GROUP BY 1),
sk AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE asset_id='Item_54001' AND change_type='1' AND partition_date>='2026-10-04'),
rl AS {m.rl_join('2026-09-27')}
SELECT sh.user_id, sh.server_id, sh.used, round(COALESCE(sp.usd,0),0) usd, CASE WHEN sk.user_id IS NOT NULL THEN 1 ELSE 0 END skin, COALESCE(rl.rb,'未分级') rb
FROM sh LEFT JOIN sp ON sh.user_id=sp.user_id LEFT JOIN sk ON sh.user_id=sk.user_id LEFT JOIN rl ON sh.user_id=rl.user_id"""
rows=m.query(q,100000)
json.dump(rows,open(sys.argv[1]+"/rank.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
rows.sort(key=lambda r:-r['used'])
for i,r in enumerate(rows[:25],1): print(i,r)
print('players',len(rows),'payers',sum(1 for r in rows if r['usd']>0),'rev',sum(r['usd'] for r in rows))
