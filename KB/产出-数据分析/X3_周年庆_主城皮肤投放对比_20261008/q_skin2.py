"""①直购皮肤包价格/成交 ②寻宝拿皮肤的人在寻宝礼包上花了多少 ③两届寻宝线整体（参与/买家/流水）。写 skin_paths.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; res = {}
res["packs"] = m.query("""SELECT o.iap_id, max(d.iap_id_name) nm, max(d.iap_price) pr, count(*) n, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev, min(o.created_at) f, max(o.created_at) l
 FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date>='2025-06-01'
 AND o.iap_id IN ('210921','210617','10039','10034') GROUP BY 1""")
CIRC_TB = "'81302','81303','81304','81305','81306','81320','81321','81322'"
ANNI_TB = "'81341','81343','81345','81347','81349','81323','81324','81325','130079','130080','130081','130082','130083'"
def owners_spend(item, t0, t1, tb, pd):
    return m.query(f"""WITH w AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE asset_id='{item}' AND change_type='1' AND partition_date BETWEEN '{pd[0]}' AND '{pd[1]}'
        AND reason_id IN ('pioneer_city_inner_reward','Mail'))
      SELECT w.user_id, round(sum(CASE WHEN o.iap_id IN ({tb}) THEN o.pay_price ELSE 0 END),0) tb_usd, round(sum(o.pay_price),0) all_usd
      FROM w LEFT JOIN v1090.ods_user_order o ON o.user_id=w.user_id AND o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{pd[0]}' AND '{pd[1]}'
        AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' GROUP BY 1 ORDER BY 2 DESC""", 500)
res["circ_inner_81081"] = owners_spend("Item_81081", "2026-07-31 08:00:00", "2026-08-31 08:00:00", CIRC_TB, ("2026-07-30", "2026-09-01"))
res["circ_rank_81152"] = owners_spend("Item_81152", "2026-07-31 08:00:00", "2026-08-31 08:00:00", CIRC_TB, ("2026-07-30", "2026-09-01"))
res["anni_inner_81157"] = owners_spend("Item_81157", "2026-09-04 08:00:00", "2026-10-08 08:00:00", ANNI_TB, ("2026-09-03", "2026-10-08"))
# 寻宝线整体：两届全服
def line(tb, t0, t1, pd):
    return m.query(f"""SELECT count(distinct o.user_id) u, round(sum(o.pay_price),0) rev, count(distinct o.server_id) srv FROM v1090.ods_user_order o
      WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{pd[0]}' AND '{pd[1]}' AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' AND o.iap_id IN ({tb})""")[0]
res["circ_line"] = line(CIRC_TB, "2026-07-31 08:00:00", "2026-08-31 08:00:00", ("2026-07-30", "2026-09-01"))
res["anni_line"] = line(ANNI_TB, "2026-09-04 08:00:00", "2026-10-08 08:00:00", ("2026-09-03", "2026-10-08"))
part = m.query("""SELECT reason_id, substr(partition_date,1,7) mon, count(distinct user_id) u FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-07-30' AND '2026-10-08'
  AND reason_id IN ('pioneer_city_inner_reward','pioneer_city_outer_reward') AND change_type='1' GROUP BY 1,2 ORDER BY 2,1""")
res["treasure_participation"] = part
json.dump(res, open(os.path.join(OUT, "skin_paths.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k, v in res.items():
    if isinstance(v, list) and v and "tb_usd" in v[0]:
        s = sorted(x["tb_usd"] for x in v); print(k, "人数", len(v), "寻宝花费 最低/中位/最高", s[0], s[len(s)//2], s[-1], "合计", sum(s), "其中0花费", sum(1 for x in s if x == 0))
    else: print(k, v)
