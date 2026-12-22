from common import *
import json
out={}
for d,rd in [('2026-09-03','2026-09-03'),('2026-10-18','2026-10-18'),('2026-10-24','2026-10-18'),('2026-11-04','2026-10-18')]:
    r=q(f"""WITH b AS (SELECT user_id, TRY_CAST(balance AS bigint) bal FROM v1090.dl_active_user_asset_balance_d WHERE partition_date='{d}' AND asset_id='Item_1202'),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{rd}')
SELECT COALESCE(rl.rlevel,'none') rl, count_if(b.bal>0) holders, sum(b.bal) bal, approx_percentile(b.bal,0.5) p50, approx_percentile(b.bal,0.9) p90
FROM b LEFT JOIN rl ON b.user_id=rl.user_id GROUP BY 1""")
    print(d,r); out[d]=r
json.dump(out,open('bal.json','w',encoding='utf-8'),ensure_ascii=False,default=str)
