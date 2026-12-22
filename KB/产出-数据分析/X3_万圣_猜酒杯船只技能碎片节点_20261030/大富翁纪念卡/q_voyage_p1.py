# 万圣大富翁P1 夜玫瑰(102811) 首轮 97 服窗口 10-19 08:00~10-24 08:00(北京)
# 阶段奖励 NeedTime = voyageData.totalCount = 累计掷骰数(普通1057+精准1058, reason activity_voyage)，见 ActivityMeta.Voyage.cs:625
# 输出: 每个玩家窗口内累计掷骰数(10 个一桶) × 是否买过骰子(buy_gift 获得 1057/1058)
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
    AND asset_id IN ('Item_1057','Item_1058') AND change_type='1' AND reason_id='buy_gift'
  GROUP BY 1,2
)
SELECT least(cast(floor(d.n/10) AS integer)*10, 3000) AS b, coalesce(p.p,0) AS paid, count(*) AS users
FROM dice d LEFT JOIN paid p ON d.server_id=p.server_id AND d.user_id=p.user_id
GROUP BY 1,2 ORDER BY 1,2
"""
r = subprocess.run([sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py',
    '--datasource','TRINO_HF','--limit','1000','--sql',Q], capture_output=True, text=True, encoding='utf-8')
d = json.loads(r.stdout[r.stdout.index('{'):])
json.dump(d['data'], open('p1_dice_hist.json','w',encoding='utf-8'), ensure_ascii=False, indent=0)
print('rows', d['row_count'])
