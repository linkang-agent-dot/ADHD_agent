"""3735 黑五特惠深挖（12-08 用户：「没回归的是老虎机和黑五特惠礼包」）→ gt.json 的 sp3735x。
① 每期 × R 级（11-12 快照）买家 / 收入；② 买过几期（1/2/3）；③ 与同周星璃老虎机买家重叠（期中诊断说 3735 分走超R，这里按整期验）；
④ 只买 3735、没买其他节日包的人数（是否拉来新节日买家）。节日包清单 / 模块归属 = gt.json pack_module。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
OUT = sys.argv[1]; gtp = os.path.join(OUT, "gt.json"); gt = json.load(open(gtp, encoding="utf-8"))
V = "o.pay_status=1 AND o.actual_charge > 0"; SF = m.SERVER_FILTER
HB = (f"FROM v1090.ods_user_order o WHERE {V} AND o.partition_date BETWEEN '2026-11-12' AND '2026-12-08' "
      f"AND o.created_at >= TIMESTAMP '2026-11-13 08:00:00' AND o.created_at < TIMESTAMP '2026-12-07 08:00:00' {SF}")
pm = gt["pack_module"]
fest = ",".join(f"'{p}'" for p in pm)
slot = ",".join(f"'{p}'" for p, md in pm.items() if md.startswith("星璃老虎机"))
PER = "CASE WHEN o.iap_id IN ('3735001','3735002','3735003') THEN '海妖期' WHEN o.iap_id IN ('3735004','3735005','3735006') THEN '英雄期' WHEN o.iap_id LIKE '37350%' THEN '船只期' END"
RJ = f"LEFT JOIN {m.rl_join('2026-11-12')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-11-12')} lt ON o.user_id=lt.user_id"
HBR = HB.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o {RJ} WHERE")
import time
def q(sql, lim=500):
    for i in range(3):   # 网关偶发 502，重试
        try:
            r = m.query(sql, lim); break
        except Exception as ex:
            if i == 2: raise
            print("retry", ex); time.sleep(15)
    assert len(r) < lim, "截断"; return r
# 每人：R、买的期数、3735 花费、老虎机花费、其他节日包花费
U = f"""SELECT o.user_id uid, max({m.RCLASS}) rb,
  count(distinct {PER}) nper, sum(CASE WHEN o.iap_id LIKE '37350%' THEN o.pay_price ELSE 0 END) s35,
  sum(CASE WHEN o.iap_id IN ({slot}) THEN o.pay_price ELSE 0 END) sslot,
  sum(CASE WHEN o.iap_id IN ({fest}) AND o.iap_id NOT LIKE '37350%' THEN o.pay_price ELSE 0 END) sother
  {HBR} AND o.iap_id IN ({fest}) GROUP BY 1"""
x = {}
x["r_period"] = q(f"""SELECT rb, per, count(distinct uid) u, round(sum(r),0) rev FROM (SELECT {m.RCLASS} rb, {PER} per, o.user_id uid, o.pay_price r {HBR} AND o.iap_id LIKE '37350%') t GROUP BY 1,2""")
x["nper"] = q(f"SELECT nper, count(*) u, round(sum(s35),0) rev FROM ({U}) t WHERE s35>0 GROUP BY 1")
x["overlap"] = q(f"""SELECT rb, count(*) b35, sum(CASE WHEN sslot>0 THEN 1 ELSE 0 END) both_slot, round(sum(s35),0) rev35,
  round(sum(CASE WHEN sslot>0 THEN sslot ELSE 0 END),0) slot_rev_of_35buyers, sum(CASE WHEN sother=0 THEN 1 ELSE 0 END) only35
  FROM ({U}) t WHERE s35>0 GROUP BY ROLLUP(rb)""")
x["slot_by_r"] = q(f"SELECT rb, count(*) bslot, sum(CASE WHEN s35>0 THEN 1 ELSE 0 END) both35, round(sum(sslot),0) rev_slot FROM ({U}) t WHERE sslot>0 GROUP BY ROLLUP(rb)")
gt["sp3735x"] = x
json.dump(gt, open(gtp, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k, v in x.items(): print(k, v)
