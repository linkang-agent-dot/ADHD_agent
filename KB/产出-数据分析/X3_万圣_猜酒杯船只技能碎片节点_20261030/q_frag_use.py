# 集结号碎片(Item_55014)：猜酒杯发放量分桶 × 是否合成/升级；另查 10-26 前是否已有存量消耗（老玩家早有该技能）
import json, subprocess, sys
Q = """
WITH g AS (
  SELECT server_id, user_id,
    sum(CASE WHEN change_type='1' AND reason_id='wine_cup_reward' AND partition_date>='2026-10-26' THEN change_count ELSE 0 END) got,
    sum(CASE WHEN change_type='2' AND reason_id='ship_assembly_skill_composed' AND partition_date>='2026-10-26' THEN change_count ELSE 0 END) comp,
    sum(CASE WHEN change_type='2' AND reason_id='ship_assembly_skill_upgrade' AND partition_date>='2026-10-26' THEN change_count ELSE 0 END) upg,
    sum(CASE WHEN change_type='1' AND partition_date<'2026-10-26' THEN change_count ELSE 0 END) got_before,
    sum(CASE WHEN change_type='2' AND partition_date<'2026-10-26' THEN change_count ELSE 0 END) used_before
  FROM v1090.ods_user_asset
  WHERE asset_id='Item_55014' AND partition_date>='2025-01-01'
  GROUP BY 1,2
)
SELECT got, count(*) users,
  sum(CASE WHEN comp>0 THEN 1 ELSE 0 END) composed_users,
  sum(CASE WHEN upg>0 THEN 1 ELSE 0 END) upgraded_users,
  sum(CASE WHEN comp+upg>0 THEN 1 ELSE 0 END) any_use,
  sum(comp) comp_n, sum(upg) upg_n,
  sum(CASE WHEN got_before>0 OR used_before>0 THEN 1 ELSE 0 END) had_before
FROM g GROUP BY 1 ORDER BY 1
"""
r = subprocess.run([sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py',
    '--datasource','TRINO_HF','--limit','500','--sql',Q], capture_output=True, text=True, encoding='utf-8')
d = json.loads(r.stdout[r.stdout.index('{'):])
json.dump(d['data'], open('frag_use.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
for x in d['data']: print(x)
