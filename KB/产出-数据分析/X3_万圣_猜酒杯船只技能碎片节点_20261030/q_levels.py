# 猜酒杯逐玩家通关数：wine_cup_reward 里去掉挂机币(9201003)和阈值放大镜(9201002)后，每个不同发放秒=通过一关
import json, subprocess, sys
Q = """
WITH clr AS (
  SELECT server_id, user_id, created_at
  FROM v1090.ods_user_asset
  WHERE partition_date >= '2026-10-26' AND change_type='1' AND reason_id='wine_cup_reward'
    AND asset_id NOT IN ('Item_9201003','Item_9201002')
  GROUP BY 1,2,3
), lv AS (
  SELECT server_id, user_id, created_at,
         row_number() OVER (PARTITION BY server_id, user_id ORDER BY created_at) AS lvl
  FROM clr
)
SELECT lvl, count(*) AS users,
       approx_percentile(date_diff('second', prev, created_at), 0.5) AS med_gap_s
FROM (SELECT *, lag(created_at) OVER (PARTITION BY server_id, user_id ORDER BY created_at) AS prev FROM lv)
GROUP BY 1 ORDER BY 1
"""
r = subprocess.run([sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py',
    '--datasource','TRINO_HF','--limit','500','--sql',Q], capture_output=True, text=True, encoding='utf-8')
d = json.loads(r.stdout[r.stdout.index('{'):])
json.dump(d['data'], open('levels.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(d['row_count'])
