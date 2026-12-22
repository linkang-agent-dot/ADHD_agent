# -*- coding: utf-8 -*-
"""X3 万圣节第二周 prod 批量部署（10-24 ~ 10-30 起开的单 + 2640~2750 十二服补预购）。
用法: python deploy_halloween_w2_20261023.py [--go] [--only <cfg>[,<cfg>]]   默认 dry-run。
2026-10-23 起草：
  - 服 = W1 的 114 服里 Server 表 MergeTo 仍为空的 = 94 服（10-19 合服剔 20 个；含 2640~2750，周年 R2 W4 已于 10-22 结束）
  - 10-23 用户定：预购不给 2640~2750 补；这 12 服归第二批（10-27 开，16 服），本批 = 82 服
  - 每日礼包段2 103013 10-23 用户定不提前结束（原 15299 设 20:00 已撤回，按 23:59:59 重提）
  - 猜酒杯段累充 100651 不上（用户 10-22）；段3（10-31 起）另批，许愿池奖池要先改 1234→1214
  - 全部单服（ac0 rk0）：这 10 个 AO 都没有 RankCfg
排期真源：KB/产出-数值设计/X3_8-10月节日需求/万圣iGame提单排期_20261014.md
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
def _arg(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else None
ONLY = set(_arg("--only").split(",")) if _arg("--only") else None
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

S114 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
        "1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,"
        "2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,"
        "2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,"
        "2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630,2640,2650,2660,2670,2680,2690,"
        "2700,2710,2720,2730,2740,2750,2760,2770,2780,2790,2800,2810,2820,2830").split(",")
S12 = "2640,2650,2660,2670,2680,2690,2700,2710,2720,2730,2740,2750".split(",")
_t = subprocess.check_output(["git", "-C", r"C:\x3-project", "show",
                              "origin/master:gdconfig/tsv/Server__Server.tsv"]).decode("utf-8", "replace")
SRVT = {r[0]: r for r in (l.split("\t") for l in _t.split("\n")) if r and r[0].isdigit()}
S94 = [s for s in S114 if not SRVT[s][2].strip()]
assert len(S94) == 94 and set(S12) <= set(S94), len(S94)
S82 = [s for s in S94 if s not in S12]   # 10-23 用户定：2640~2750 归第二批（10-27 开，16 服），主单不含
assert len(S82) == 82

BOUND = {"100647", "101354", "101838", "100648", "101355", "101839", "103908"}   # 随大富翁 P2/P3 带出
NEVER = {"106910", "100651", "102811", "102263", "100662", "106030"}   # +星际挚礼/星际争霸 IsOn=0 不上   # 猜酒杯段累充不上；P1 已结束

def ms(s):
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

def W(a, b, eh="23:59:59"):
    return ("2026-%s 00:00:00" % a, "2026-%s %s" % (b, eh))

ITEMS = [  # (cfg, 名, ac, rk, 窗口, 服)
    ("102812", "万圣大富翁P2-哈妮",          0, 0, W("10-24", "10-28"), S82),   # 带 100647/101354/101838/103908
    ("102264", "万圣巡游通行证P2",           0, 0, W("10-24", "10-28"), S82),
    ("106109", "万圣魔女-哈妮阶梯礼包",      0, 0, W("10-24", "10-28"), S82),
    ("103013", "万圣每日礼包-段2(朗姆酒券)", 0, 0, W("10-26", "10-30"), S82),
    ("109301", "万圣猜酒杯",                 0, 0, W("10-26", "10-30"), S82),
    ("109302", "万圣猜酒杯通行证",           0, 0, W("10-26", "10-30"), S82),   # 名字写「绑定109301」但 GroupSchedule 无行 ⇒ 必须单提
    ("100660", "万圣节日总累充-期2",         0, 0, W("10-27", "11-06"), S82),
    ("102813", "万圣大富翁P3-露娜",          0, 0, W("10-29", "11-01"), S82),   # 带 100648/101355/101839/103908
    ("102265", "万圣巡游通行证P3",           0, 0, W("10-29", "11-01"), S82),
    ("106110", "亡灵花祭-露娜阶梯礼包",      0, 0, W("10-29", "11-01"), S82),
]
PLAN = [("W2", c, "26万圣节-" + n, ac, rk, st, en, srv) for c, n, ac, rk, (st, en), srv in ITEMS]
assert len(PLAN) == 10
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

print("[prod] 万圣第二周 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
print("%-3s %-9s %-3s %-3s %-4s %-19s %-19s %s" % ("#", "cfg", "ac", "rk", "服数", "开启UTC", "结束UTC", "单名"))
for i, (b, cfg, name, ac, ar, st, en, srv) in enumerate(PLAN, 1):
    print("%-3d %-9s %-3d %-3d %-4d %-19s %-19s %s" % (i, cfg, ac, ar, len(srv), st, en, name))

# --- 闸① 死服复检 ---
allsv = set(s for p in PLAN for s in p[7])
dead = [s for s in allsv if s in SRVT and (SRVT[s][2] or "").strip()]
unknown = [s for s in allsv if s not in SRVT]
print("\n[闸①] 死服 %d %s ; 不在 Server 表 %d %s" % (len(dead), dead, len(unknown), unknown))
if dead or unknown:
    print("❌ 服列表有死服/未知服，停"); sys.exit(2)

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
    print("  cfg=%-9s 单号=%-8s %s" % (c, x, n))
print("\n⚠️ 林康号提的单停在 status=2 待审核，需他人在 iGame 后台放行（约 2.5h；iGame 状态码可能不刷新，以实例为准）。")
