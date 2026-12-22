"""X3 「修复潮」排查：玩家集中点「修复」→ 退回母包 → 节日入口/图片消失，是不是别的玩法出问题引起的。

用法: python x3_repair_wave.py --since 2026-10-22 [--spike "2026-10-23 00:30" --hours 1]
  1) 按小时 × 平台列出启动设备数和点了修复的设备数（GameBoot_InitResFinished.needClearCache='True'）。
     基线约为安卓 5 台/小时、iOS 1~2 台/小时，明显高出就是修复潮。
  2) 给了 --spike：对比该时间窗口和前一天同一窗口，各 Exception 的去重设备数（找触发源）。
2026-10-23 实证：01:00 黑金之海结束时修复潮达到安卓 50、iOS 10 台；
  触发源是 23:55 起 SlideEventTrigger.Start 空引用约 890 台（黑金战场聊天区 ActvAC/ChatArea）。
  单人怎么查用 x3_player_dlc_history.py。
"""
import argparse, datetime, sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

ap = argparse.ArgumentParser()
ap.add_argument("--since", required=True, help="分区起始日 YYYY-MM-DD")
ap.add_argument("--spike", help="可疑窗口起点 'YYYY-MM-DD HH:MM'")
ap.add_argument("--hours", type=float, default=1)
a = ap.parse_args()
q = f"""SELECT date_format(created_at,'%m-%d %H') h, CASE WHEN app_version LIKE '0.10.3%' THEN 'ios' ELSE 'android' END p,
 count(DISTINCT json_extract_scalar(json_attrs,'$.deviceId')) devs,
 count(DISTINCT CASE WHEN json_extract_scalar(json_attrs,'$.needClearCache')='True' THEN json_extract_scalar(json_attrs,'$.deviceId') END) rep
FROM v1090.ods_pb_client_application_log WHERE partition_date>='{a.since}' AND event_name='GameBoot_InitResFinished' GROUP BY 1,2 ORDER BY 1,2"""
rows = {}
for x in execute_sql(q, "TRINO_HF"):
    rows.setdefault(x["h"], {})[x["p"]] = (x["rep"], x["devs"])
print("小时        安卓修复/启动  iOS修复/启动")
for h, v in rows.items():
    an, io_ = v.get("android", (0, 0)), v.get("ios", (0, 0))
    flag = "  ⚠修复潮" if an[0] >= 20 or io_[0] >= 6 else ""
    print(f"{h}   {an[0]:>4}/{an[1]:<6}  {io_[0]:>4}/{io_[1]:<6}{flag}")
if a.spike:
    t0 = datetime.datetime.strptime(a.spike, "%Y-%m-%d %H:%M"); t1 = t0 + datetime.timedelta(hours=a.hours)
    y0, y1 = t0 - datetime.timedelta(days=1), t1 - datetime.timedelta(days=1)
    f = lambda t: t.strftime("%Y-%m-%d %H:%M:%S")
    parts = ",".join("'%s'" % d for d in sorted({y0.strftime("%Y-%m-%d"), t0.strftime("%Y-%m-%d"), t1.strftime("%Y-%m-%d")}))
    q2 = f"""SELECT substr(coalesce(json_extract_scalar(json_attrs,'$.stacktrace'),''),1,140) s, substr(json_extract_scalar(json_attrs,'$.condition'),1,80) c,
 count(DISTINCT CASE WHEN created_at>=timestamp '{f(t0)}' THEN json_extract_scalar(json_attrs,'$.deviceId') END) now_d,
 count(DISTINCT CASE WHEN created_at<timestamp '{f(t0)}' THEN json_extract_scalar(json_attrs,'$.deviceId') END) yday_d
FROM v1090.ods_pb_client_application_log WHERE partition_date IN ({parts}) AND event_name='Exception'
 AND (created_at BETWEEN timestamp '{f(t0)}' AND timestamp '{f(t1)}' OR created_at BETWEEN timestamp '{f(y0)}' AND timestamp '{f(y1)}')
GROUP BY 1,2 ORDER BY 3 DESC LIMIT 15"""
    print("\n本窗口设备数 / 前一天同窗口设备数  报错")
    for x in execute_sql(q2, "TRINO_HF"):
        print(f"{x['now_d']:>5} / {x['yday_d']:<5} {x['c']} @ {x['s'].splitlines()[0] if x['s'] else ''}")
