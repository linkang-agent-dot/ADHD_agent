"""生成 X3 二周年庆 W1 iGame 提单预览。

排期基于最新口径：D0=2026-09-04 00:00 UTC；服务器取 2026-09-03 有登录数据且满足 D35+
（开服/首注册时间不晚于 2026-07-30）的 96 个主服号。
本预览以 origin/dev_festival 的 ActvGroupSchedule 实际绑定为准：101348/101833 绑定 102806，不独立提单；101346/102257/103903/102259/100601 无绑定，需独立提单；100604/103904 的绑定行10728/10734已确认错误，先按手动独立开启，后续热更停绑。用户已砍掉的抢购 101037 不放进提单。
"""

from datetime import datetime, timedelta, timezone
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

OUT = Path(__file__).with_name("w1_igame_payload_20260904.json")

SERVERS = [
    "1170", "1270", "1310", "1350", "1390", "1400", "1420", "1440", "1460",
    "1510", "1530", "1560", "1570", "1590", "1610", "1620", "1640", "1660",
    "1710", "1760", "1810", "1860", "1900", "1910", "1920", "1930", "1940",
    "1950", "1960", "1970", "1980", "1990", "2000", "2010", "2020", "2030",
    "2040", "2050", "2060", "2070", "2080", "2090", "2100", "2110", "2120",
    "2130", "2140", "2150", "2160", "2170", "2180", "2190", "2200", "2210",
    "2220", "2230", "2240", "2250", "2260", "2270", "2280", "2290", "2300",
    "2310", "2320", "2330", "2340", "2350", "2360", "2370", "2380", "2390",
    "2400", "2410", "2420", "2430", "2440", "2450", "2460", "2470", "2480",
    "2490", "2500", "2510", "2520", "2530", "2540", "2550", "2560", "2570",
    "2580", "2590", "2600", "2610", "2620", "2630",
]


def ts(day: int, second: int = 0) -> int:
    return int((datetime(2026, 9, day, tzinfo=timezone.utc) + timedelta(seconds=second)).timestamp()) * 1000


START = ts(4)                 # D0
START_D3 = ts(7)              # D3
START_D4 = ts(8)              # D4
END_D7 = ts(12, -1)           # D0-D7（8天）
END_D9 = ts(14, -1)           # D0-D9（10天）
END_D13 = ts(18, -1)          # D4-D13（10天）
END_D14 = ts(19, -1)          # D0-D14（W1-W2）


def activity(cfg: str, name: str, end: int, across: int = 0, rank: int = 0, start: int = START):
    return {
        "activityConfigId": cfg,
        "name": name,
        "startTime": start,
        "endTime": end,
        "previewTime": 0,
        "endShowTime": 0,
        "acrossServer": across,
        "acrossServerRank": rank,
        "servers": [SERVERS],
    }


PAYLOAD = [
    activity("102806", "26周年庆-大富翁W1凌霜", END_D9, start=START_D3),
    activity("101031", "26周年庆-周年福箱W1凌霜", END_D9, 1, 1),
    activity("101346", "26周年庆-周年珍宝集市W1-W2 D0-D9", END_D9),
    activity("102257", "26周年庆-巡游通行证W1-W2凌霜 D3-D9", END_D9, start=START_D3),
    activity("102259", "26周年庆-福箱通行证W1凌霜D0-D9", END_D9),
    activity("101408", "26周年庆-签到W1", END_D9),
    activity("102995", "26周年庆-每日礼包W1", END_D9, start=START_D3),
    activity("100601", "26周年庆-累充W1", END_D9),
    activity("105015", "26周年庆-许愿池D0-D9", END_D9, 1, 0),
    activity("100604", "26周年庆-罗盘累充D3-D9", END_D9, start=START_D3),
    activity("103904", "26周年庆-每日豪礼罗盘D3-D9", END_D9, start=START_D3),
    activity("103903", "26周年庆-每日豪礼钥匙W1-W2 D0-D9", END_D9),
    activity("10071706", "26周年庆-周年酒馆", END_D9, 1, 1),
]

assert len(SERVERS) == 96
assert len(PAYLOAD) == 13
assert all(x["startTime"] in {START, START_D3, START_D4} for x in PAYLOAD)
OUT.write_text(json.dumps(PAYLOAD, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"WROTE {OUT}")
print(f"PAYLOADS {len(PAYLOAD)} SERVERS {len(SERVERS)} D0 {START} D3 {START_D3} D4 {START_D4} END14 {END_D14}")
