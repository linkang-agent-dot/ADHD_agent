#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""X3 TimeCycle TriggerType=6（「开服第N周周M」）绝对日期算器。

口径（2026-09-23 读服务端代码定案，别再按「周一起算」手掰）：
  锚 = 开服日所在周的 **UTC 周日 00:00**（TimeCycleMgr.cs OnInit：serverOpenDate.DayOfWeek 周日=0，往前退到周日；
       开服日本身是周日就取当天）
  开始 = 锚 + ((N-1)*7 + M) 天 + hh:mm:ss        （timecycle_def.py:67-91，M 取 0~7：0=锚周日本身，1=周一…7=下个周日）
  运行时不重算，导表算出的毫秒直接加到锚上。
  ⇒ 开服在周一~周六时等价于「周一起算、第1周=开服当周」；开服在 UTC 周日时不等价（第1周从该周日起 7 天）。

用法:
  python x3_tt6_week_calc.py <开服日期UTC> "<N M [hh:mm:ss]>" [更多 StartTime...]
  python x3_tt6_week_calc.py 2026-07-31 "7 2 00:00:01"            # → 2026-09-08 00:00:01 UTC
  python x3_tt6_week_calc.py 2026-08-02T15:20:00 "1 1"            # 开服在周日：第1周周一 = 08-03（不是 07-27）
  python x3_tt6_week_calc.py 2026-07-31 --ms 3801601000           # 反解导表毫秒串 → 绝对日期

开服时间从哪拿：本地服 ServerInfoMgr.ServerCreateTime / iGame 服务器列表开服时间；按 UTC 喂。
"""
import argparse
import sys
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding="utf-8")
WEEK_CN = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def parse_open(s: str) -> datetime:
    s = s.strip().replace("Z", "")
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    sys.exit(f"开服时间格式不认: {s}（要 2026-07-31 或 2026-07-31T08:00:00，UTC）")


def sunday_anchor(open_dt: datetime) -> datetime:
    day0 = open_dt.replace(hour=0, minute=0, second=0, microsecond=0)
    # C# DayOfWeek: Sunday=0 … Saturday=6；python weekday(): Monday=0 … Sunday=6
    cs_dow = (day0.weekday() + 1) % 7
    return day0 - timedelta(days=cs_dow)


def start_time_to_ms(start: str) -> int:
    parts = start.split()
    if len(parts) not in (2, 3):
        sys.exit(f"StartTime 格式错: {start!r}（要 'N M' 或 'N M hh:mm:ss'）")
    n, m = int(parts[0]), int(parts[1])
    if n < 1:
        sys.exit("N 必须 >= 1")
    if not 0 <= m <= 7:
        sys.exit("M 必须 0~7（0=锚周日本身，7=下个周日）")
    ms = ((n - 1) * 7 + m) * 86400_000
    if len(parts) == 3:
        h, mi, s = (int(x) for x in parts[2].split(":"))
        ms += (h * 3600 + mi * 60 + s) * 1000
    return ms


def fmt(dt: datetime) -> str:
    return f"{dt.strftime('%Y-%m-%d %H:%M:%S')} UTC ({WEEK_CN[dt.weekday()]})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("server_open", help="开服时间（UTC）")
    ap.add_argument("start_times", nargs="*", help='TimeCycle.StartTime 原文，如 "7 2 00:00:01"')
    ap.add_argument("--ms", type=int, action="append", default=[], help="导表后的毫秒串，反解成绝对日期")
    a = ap.parse_args()
    if not a.start_times and not a.ms:
        ap.error("至少给一个 StartTime 或 --ms")

    open_dt = parse_open(a.server_open)
    anchor = sunday_anchor(open_dt)
    print(f"开服: {fmt(open_dt)}")
    print(f"锚点: {fmt(anchor)}  ← 开服周的 UTC 周日 00:00"
          + ("  ⚠️ 开服日就是周日，第1周从今天起算，「周一起算」口径在这会错 6 天" if anchor.date() == open_dt.date() else ""))
    print()
    for st in a.start_times:
        ms = start_time_to_ms(st)
        print(f"  StartTime {st!r:>18} → 导表 {ms:>13} ms → {fmt(anchor + timedelta(milliseconds=ms))}")
    for ms in a.ms:
        days, rem = divmod(ms, 86400_000)
        n, m = divmod(days, 7)
        print(f"  ms {ms:>13} → 第{n + 1}周 周{m} +{rem // 1000}s → {fmt(anchor + timedelta(milliseconds=ms))}")


if __name__ == "__main__":
    main()
