from common import *
import json
AOS=['101348','101349','101350','101351','101353','101354','101355','101356']
out={}
for ao in AOS:
    rd='2026-10-18' if ao>='101353' else '2026-09-03'
    r=q(f"""WITH x AS (SELECT a.user_id, split_part(a.reason_sub_id,'_',2) pos, TRY_CAST(a.change_count AS bigint) amt
 FROM v1090.ods_user_asset a WHERE a.asset_id='Item_1202' AND a.change_type='2' AND a.reason_id='activity_exchange' AND a.partition_date>='2026-08-25'
 AND split_part(a.reason_sub_id,'_',1)='{ao}'),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{rd}')
SELECT x.pos, COALESCE(rl.rlevel,'none') rl, count(distinct x.user_id) u, sum(x.amt) amt, count(*) tx
FROM x LEFT JOIN rl ON x.user_id=rl.user_id GROUP BY 1,2""")
    print(ao,len(r)); out[ao]=r
json.dump(out,open('coin2.json','w',encoding='utf-8'),ensure_ascii=False,default=str)
