r"""X3 各 R 级每日钻石消耗「花在哪」：2026-10-14~10-27（UTC 日），只取 14 天里有钻石流水 ≥10 天的人，口径同 compute_diamond_flow.py。
剔除 reason_id='cfg:apply:recycle'（10-27 万圣勋章多补的配置扣回，不是玩家主动消耗）。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute_diamond_spend_by_reason.py <本目录>"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
D0, D1, ASOF = "2026-10-14", "2026-10-27", "2026-10-13"
sql = f"""
WITH act AS (
  SELECT user_id, count(distinct partition_date) days FROM v1090.ods_user_asset
  WHERE asset_id='Item_1002' AND partition_date BETWEEN '{D0}' AND '{D1}'
  GROUP BY user_id HAVING count(distinct partition_date) >= 10),
sp AS (
  SELECT a.user_id, CASE WHEN a.reason_id='shopitem_buy_item' THEN 'shop_'||split_part(a.reason_sub_id,'_',1) ELSE a.reason_id END rsn,
    sum(abs(TRY_CAST(a.change_count AS DOUBLE))) amt
  FROM v1090.ods_user_asset a JOIN act ON a.user_id=act.user_id
  WHERE a.asset_id='Item_1002' AND a.change_type='2' AND a.partition_date BETWEEN '{D0}' AND '{D1}' AND a.reason_id<>'cfg:apply:recycle'
  GROUP BY 1,2),
rb AS (SELECT act.user_id, act.days, {m.RCLASS.replace('o.','act.')} rb
  FROM act LEFT JOIN {m.rl_join(ASOF)} rl ON act.user_id=rl.user_id LEFT JOIN {m.ltv_join(ASOF)} lt ON act.user_id=lt.user_id),
nrb AS (SELECT rb, count(*) n FROM rb GROUP BY 1)
SELECT rb.rb, sp.rsn, count(distinct sp.user_id) users, sum(sp.amt) total, max(nrb.n) n_rb, sum(sp.amt)/14.0/max(nrb.n) per_user_day
FROM sp JOIN rb ON sp.user_id=rb.user_id JOIN nrb ON nrb.rb=rb.rb GROUP BY 1,2"""
rows = m.query(sql)
json.dump({"window": [D0, D1], "asof": ASOF, "rows": rows}, open(os.path.join(OUT, "diamond_spend_by_reason.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(len(rows))
