"""探路：万圣窗口内兑换类消耗（activity_exchange / shopitem_buy_item）按 货币×兑换店 汇总，定兑换店清单。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
sfa = m.SERVER_FILTER.replace("o.server_id", "a.server_id")
rows = m.query(f"""SELECT a.reason_id, split_part(a.reason_sub_id,'_',1) shop, a.asset_id, count(distinct a.user_id) u, sum(a.change_count) amt, count(distinct a.reason_sub_id) slots
FROM v1090.ods_user_asset a WHERE a.partition_date BETWEEN '2026-10-15' AND '2026-11-09'
AND a.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND a.created_at < TIMESTAMP '2026-11-09 08:00:00'
AND a.change_type='2' AND a.reason_id IN ('activity_exchange','shopitem_buy_item') {sfa} GROUP BY 1,2,3 ORDER BY 4 DESC""", 2000)
print(len(rows))
for r in rows[:80]: print(r)
