# -*- coding: utf-8 -*-
"""X3 万圣节第一周（段1 + 第一周起开的贯穿活动）prod 批量部署 —— 13 张单 × 102 服。
用法: python deploy_halloween_w1_20261015.py [--go] [--only <cfg>[,<cfg>]]   默认 dry-run。
用户 2026-10-15 拍板：
  - 服 = 10-16 当天开服满 35 天的存活服（Server 表 OpenTime <= 09-11、MergeTo 为空），共 114；
    其中 2640~2750（S12）在跑周年庆 R2 W4（10-16~10-22，15062~15070）→ 第一周不上，第二周再一起补 ⇒ 102 服
  - 合服：1400/1570 已于 09-18 并入 1620（Server 表 MergeTo 非空即剔）；13 个 AO 全部 ServerMergeShield=1、
    Open/CloseServerList 为空（不会触发导表的已合并服拦截）
  - 预购 106910 不提（另一个 agent 负责，下周一另上）；猜酒杯段 / 弹珠段不在本批
  - 跨服标志照周年同类：福箱 / 酒馆 = ac1 rk1（CrossServerRank=1），许愿池 = ac1 rk0
排期真源：KB/产出-数值设计/X3_8-10月节日需求/万圣iGame提单排期_20261014.md（UTC 00:00 开 / 23:59:59 关）
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
def _arg(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else None
ONLY = set(_arg("--only").split(",")) if _arg("--only") else None
BATCH = None
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

S114 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
        "1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,"
        "2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,"
        "2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,"
        "2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630,2640,2650,2660,2670,2680,2690,"
        "2700,2710,2720,2730,2740,2750,2760,2770,2780,2790,2800,2810,2820,2830").split(",")
S12 = "2640,2650,2660,2670,2680,2690,2700,2710,2720,2730,2740,2750".split(",")
S102 = [s for s in S114 if s not in S12]
assert len(S114) == len(set(S114)) == 114 and len(S102) == 102
assert "1400" not in S102 and "1570" not in S102 and "2840" not in S102

BOUND = {"103907", "101353", "101837", "100646", "103908"}   # 随 100614 / 102811 带出，不单提
NEVER = {"106910", "109301", "100651", "103013"}             # 预购（另一 agent）/ 猜酒杯段

def ms(s):
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

def W(a, b):
    return ("2026-%s 00:00:00" % a, "2026-%s 23:59:59" % b)

ITEMS = [  # (cfg, 名, ac, rk, 窗口)
    ("101041",   "万圣福箱-夜玫瑰",          1, 1, W("10-16", "10-25")),
    ("102262",   "万圣福箱通行证",           0, 0, W("10-16", "10-25")),
    ("101352",   "万圣珍宝集市",             0, 0, W("10-16", "10-25")),
    ("100614",   "万圣累充(钥匙)",           0, 0, W("10-16", "10-25")),   # 带 103907
    ("103012",   "万圣每日礼包-段1",         0, 0, W("10-16", "10-25")),
    ("105016",   "万圣许愿池-第1次",         1, 0, W("10-16", "10-25")),
    ("10071707", "万圣最佳酒馆",             1, 1, W("10-16", "10-25")),
    ("101045",   "万圣限时抢购A",            0, 0, W("10-24", "10-25")),
    ("105608",   "万圣门头拜访礼包",         0, 0, W("10-20", "10-25")),
    ("101410",   "万圣签到-期1",             0, 0, W("10-16", "10-25")),   # 用户 10-15：开到福箱结束
    ("100661",   "万圣节日总累充-期1",       0, 0, W("10-16", "10-26")),
    ("102811",   "万圣大富翁P1-夜玫瑰",      0, 0, W("10-19", "10-23")),   # 带 100646/101353/101837/103908
    ("102263",   "万圣巡游通行证P1",         0, 0, W("10-19", "10-23")),
]
PLAN = [("W1", c, "26万圣节-" + n, ac, rk, st, en, S102) for c, n, ac, rk, (st, en) in ITEMS]
assert len(PLAN) == 13
assert not [p for p in PLAN if p[1] in BOUND], "混进了绑定子活动"
assert not [p for p in PLAN if p[1] in NEVER], "混进了本批不提的 cfg"
if ONLY:
    PLAN = [p for p in PLAN if p[1] in ONLY]
assert PLAN, "过滤后没有单可提"

auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"],
     "clientid": auth.get("clientId") or auth.get("clientid"), "content-type": "application/json",
     "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"),
     "origin": UI, "referer": UI + "/"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE

payload = []
for b, cfg, name, ac, ar, st, en, srv in PLAN:
    payload.append({"activityConfigId": cfg, "previewTime": 0, "endShowTime": 0,
                    "startTime": ms(st), "endTime": ms(en), "acrossServer": ac, "acrossServerRank": ar,
                    "name": name, "servers": [srv]})

print("[prod] 万圣第一周 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
print("%-3s %-5s %-9s %-3s %-3s %-4s %-19s %-19s %s" % ("#", "批", "cfg", "ac", "rk", "服数", "开启UTC", "结束UTC", "单名"))
for i, (b, cfg, name, ac, ar, st, en, srv) in enumerate(PLAN, 1):
    print("%-3d %-5s %-9s %-3d %-3d %-4d %-19s %-19s %s" % (i, b, cfg, ac, ar, len(srv), st, en, name))

# --- 闸① 死服复检（x3-project 真源 Server 表） ---
try:
    import csv, subprocess
    tsv = subprocess.check_output(["git", "-C", r"C:\x3-project", "show",
                                   "origin/master:gdconfig/tsv/Server__Server.tsv"])
    srvt = {r[0]: r for r in csv.reader(io.StringIO(tsv.decode("utf-8", "replace")), delimiter="\t")
            if r and r[0].isdigit()}
    allsv = set(S102)
    dead = [s for s in allsv if s in srvt and (srvt[s][2] or "").strip()]
    unknown = [s for s in allsv if s not in srvt]
    print("\n[闸①] 死服 %d %s ; 不在 Server 表 %d %s" % (len(dead), dead, len(unknown), unknown))
    if dead or unknown:
        print("❌ 服列表有死服/未知服，停"); sys.exit(2)
except subprocess.CalledProcessError as e:
    print("\n[闸①] ❌ 读 Server 表失败，停:", repr(e)[:100]); sys.exit(2)

# --- 闸② 同 cfg + 同服 + 时间重叠 查重 ---
ex = []
for pi in (1, 2, 3, 4):
    r = urllib.request.urlopen(urllib.request.Request(
        HOST + "/ark/activity/list?pageIndex=%d&pageSize=300" % pi,
        headers={k: v for k, v in H.items() if k != "content-type"}), timeout=120, context=ctx)
    j = json.loads(r.read().decode("utf-8", "replace"))
    d = j.get("data") if isinstance(j, dict) else j
    if not d: break
    ex += d
ov = lambda s1, e1, s2, e2: s1 < e2 and s2 < e1
dup = []
for a in ex:
    if a.get("status") not in (2, 4, 5, 7, 9):
        continue
    asrv = set(s for g in (a.get("servers") or []) for s in g)
    for p in payload:
        if p["activityConfigId"] == str(a.get("activityConfigId")) and (set(p["servers"][0]) & asrv) and \
           ov(p["startTime"], p["endTime"], a.get("startTime", 0), a.get("endTime", 0)):
            dup.append((p["activityConfigId"], a["id"], a.get("status")))
print("[闸②] 扫描既有单 %d 行" % len(ex))
if dup:
    print("❌ 查重命中活跃且时间重叠的既有单：", dup[:10]); sys.exit(3)
print("✅ 查重通过")

if not GO:
    print("\n[DRY-RUN] 未提交。确认无误后加 --go 真发。"); sys.exit(0)

ids = []; fail = 0
for (b, *_), p in zip(PLAN, payload):
    try:
        rr = urllib.request.urlopen(urllib.request.Request(
            HOST + "/ark/activity/submit", data=json.dumps([p], ensure_ascii=False).encode("utf-8"),
            headers=H, method="POST"), timeout=120, context=ctx)
        j = json.loads(rr.read().decode("utf-8", "replace"))
        if j.get("success"):
            ids.append((b, p["activityConfigId"], p["name"], (j.get("data") or ["?"])[0]))
        else:
            fail += 1; print("FAIL", b, p["activityConfigId"], j.get("message"))
    except Exception as e:
        fail += 1; print("ERR", b, p["activityConfigId"], repr(e)[:80])
    time.sleep(0.2)
print("\n提交: 成功 %d / 失败 %d" % (len(ids), fail))
for b, c, n, x in ids:
    print("  %-5s cfg=%-9s 单号=%-8s %s" % (b, c, x, n))
print("\n⚠️ 林康号提的单停在 status=2 待审核，需他人在 iGame 后台放行（约 2.5h）。")
