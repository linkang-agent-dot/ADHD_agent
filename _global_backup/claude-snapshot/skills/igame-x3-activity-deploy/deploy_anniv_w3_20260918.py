# -*- coding: utf-8 -*-
"""X3 二周年庆 W3 批量部署（prod）——**非大富翁批**，8 张单。
用法: python deploy_anniv_w3_20260918.py [--go]   (默认 dry-run)
窗口 = 2026-09-21 00:00:00 ~ 09-27 23:59:59 UTC（7 天），服列表 = **94 服**（原 96 剔掉 09-18 合掉的 1400/1570；首批 14832~14839 已撤回）。
用户 09-18 拍板：102807大富翁+102996每日礼包=09-22~09-27(A案,另批09-21白天提) /
  101038周末抢购=下周提 / 109102周卡=W3不上 / 10071706周年酒馆=不提。
禁止单独提单（随宿主自动带出）: 103902 随 100602；100622/101350/101834/103904 随 102807。
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

# 2026-09-18 当天 1400 / 1570 合进 1620（玩家跨天 join 判据，见 memory
#   reference_x3_actvonline_serverlist_merged_gate 的 09-18 段）=> 旧的 96 服快照已污染，
#   首批 8 单(14832~14839)全部撤回重提。**此处是剔完的 94 服，别再退回 96。**
#   合服目标 1620 必须留着（它在 GRAY10 灰度组里），只剔源服。
#   下次提单前先跑 tools 下的 x3_server_merge_detect.py 复检当天有没有新合服。
S94 = "1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630".split(",")
DEAD_0918 = {"1400", "1570"}
assert not (set(S94) & DEAD_0918), "服列表里还有 09-18 合掉的死服"
assert "1620" in S94, "合服目标 1620 不能剔"
assert len(S94) == 94, "服数应为 94，实为 %d" % len(S94)
GRAY10 = "1420,1510,1620,1810,2000,2200,2280,2430,2550,2610".split(",")
REST84 = [s for s in S94 if s not in set(GRAY10)]

def ms(s):  # 'YYYY-MM-DD HH:MM:SS' UTC -> ms
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

# (cfgId, 单名, across, rank, 服列表, 开启, 结束)
PLAN = [
    ("101032",  "26周年庆-周年福箱池2柳柳",       1, 1, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
    ("102259",  "26周年庆-福箱通行证第2期",       0, 0, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
    ("101347",  "26周年庆-周年珍宝集市期2柳柳",   0, 0, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
    ("102258",  "26周年庆-巡游通行证W3柳柳",      0, 0, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
    ("101409",  "26周年庆-签到W3柳柳",            0, 0, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
    ("100602",  "26周年庆-寻宝累充",              0, 0, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
    ("105607",  "26周年庆-庆典之约(拜访)",        0, 0, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
    ("105015",  "26周年庆-许愿池W3",              1, 0, S94, "2026-09-21 00:00:00", "2026-09-27 23:59:59"),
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

print("[prod] X3 二周年庆 W3 非大富翁批 → %d 张单%s" % (len(payload), "" if GO else "   [DRY-RUN]"))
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
