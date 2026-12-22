# 猜酒杯纪念卡 180110「窖藏盛宴」：逐玩家 关卡获得 / 礼包获得 / 使用，按累计张数折成卡等级（1/3/6/12/20/20 → 累计 1/4/10/22/42/62）
import json, subprocess, sys
Q = """
WITH u AS (
  SELECT server_id, user_id,
    sum(CASE WHEN change_type='1' AND reason_id='wine_cup_reward' THEN change_count ELSE 0 END) lv_got,
    sum(CASE WHEN change_type='1' AND reason_id='buy_gift' THEN change_count ELSE 0 END) pack_got,
    sum(CASE WHEN change_type='2' AND reason_id='use_item' THEN change_count ELSE 0 END) used
  FROM v1090.ods_user_asset
  WHERE asset_id='Item_180110' AND partition_date>='2026-10-26'
  GROUP BY 1,2
)
SELECT lv_got+pack_got AS total, CASE WHEN pack_got>0 THEN 1 ELSE 0 END bought,
  count(*) users, sum(used) used, sum(lv_got+pack_got) got
FROM u GROUP BY 1,2 ORDER BY 2,1
"""
Q2 = """
SELECT reason_sub_id, count(distinct user_id) u, sum(change_count) n
FROM v1090.ods_user_asset
WHERE asset_id='Item_180110' AND partition_date>='2026-10-26' AND reason_id='buy_gift' AND change_type='1'
GROUP BY 1 ORDER BY 2 DESC
"""
out = {}
for k, q in (('dist', Q), ('packs', Q2)):
    r = subprocess.run([sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py',
        '--datasource','TRINO_HF','--limit','500','--sql',q], capture_output=True, text=True, encoding='utf-8')
    d = json.loads(r.stdout[r.stdout.index('{'):]); out[k] = d['data']; print(k, d['row_count'])
json.dump(out, open(r'纪念卡\card.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
