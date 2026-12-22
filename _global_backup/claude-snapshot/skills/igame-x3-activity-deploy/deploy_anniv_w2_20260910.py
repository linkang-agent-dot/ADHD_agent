# -*- coding: utf-8 -*-
"""X3 二周年庆 W1周末+W2 批量部署（prod）。10 张单。
用法: python deploy_anniv_w2_20260910.py [--go]   (默认 dry-run)
服列表 = 周年庆 96 服（D0=09-04 时 D35+ 存活服，最大 2630；三重验证过）。
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

S96 = "1170,1270,1310,1350,1390,1400,1420,1440,1460,1510,1530,1560,1570,1590,1610,1620,1640,1660,1710,1760,1810,1860,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630".split(",")
GRAY10 = "1420,1510,1620,1810,2000,2200,2280,2430,2550,2610".split(",")
REST86 = [s for s in S96 if s not in set(GRAY10)]

def ms(s):  # 'YYYY-MM-DD HH:MM:SS' UTC -> ms
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

# (cfgId, 单名, across, rank, 服列表, 开启, 结束)
PLAN = [
    ("106108", "月影华裳-皮肤阶梯礼包",            0, 0, S96,    "2026-09-11 00:00:00", "2026-09-30 23:59:59"),
    ("101037", "26周年庆-限时抢购W1周末-灰度10服",  0, 0, GRAY10, "2026-09-11 00:00:00", "2026-09-11 23:59:59"),
    ("101037", "26周年庆-限时抢购W1周末-放量86服",  0, 0, REST86, "2026-09-12 00:00:00", "2026-09-12 23:59:59"),
    ("101033", "26周年庆-扭蛋机W2",                0, 0, S96,    "2026-09-14 00:00:00", "2026-09-20 23:59:59"),
    # ⛔ 105607 庆典之约(拜访·门头礼包)：09-10 用户拍板「门头先不上，W3 再上」，本批移除。
    #    W3 窗口待定（W3 = 09-18 起）；顺带争取到时间把门头美术从「马戏樱花占位」换掉。
    ("101030", "26周年庆-庆典弹弹乐",              1, 1, S96,    "2026-09-14 00:00:00", "2026-09-20 23:59:59"),
    ("108202", "26周年庆-星光集结W2",              1, 0, S96,    "2026-09-14 00:00:00", "2026-09-20 23:59:59"),
    ("102805", "26周年庆-大富翁W2赛米拉",          0, 0, S96,    "2026-09-16 00:00:00", "2026-09-20 23:59:59"),
    ("102997", "26周年庆-每日礼包W2",              0, 0, S96,    "2026-09-16 00:00:00", "2026-09-20 23:59:59"),
    ("102260", "26周年庆-巡游通行证W2赛米拉",      0, 0, S96,    "2026-09-16 00:00:00", "2026-09-20 23:59:59"),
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

print("[prod] X3 二周年庆 W1周末+W2 → %d 张单%s" % (len(payload), "" if GO else "   [DRY-RUN]"))
print("%-3s %-9s %-6s %-5s %-30s %-19s %-19s %s" % ("#", "cfg", "across", "rank", "单名", "开启UTC", "结束UTC", "服"))
for i, (p, (cfg, name, ac, ar, srv, st, en)) in enumerate(zip(payload, PLAN), 1):
    days = (p["endTime"] - p["startTime"]) / 86400000
    print("%-3d %-9s %-6d %-5d %-30s %-19s %-19s %3d服 %.1f天" % (i, cfg, ac, ar, name[:30], st, en, len(srv), days))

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
    print("❌ 查重命中活跃且时间重叠的既有单：", dup[:10]); sys.exit(3)
print("✅ 查重通过（无同 cfg + 同服 + 时间重叠的活跃单）")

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
