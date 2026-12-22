"""网页买金砖按「北京08:00~次日08:00」逐日对比。用法: python oap_day_compare.py 2026-11-16 2026-11-21 2026-11-22 2026-11-23
☠周一08:00固定冲高(周一比周末天然+30~40%)，判活动增量要比上周同星期几，别只比前两天。"""
import sys, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
for d0 in sys.argv[1:]:
    d1 = (dt.date.fromisoformat(d0) + dt.timedelta(days=1)).isoformat()
    r = execute_sql(f"""SELECT count(distinct user_id) u, count(*) n, sum(CAST(change_count AS bigint)) g FROM v1090.ods_user_asset
    WHERE partition_date IN ('{d0}','{d1}') AND asset_id='Item_1700' AND reason_id='web_charge' AND change_type='1'
    AND created_at>=TIMESTAMP '{d0} 08:00:00' AND created_at<TIMESTAMP '{d1} 08:00:00'""", "TRINO_HF")[0]
    print(d0, dt.date.fromisoformat(d0).strftime('%a'), f"人{r['u']} 单{r['n']} 金砖{r['g']:,}")
