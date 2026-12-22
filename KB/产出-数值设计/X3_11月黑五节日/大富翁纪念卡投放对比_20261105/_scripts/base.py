from common import *
import json
CFG={ # card: (AO, main, tail, packs4/5/6, rdate, fest)
 85:(101349,134900,134911,(2801044,2801045,2801046),'2026-09-03','周年W2'),
 87:(101350,135000,135011,(2801055,2801056,2801057),'2026-09-03','周年W3'),
 90:(101348,134801,134812,(2801033,2801034,2801035),'2026-09-03','周年W1'),
 91:(101351,135110,135111,(2801066,2801067,2801068),'2026-09-03','周年W4'),
 93:(101353,135310,135311,(2801104,2801105,2801106),'2026-10-18','万圣P1'),
 94:(101354,135410,135411,(2801110,2801111,2801112),'2026-10-18','万圣P2'),
 95:(101355,135510,135511,(2801116,2801117,2801118),'2026-10-18','万圣P3'),
 96:(101356,135610,135611,(2801122,2801123,2801124),'2026-10-18','万圣P4'),
}
def sql_for(card):
    ao,mn,tl,(p4,p5,p6),rd,_=CFG[card]
    M=f"'{ao}_{mn}'"; T=f"'{ao}_{tl}'"
    return f"""
WITH c AS (
 SELECT user_id, reason_id, reason_sub_id, TRY_CAST(change_count AS bigint) n, created_at
 FROM v1090.ods_user_asset
 WHERE asset_id='Item_{180000+card}' AND change_type='1' AND partition_date>='2026-08-25'),
s AS (SELECT *, sum(n) OVER (PARTITION BY user_id ORDER BY created_at, n ROWS UNBOUNDED PRECEDING) cum FROM c),
u AS (
 SELECT user_id,
  sum(CASE WHEN reason_id='activity_reward' AND n>=2 THEN n ELSE 0 END) stage,
  sum(CASE WHEN reason_id='activity_reward' AND n=1 THEN 1 ELSE 0 END) puzzle,
  sum(CASE WHEN reason_id='item_op_activity_unclaimed_reward' THEN n ELSE 0 END) unclaimed,
  sum(CASE WHEN reason_sub_id='{p4}' THEN n ELSE 0 END) k4,
  sum(CASE WHEN reason_sub_id='{p5}' THEN n ELSE 0 END) k5,
  sum(CASE WHEN reason_sub_id='{p6}' THEN n ELSE 0 END) k6,
  sum(CASE WHEN reason_sub_id={M} THEN n ELSE 0 END) exm,
  sum(CASE WHEN reason_sub_id={T} THEN n ELSE 0 END) ext,
  sum(n) tot,
  sum(CASE WHEN reason_id='activity_exchange' THEN greatest(0, cum - greatest(cum-n,20)) ELSE 0 END) exw,
  sum(CASE WHEN reason_id<>'activity_exchange' THEN greatest(0, cum - greatest(cum-n,20)) ELSE 0 END) othw
 FROM s GROUP BY 1),
k AS (
 SELECT user_id,
  sum(CASE WHEN reason_sub_id IN ({M},{T}) THEN TRY_CAST(change_count AS bigint) ELSE 0 END) coin_card,
  sum(TRY_CAST(change_count AS bigint)) coin_all
 FROM v1090.ods_user_asset
 WHERE asset_id='Item_1202' AND change_type='2' AND reason_id='activity_exchange'
   AND split_part(reason_sub_id,'_',1)='{ao}' AND partition_date>='2026-08-25'
 GROUP BY 1),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info
 WHERE game_cd=1090 AND partition_date=(SELECT max(partition_date) FROM v1090.dl_user_rlevel_all_info WHERE partition_date<='{rd}'))
SELECT u.*, COALESCE(k.coin_card,0) coin_card, COALESCE(k.coin_all,0) coin_all, COALESCE(rl.rlevel,'none') rl
FROM u LEFT JOIN k ON u.user_id=k.user_id LEFT JOIN rl ON u.user_id=rl.user_id
"""
if __name__=='__main__':
    import sys
    out={}
    for card in CFG:
        r=q(sql_for(card))
        print(card, len(r) if isinstance(r,list) else r, flush=True)
        out[card]=r
    json.dump(out,open('base.json','w',encoding='utf-8'),ensure_ascii=False,default=str)
    open('base_sql_example.sql','w',encoding='utf-8').write(sql_for(90))
