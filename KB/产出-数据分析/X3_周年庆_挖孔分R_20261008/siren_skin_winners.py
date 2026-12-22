import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
dig="'13701','13702','13703','13704','13705','2108501',"+",".join(f"'{i}'" for i in list(range(208501,208508))+list(range(208511,208526))+[208531,208532,208533,208561,208562])
q=f"""WITH w AS (SELECT DISTINCT user_id, server_id FROM v1090.ods_user_asset WHERE asset_id='Item_54001' AND change_type='1' AND partition_date>='2026-10-04'),
sp AS (SELECT o.user_id, sum({m.REV_EXPR}) dig_usd FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-27' AND '2026-10-06' AND o.iap_id IN ({dig}) GROUP BY 1),
rl AS {m.rl_join('2026-09-27')}
SELECT w.user_id, w.server_id, COALESCE(rl.rb,'未分级') rb, round(COALESCE(sp.dig_usd,0),0) dig_usd FROM w LEFT JOIN sp ON w.user_id=sp.user_id LEFT JOIN rl ON w.user_id=rl.user_id ORDER BY 4 DESC"""
for r in m.query(q): print(r)
q2="""SELECT count(distinct user_id) u FROM v1090.ods_user_asset WHERE asset_id IN ('Item_8501001') AND change_type='2' AND partition_date BETWEEN '2026-09-27' AND '2026-10-06' """+m.SERVER_FILTER.replace("o.server_id","server_id")
print('dig_players(用过铲子)', m.query(q2))
