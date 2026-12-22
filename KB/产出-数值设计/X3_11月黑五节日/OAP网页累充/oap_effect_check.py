"""OAP 网页累充效果/到账速查（11-23 首日用）。用法: python oap_effect_check.py [日期 YYYY-MM-DD] [起始小时(北京)=8]
口径坑:
- ods_user_asset.created_at / partition_date = 北京时间(time_zone_name=Asia/Shanghai)，表 Pack__OapTopUp 窗口是 UTC。
- 网页买金砖 = asset_id='Item_1700' reason_id='web_charge'；1050金砖≈$9.99(含5%赠送)。
- 周一北京08:00(UTC日切)本来就有一波网页买币高峰 ⇒ 只能和往期同星期几同时段比，别和7日均比。
- 返利到账 = Item_1700 入账里除 web_charge/inner_charge 外的 reason；为0且已有人买过 ⇒ 先查控制台活动是否启用/钉钉 blocked 告警。
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
day = sys.argv[1] if len(sys.argv) > 1 else None
h0 = int(sys.argv[2]) if len(sys.argv) > 2 else 8
if not day:
    day = execute_sql("SELECT max(partition_date) d FROM v1090.ods_user_asset WHERE partition_date>=cast(current_date - interval '2' day as varchar) AND reason_id='web_charge'", "TRINO_HF")[0]["d"]
mx = execute_sql(f"SELECT max(created_at) m FROM v1090.ods_user_asset WHERE partition_date='{day}' AND asset_id='Item_1700' AND reason_id='web_charge'", "TRINO_HF")[0]["m"]
h1 = int(mx[11:13])
print(f"day={day} 数据到 {mx}，对比时段 北京{h0}:00~{h1}:00")
for r in execute_sql(f"""SELECT partition_date d, day_of_week(date(partition_date)) dow,
 count(DISTINCT user_id) u, count(*) n, round(sum(CAST(change_count AS double))/105,0) usd
FROM v1090.ods_user_asset WHERE partition_date BETWEEN cast(date '{day}' - interval '21' day as varchar) AND '{day}'
 AND change_type='1' AND asset_id='Item_1700' AND reason_id='web_charge' AND hour(created_at)>={h0} AND hour(created_at)<{h1}
GROUP BY 1 ORDER BY 1""", "TRINO_HF"):
    print(r, "<= 同星期几" if r["dow"] == execute_sql(f"SELECT day_of_week(date '{day}') w","TRINO_HF")[0]["w"] else "")
print("--- Item_1700 入账 reason（返利是否到账）")
for r in execute_sql(f"""SELECT reason_id, count(*) n, count(DISTINCT user_id) u, sum(CAST(change_count AS double)) s
FROM v1090.ods_user_asset WHERE partition_date='{day}' AND asset_id='Item_1700' AND change_type='1' AND hour(created_at)>={h0} GROUP BY 1 ORDER BY n DESC""", "TRINO_HF"):
    print(r)
