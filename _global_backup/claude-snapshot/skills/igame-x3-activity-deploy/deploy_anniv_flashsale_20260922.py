# -*- coding: utf-8 -*-
"""X3 二周年庆 限时抢购（W3 周末）部署（prod）——1 张单。
用法: python deploy_anniv_flashsale_20260922.py [--go]   (默认 dry-run)

窗口 = 2026-09-26 00:00:00 ~ 09-27 23:59:59 UTC（2 天，周六+周日），服列表 = 94 服。
用户 09-22 拍板「抢购我们这周末就上」；09-18 原话是「本周先不提，下周再提」——本周就是它。
cfg 101038 的配置备注本来就写着「限时抢购(W3周末)」，W3 = 09-21~09-27，这两天正是它的位置。

为什么一张单够（不用像 W1 那样拆灰度/放量两单）：
  ActvFlashSale 8206 的 ScheduleOffsets=7200|36000|64800 是**每日**偏移，
  一张跨两天的单会自动跑满 2 天 × 3 场 = 6 场；GlobalLimit 是「单场」限量，每场各自重置。
  W1 拆两单（09-11 灰度10服 / 09-12 放量86服）是首次上线的灰度策略，已验证无事故（两天实跑 $1.1k）。

☠ 抢购无 BaseActvID，与 W3 在跑的其余单互不冲突。
☠ 钻石档 820601 有未修 BUG（全服限量不扣 + 换场不重置），照提会复现，见
   memory reference_x3_flashsale_config「未修 BUG：钻石档不记账」。
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

# 94 服 = 第一轮固定服列表（四周不按期重算）。
# 2026-09-22 已跑双重体检：
#   x3_server_list_check.py  -> 往期死服 0 / 不在 Server 表 0
#   x3_server_merge_detect.py -> 当日刚合死服 0 / 合服目标无遗漏
# ⚠️ 若不是 09-22 当天执行，**必须重跑 x3_server_merge_detect.py**（Server 表的 MergeTo 滞后）。
S94 = "1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630".split(",")
DEAD = {"1400", "1570"}          # 09-18 合进 1620
NEWSRV_R2 = set(str(x) for x in range(2640, 2760, 10))   # 第二轮 S12，别混进来
assert not (set(S94) & DEAD), "服列表里还有 09-18 合掉的死服"
assert not (set(S94) & NEWSRV_R2), "混进了第二轮新服组 S12"
assert "1620" in S94, "合服目标 1620 不能剔"
assert len(S94) == 94, "服数应为 94，实为 %d" % len(S94)


def ms(s):  # 'YYYY-MM-DD HH:MM:SS' UTC -> ms
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000


# (cfgId, 单名, across, rank, 服列表, 开启, 结束)
PLAN = [
    ("101038", "26周年庆-限时抢购(周末)", 0, 0, S94, "2026-09-26 00:00:00", "2026-09-27 23:59:59"),
]

auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"],
     "clientid": auth.get("clientId") or auth.get("clientid"), "content-type": "application/json",
     "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"),
     "origin": UI, "referer": UI + "/"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE

payload = []
for cfg, name, ac, ar, srv, st, en in PLAN:
    payload.append({"activityConfigId": cfg, "previewTime": 0, "endShowTime": 0,
                    "startTime": ms(st), "endTime": ms(en),
                    "acrossServer": ac, "acrossServerRank": ar,
                    "name": name, "servers": [srv]})

print("[prod] X3 二周年庆 限时抢购周末批 → %d 张单%s" % (len(payload), "" if GO else "   [DRY-RUN]"))
print("%-3s %-9s %-6s %-5s %-28s %-19s %-19s %s" % ("#", "cfg", "across", "rank", "单名", "开启UTC", "结束UTC", "服"))
for i, (p, (cfg, name, ac, ar, srv, st, en)) in enumerate(zip(payload, PLAN), 1):
    days = (p["endTime"] - p["startTime"]) / 86400000
    print("%-3d %-9s %-6d %-5d %-28s %-19s %-19s %3d服 %.2f天" % (i, cfg, ac, ar, name[:28], st, en, len(srv), days))

# 查重：同 cfg + 服重叠 + 活跃(status 2/5) + 时间重叠
r = urllib.request.urlopen(urllib.request.Request(
    HOST + "/ark/activity/list?pageIndex=1&pageSize=300",
    headers={k: v for k, v in H.items() if k != "content-type"}), timeout=120, context=ctx)
ex = json.loads(r.read().decode("utf-8", "replace")); ex = ex.get("data") if isinstance(ex, dict) else ex
ov = lambda s1, e1, s2, e2: s1 < e2 and s2 < e1
pcfg = {p["activityConfigId"] for p in payload}; dup = []
for a in ex or []:
    c = str(a.get("activityConfigId"))
    if c not in pcfg or a.get("status") not in (2, 5):
        continue
    asrv = set(s for g in (a.get("servers") or []) for s in g)
    for p in payload:
        if p["activityConfigId"] == c and (set(p["servers"][0]) & asrv) and \
           ov(p["startTime"], p["endTime"], a.get("startTime", 0), a.get("endTime", 0)):
            dup.append((c, a["id"], a.get("status")))
print()
if dup:
    print("[X] 查重命中活跃且时间重叠的既有单：", dup[:10]); sys.exit(3)
print("[OK] 查重通过（无同 cfg + 同服 + 时间重叠的活跃单）")

if not GO:
    print("\n[DRY-RUN] 未提交。确认无误后加 --go 真发。")
    sys.exit(0)

ids = []; fail = 0
for p in payload:
    try:
        rr = urllib.request.urlopen(urllib.request.Request(
            HOST + "/ark/activity/submit", data=json.dumps([p], ensure_ascii=False).encode("utf-8"),
            headers=H, method="POST"), timeout=120, context=ctx)
        j = json.loads(rr.read().decode("utf-8", "replace"))
        if j.get("success"):
            ids.append((p["activityConfigId"], p["name"], (j.get("data") or ["?"])[0]))
        else:
            fail += 1; print("FAIL", p["activityConfigId"], j.get("message"))
    except Exception as e:
        fail += 1; print("ERR", p["activityConfigId"], repr(e)[:80])
    time.sleep(0.2)
print("\n提交: 成功 %d / 失败 %d" % (len(ids), fail))
for c, n, x in ids:
    print("  cfg=%-9s 单号=%-8s %s" % (c, x, n))
print("\n⚠️ 林康号提的单会停在 status=2 待审核，需他人在 iGame 后台放行（历史约 2.5h）。")
print("   09-26 00:00 UTC 开场，提前放行即可；提完用 query-activity.py 101038 回读复核。")
