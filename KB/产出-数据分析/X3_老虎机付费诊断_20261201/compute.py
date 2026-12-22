# -*- coding: utf-8 -*-
"""老虎机付费诊断 取数（订单层）。产出 _cache/*.json，供 build_gt.py 汇总成 ground_truth.json。
整期版（2026-12-08）：窗口一律「各自开场后 168 小时（7 天）」(北京时间 created_at)，各期同长可比；服段见 SERVERS。
各期真实开场/结束（数仓首末单+道具消耗核对，2026-12-08）：老虎机 11-30 08:00~12-07 08:00；挖孔 11-23 08:00~11-30 08:00；
福箱 11-13 08:00~11-23 08:00（开 10 天，只取前 168h 到 11-20 08:00）；万圣弹弹乐 10-31 08:00~11-07 08:00。四期都不越过自身结束时间。
期中版（33h）脚本备份：compute_期中版_20261201.py.txt。"""
import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from q import q
import x3_blackfriday_daily as bf

S82 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,1900,1910,1930,1960,"
       "1980,2000,2050,2060,2100,2110,2120,2140,2160,2180,2190,2200,2240,2280,2290,2320,2360,2370,2400,2430,2440,2470,2480,2510,"
       "2520,2550,2560,2590,2600,2650,2660,2680,2690,2700,2710,2720,2730,2740,2750,2760,2770,2780,2790,2800,2810,2820,2830,2840,"
       "2850,2860,2870,2880,2890,2900,2910,2920,2930,2940")
HW102 = bf._HW_SERVERS_102
HOURS = 168
# 各期活动自身结束（北京时间），用于断言窗口不越界、输出实际时长
ACT_END = {"W3_老虎机": "2026-12-07 08:00:00", "W2_挖孔": "2026-11-30 08:00:00",
           "W1_福箱": "2026-11-23 08:00:00", "万圣段3_弹珠": "2026-11-07 08:00:00"}
# 口径铁律：收入 = sum(pay_price)，pay_status=1 AND actual_charge>0
PAID = "o.pay_status=1 AND o.actual_charge>0"
# 名称: (开场北京时间, 结束北京时间, R级快照日=开场前一天, 服段)
WINDOWS = {
    "W3_老虎机":   ("2026-11-30 08:00:00", "2026-12-07 08:00:00", "2026-11-29", S82),
    "W2_挖孔":     ("2026-11-23 08:00:00", "2026-11-30 08:00:00", "2026-11-22", S82),
    "W1_福箱":     ("2026-11-13 08:00:00", "2026-11-20 08:00:00", "2026-11-12", S82),
    "万圣段3_弹珠": ("2026-10-31 08:00:00", "2026-11-07 08:00:00", "2026-10-30", HW102),
}

def user_iap(name, t0, t1, asof, servers):
    sql = f"""
    SELECT o.user_id, o.iap_id, {bf.RCLASS} rb,
           round(sum(o.pay_price),2) rev, count(*) n
    FROM v1090.ods_user_order o
    LEFT JOIN {bf.rl_join(asof)} rl ON o.user_id = rl.user_id
    LEFT JOIN {bf.ltv_join(asof)} lt ON o.user_id = lt.user_id
    WHERE {PAID}
      AND o.partition_date BETWEEN '{t0[:10]}' AND '{t1[:10]}'
      AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}'
      AND TRY_CAST(o.server_id AS INTEGER) IN ({servers})
    GROUP BY o.user_id, o.iap_id, {bf.RCLASS}
    """
    return q("orders_" + name, sql)

def actual_hours(k):
    from datetime import datetime as D
    t0, t1 = WINDOWS[k][:2]; f = "%Y-%m-%d %H:%M:%S"
    end = min(t1, ACT_END[k])
    return (D.strptime(end, f) - D.strptime(t0, f)).total_seconds() / 3600

for _k in WINDOWS:
    assert WINDOWS[_k][1] <= ACT_END[_k], f"{_k} 窗口越过活动结束"

if __name__ == "__main__":
    for k, (t0, t1, asof, sv) in WINDOWS.items():
        r = user_iap(k, t0, t1, asof, sv)
        print(k, t0, "~", t1, f"{actual_hours(k):.0f}h", "rows", len(r["rows"]))
