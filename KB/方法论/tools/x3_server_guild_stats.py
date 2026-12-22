"""X3 按服列「达门槛公会数 / 其中活跃公会数 / 近30天流水 / 付费人数」——挑公会类活动灰度服用。
用法: python x3_server_guild_stats.py --end 2026-10-27 [--min-members 15] [--min-active 10]
口径: dl_guild_info_sum 近7天(is_daily=1)，成员数取窗口内最后一天 guild_member_count，活跃=7天内登录过的盟内去重人数；
      流水=ods_user_order pay_status=1 近30天 pay_price(USD)。服号以 guild 表 server_id 为准。
"""
import argparse, datetime, sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

ap = argparse.ArgumentParser()
ap.add_argument("--end", required=True, help="窗口末日 YYYY-MM-DD")
ap.add_argument("--min-members", type=int, default=15)
ap.add_argument("--min-active", type=int, default=10)
a = ap.parse_args()
end = datetime.date.fromisoformat(a.end)
d7, d30 = (end - datetime.timedelta(days=6)).isoformat(), (end - datetime.timedelta(days=29)).isoformat()
q = f"""WITH g AS (
  SELECT guild_id, max(server_id) s, max_by(guild_member_count, partition_date) members, count(DISTINCT user_id) act7
  FROM iceberg.v1090.dl_guild_info_sum WHERE partition_date BETWEEN '{d7}' AND '{a.end}' AND is_daily=1 GROUP BY 1),
gs AS (SELECT s, sum(CASE WHEN members>={a.min_members} THEN 1 ELSE 0 END) q,
  sum(CASE WHEN members>={a.min_members} AND act7>={a.min_active} THEN 1 ELSE 0 END) act FROM g GROUP BY 1),
p AS (SELECT server_id s, sum(pay_price) rev, count(DISTINCT user_id) payers FROM v1090.ods_user_order
  WHERE pay_status=1 AND partition_date BETWEEN '{d30}' AND '{a.end}' GROUP BY 1)
SELECT gs.s, gs.q, gs.act, round(p.rev) rev30, p.payers FROM gs LEFT JOIN p ON CAST(gs.s AS varchar)=CAST(p.s AS varchar) ORDER BY gs.s"""
print("服\t达门槛盟\t活跃盟\t30天流水$\t付费人数")
for x in execute_sql(q, "TRINO_HF"):
    print(f"{x['s']}\t{x['q']}\t{x['act']}\t{x['rev30']}\t{x['payers']}")
