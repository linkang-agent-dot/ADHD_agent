# 同 q_voyage_p1.py，付费分组改为：窗口内买过大富翁P1 成就礼包/存钱罐等本活动包(dim_iap 名含「夜玫瑰」或 iap 2801%)；另给 5 格一桶便于看节点附近
import json, subprocess, sys
Q = """
WITH dice AS (
  SELECT server_id, user_id, sum(change_count) n
  FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-10-19' AND '2026-10-24'
    AND created_at >= TIMESTAMP '2026-10-19 08:00:00' AND created_at < TIMESTAMP '2026-10-24 08:00:00'
    AND asset_id IN ('Item_1057','Item_1058') AND change_type='2' AND reason_id='activity_voyage'
  GROUP BY 1,2
), paid AS (
  SELECT server_id, user_id, 1 p
  FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-10-19' AND '2026-10-24'
    AND created_at >= TIMESTAMP '2026-10-19 08:00:00' AND created_at < TIMESTAMP '2026-10-24 08:00:00'
    AND change_type='1' AND reason_id='buy_gift' AND reason_sub_id LIKE '28011%'
  GROUP BY 1,2
)
SELECT least(cast(floor(d.n/5) AS integer)*5, 3000) AS b, coalesce(p.p,0) AS paid, count(*) AS users
FROM dice d LEFT JOIN paid p ON d.server_id=p.server_id AND d.user_id=p.user_id
GROUP BY 1,2 ORDER BY 1,2
"""
r = subprocess.run([sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py',
    '--datasource','TRINO_HF','--limit','2000','--sql',Q], capture_output=True, text=True, encoding='utf-8')
d = json.loads(r.stdout[r.stdout.index('{'):])
json.dump(d['data'], open('p1_dice_hist5_paid.json','w',encoding='utf-8'), ensure_ascii=False, indent=0)
print('rows', d['row_count'], 'paid users', sum(x['users'] for x in d['data'] if x['paid']==1))
