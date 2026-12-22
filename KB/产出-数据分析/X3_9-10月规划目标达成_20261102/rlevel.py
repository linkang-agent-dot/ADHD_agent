# -*- coding: utf-8 -*-
"""B：各 R 级节日付费（周年 / 马戏 / 万圣），口径对齐周年 FINAL compute_gradient.py（来源文档的超R 79 / 大R 165 就是它算的）：
- 服段 = 各节日部署服（周年 96 / 马戏 87 / 万圣 W1 102，均取监控脚本清单）
- 收入 = pay_price，pay_status=1 AND actual_charge>0（剔测试单；与 FINAL 一致，非 9/10 月主表的 usd→actual_charge 公式）
- R 级 = 开场前一天 dl_user_rlevel_all_info 快照，快照外按历史累充兜底（x3 日报 RCLASS）
- 万圣窗口 = 10-16 15:46（审批放行）~ 数据截止；总累充两期：1 期 ~10-28 08:00，2 期 10-28 08:00~
产出 rlevel.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs import *
from q import q
import x3_halloween_daily as h, x3_anniversary_daily as a
d = load()
REV = "o.pay_price"; VALID = "o.pay_status=1 AND o.actual_charge > 0"
FX = {
 "周年": dict(sf=f"TRY_CAST(o.server_id AS INTEGER) IN ({h._ANNIV_SERVERS})", t0=AN0, t1=AN1, pd=("2026-09-03", "2026-10-06"), snap="2026-09-03", ids=d["an_ids"], days=31),
 "马戏": dict(sf=a.SERVER_FILTER_VAL.replace("AND ", "", 1), t0="2026-07-31 08:00:00", t1="2026-08-14 08:00:00", pd=("2026-07-30", "2026-08-15"), snap="2026-07-30",
             ids=[p.strip("'") for p in a._CIRCUS_PACKS.split(",")], days=14),
 "万圣": dict(sf=f"TRY_CAST(o.server_id AS INTEGER) IN ({h._HW_SERVERS_102})", t0="2026-10-16 15:46:00", t1=HW1, pd=("2026-10-16", "2026-11-02"), snap="2026-10-15", ids=d["hw_ids"], days=None),
}
out = {}
for k, f in FX.items():
    RJ = f"LEFT JOIN {h.rl_join(f['snap'])} rl ON o.user_id=rl.user_id LEFT JOIN {h.ltv_join(f['snap'])} lt ON o.user_id=lt.user_id"
    base = (f"FROM v1090.ods_user_order o {RJ} WHERE {VALID} AND o.partition_date BETWEEN '{f['pd'][0]}' AND '{f['pd'][1]}' "
            f"AND o.created_at >= TIMESTAMP '{f['t0']}' AND o.created_at < TIMESTAMP '{f['t1']}' AND {f['sf']}")
    per = f"""SELECT o.user_id uid, max({h.RCLASS}) rb, sum({REV}) tot,
       sum(CASE WHEN o.iap_id IN ({inl(f['ids'])}) THEN {REV} ELSE 0 END) s,
       sum(CASE WHEN o.iap_id IN ({inl(f['ids'])}) AND o.created_at < TIMESTAMP '2026-10-28 08:00:00' THEN {REV} ELSE 0 END) s_p1,
       sum(CASE WHEN o.iap_id IN ({inl(f['ids'])}) AND o.created_at >= TIMESTAMP '2026-10-28 08:00:00' THEN {REV} ELSE 0 END) s_p2,
       max(o.created_at) last_t {base} GROUP BY 1"""
    out[k] = q(f"""SELECT rb, count(*) payers, sum(CASE WHEN s>0 THEN 1 ELSE 0 END) buyers, round(sum(s),0) frev, round(sum(tot),0) trev,
      round(approx_percentile(CASE WHEN s>0 THEN s END,0.25),0) p25, round(approx_percentile(CASE WHEN s>0 THEN s END,0.5),0) p50,
      round(approx_percentile(CASE WHEN s>0 THEN s END,0.75),0) p75,
      sum(CASE WHEN s>=300 THEN 1 ELSE 0 END) n300, sum(CASE WHEN s>=500 THEN 1 ELSE 0 END) n500,
      sum(CASE WHEN s>=600 THEN 1 ELSE 0 END) n600, sum(CASE WHEN s>=800 THEN 1 ELSE 0 END) n800,
      sum(CASE WHEN s_p1>=800 THEN 1 ELSE 0 END) p1_800, sum(CASE WHEN s_p2>=800 THEN 1 ELSE 0 END) p2_800,
      sum(CASE WHEN s_p1>=600 THEN 1 ELSE 0 END) p1_600, sum(CASE WHEN s_p2>=600 THEN 1 ELSE 0 END) p2_600,
      max(last_t) last_t
      FROM ({per}) t GROUP BY ROLLUP(rb)""")
    for r in out[k]: print(k, r)
json.dump(out, open(os.path.join(HERE, "rlevel.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
