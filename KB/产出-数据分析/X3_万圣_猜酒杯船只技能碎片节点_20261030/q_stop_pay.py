# 按玩家最高通关数分桶：人数 / 窗口内付费人数 / 付费额（全游戏付费，10-26 起，sum(pay_price) pay_status=1）
import json, subprocess, sys
Q = """
WITH clr AS (
  SELECT server_id, user_id, created_at FROM v1090.ods_user_asset
  WHERE partition_date >= '2026-10-26' AND change_type='1' AND reason_id='wine_cup_reward'
    AND asset_id NOT IN ('Item_9201003','Item_9201002') GROUP BY 1,2,3
), mx AS (SELECT server_id, user_id, count(*) lv FROM clr GROUP BY 1,2),
pay AS (
  SELECT cast(server_id as varchar) server_id, cast(user_id as varchar) user_id, sum(pay_price) usd
  FROM v1090.ods_user_order WHERE partition_date >= '2026-10-26' AND pay_status=1 GROUP BY 1,2
)
SELECT CASE WHEN lv<=29 THEN 'L01-29' WHEN lv<=32 THEN 'L30-32' WHEN lv<=37 THEN 'L33-37' ELSE 'L38+' END b,
  count(*) users, sum(CASE WHEN p.usd>0 THEN 1 ELSE 0 END) payers, round(sum(coalesce(p.usd,0)),0) usd
FROM mx LEFT JOIN pay p ON cast(mx.server_id as varchar)=p.server_id AND cast(mx.user_id as varchar)=p.user_id
GROUP BY 1 ORDER BY 1
"""
r = subprocess.run([sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py',
    '--datasource','TRINO_HF','--limit','50','--sql',Q], capture_output=True, text=True, encoding='utf-8')
s = r.stdout; d = json.loads(s[s.index('{'):]) if '{' in s else {'data': s + r.stderr}
json.dump(d['data'], open('stop_pay.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(d['data'])
