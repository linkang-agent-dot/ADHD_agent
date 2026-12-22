"""大富翁四期罗盘（骰子 Item_1057）供给：按期、按渠道的获得量 / 人均，以及消耗量。验证「W2~W4 砍数值」是不是砍在骰子供给上。写 h_dice.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
P = {"W1 凌霜": ("2026-09-07 08:00:00", "2026-09-14 08:00:00"), "W2 赛米拉": ("2026-09-16 08:00:00", "2026-09-21 08:00:00"),
     "W3 柳柳": ("2026-09-21 08:00:00", "2026-09-28 08:00:00"), "W4 海盗": ("2026-09-28 08:00:00", "2026-10-05 08:00:00")}
sfa = m.SERVER_FILTER.replace("o.server_id", "a.server_id"); res = {}
for k, (a, b) in P.items():
    res[k] = m.query(f"""SELECT a.change_type ct, CASE WHEN a.reason_id='buy_gift' THEN 'buy_gift' ELSE a.reason_id END rid, count(distinct a.user_id) u, sum(TRY_CAST(a.change_count AS bigint)) q
      FROM v1090.ods_user_asset a WHERE a.asset_id='Item_1057' AND a.partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND a.created_at >= TIMESTAMP '{a}' AND a.created_at < TIMESTAMP '{b}' {sfa}
      GROUP BY 1,2 ORDER BY 1,4 DESC""", 200)
json.dump(res, open(os.path.join(OUT, "h_dice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k, v in res.items():
    print("==", k)
    for r in v[:9]: print(f"   {'获得' if r['ct']=='1' else '消耗'} {r['rid']}: {r['u']} 人 {r['q']:,}")
