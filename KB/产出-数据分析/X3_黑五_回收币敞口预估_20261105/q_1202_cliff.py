import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
# 各期最后一期结束日（回收流水首日）前后：尼罗102810 09-14 / 周年W4 102809 10-05(R1) 10-23(R2) / 早期 08-27
days=['2026-08-26','2026-08-28','2026-09-13','2026-09-15','2026-10-04','2026-10-06','2026-10-22','2026-10-24','2026-11-04']
r=execute_sql("SELECT partition_date, count(DISTINCT user_id) holders, sum(balance) total FROM v1090.dl_active_user_asset_balance_d WHERE asset_id='Item_1202' AND balance>0 AND partition_date IN (%s) GROUP BY 1 ORDER BY 1" % ','.join("'%s'"%x for x in days),'TRINO_HF')
json.dump(r,open('gt_1202_cliff.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for x in r: print(x)
