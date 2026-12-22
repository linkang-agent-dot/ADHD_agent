import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
S=sys.argv[1]
sig=json.load(open(S+'/levelsig.json'))
case="CASE "+" ".join(f"WHEN a.asset_id='Item_{it}' AND TRY_CAST(a.change_count AS bigint)={c} THEN {lv}" for lv,(it,c) in sig.items())+" END"
dig="'13701','13702','13703','13704','13705','2108501',"+",".join(f"'{i}'" for i in list(range(208501,208508))+list(range(208511,208526))+[208531,208532,208533,208561,208562])
sv=m.SERVER_FILTER.replace("o.server_id","a.server_id")
win="partition_date BETWEEN '2026-09-27' AND '2026-10-06'"
q=f"""WITH lv AS (SELECT a.user_id, {case} lvl, a.created_at t FROM v1090.ods_user_asset a
   WHERE a.reason_id='dig_keys_reward' AND a.change_type='1' AND a.{win} {sv}),
 u AS (SELECT user_id, max(lvl) maxlv FROM lv GROUP BY 1),
 sp AS (SELECT o.user_id, sum({m.REV_EXPR}) usd, min(o.created_at) ft FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.{win}
   AND o.created_at >= TIMESTAMP '2026-09-28 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' AND o.iap_id IN ({dig}) GROUP BY 1),
 fl AS (SELECT sp.user_id, max(lv.lvl) lv_at_first FROM sp JOIN lv ON sp.user_id=lv.user_id AND lv.t <= sp.ft GROUP BY 1),
 rl AS {m.rl_join('2026-09-27')}
SELECT u.user_id, COALESCE(u.maxlv,0) maxlv, round(COALESCE(sp.usd,0),2) usd, COALESCE(fl.lv_at_first,0) lv_first, COALESCE(rl.rb,'无付费史') rb
FROM u LEFT JOIN sp ON u.user_id=sp.user_id LEFT JOIN fl ON u.user_id=fl.user_id LEFT JOIN rl ON u.user_id=rl.user_id"""
rows=m.query(q,100000)
json.dump(rows,open(S+'/funnel.json','w',encoding='utf-8'),ensure_ascii=False,default=str)
print(len(rows), sum(1 for r in rows if r['usd']>0))
