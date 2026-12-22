"""扭蛋：按免费获得的节日扭蛋币(Item_1211, reason=activity_reward)分档，看各档付费转化（买扭蛋券礼包 / 任何礼包拿到高级券 1212）。
马戏(07-31~08-14) / 周年 W2(09-14~09-21) / 周年 W4(09-28~10-05)，全服。写 g_conv.json。
周年扭蛋券包 = 节日 13042-44 + 常驻 13034-38（常驻包只在扭蛋开放期有成交，10-08 核实，计入扭蛋线）。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
gt = json.load(open(os.path.join(OUT, "..", "gt.json"), encoding="utf-8"))
circ_packs = [k for k, v in gt["circus_pack_module"].items() if v == "扭蛋券礼包"]
W = {"马戏": ("2026-07-31 08:00:00", "2026-08-14 08:00:00", "2026-07-30", "2026-08-15", circ_packs),
     "周年W2": ("2026-09-14 08:00:00", "2026-09-21 08:00:00", "2026-09-13", "2026-09-22", ["13034", "13035", "13036", "13037", "13038", "13042", "13043", "13044"]),
     "周年W4": ("2026-09-28 08:00:00", "2026-10-05 08:00:00", "2026-09-27", "2026-10-06", ["13034", "13035", "13036", "13037", "13038", "13042", "13043", "13044"])}
BIN = ("CASE WHEN c<50 THEN 'a.<50' WHEN c<100 THEN 'b.50-99' WHEN c<150 THEN 'c.100-149' WHEN c<200 THEN 'd.150-199' "
       "WHEN c<300 THEN 'e.200-299' ELSE 'f.300+' END")
res = {"circus_packs": circ_packs}
for k, (a, b, pa, pb, packs) in W.items():
    inl = ",".join(f"'{x}'" for x in packs)
    res[k] = m.query(f"""WITH coin AS (SELECT user_id, sum(TRY_CAST(change_count AS bigint)) c FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '{pa}' AND '{pb}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}'
        AND asset_id='Item_1211' AND change_type='1' AND reason_id='activity_reward' GROUP BY 1),
      tk AS (SELECT user_id, sum(TRY_CAST(change_count AS bigint)) t FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '{pa}' AND '{pb}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}'
        AND asset_id='Item_1212' AND change_type='1' AND reason_id='buy_gift' GROUP BY 1),
      pk AS (SELECT user_id, sum(pay_price) s, count(*) n FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0
        AND partition_date BETWEEN '{pa}' AND '{pb}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND iap_id IN ({inl}) GROUP BY 1),
      allpay AS (SELECT DISTINCT user_id FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0
        AND partition_date BETWEEN '{pa}' AND '{pb}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}')
      SELECT {BIN} bin, count(*) users, round(avg(coin.c),0) avg_coin,
        sum(CASE WHEN ap.user_id IS NOT NULL THEN 1 ELSE 0 END) payers_any,
        sum(CASE WHEN pk.user_id IS NOT NULL THEN 1 ELSE 0 END) buy_pack, round(sum(COALESCE(pk.s,0)),0) pack_rev, sum(COALESCE(pk.n,0)) pack_orders,
        sum(CASE WHEN tk.user_id IS NOT NULL THEN 1 ELSE 0 END) got_ticket
      FROM coin LEFT JOIN pk ON coin.user_id=pk.user_id LEFT JOIN tk ON coin.user_id=tk.user_id LEFT JOIN allpay ap ON coin.user_id=ap.user_id
      GROUP BY 1 ORDER BY 1""", 50)
json.dump(res, open(os.path.join(OUT, "g_conv.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k in W:
    print("==", k, "| 档 | 人数 | 人均币 | 本期有付费 | 买扭蛋券包 | 买包率(占有付费) | 包流水 | 拿到高级券")
    for r in res[k]:
        print(f"  {r['bin']} | {r['users']} | {r['avg_coin']} | {r['payers_any']} | {r['buy_pack']} | {r['buy_pack']/max(r['payers_any'],1):.1%} | {r['pack_rev']} | {r['got_ticket']}")
