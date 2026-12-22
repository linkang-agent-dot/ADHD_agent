# -*- coding: utf-8 -*-
"""❌作废（10-26 用户：第二批要从头跑整套平移，不是中途接入；15341~15358 已 recall）。
X3 万圣节第二批服 prod 批量部署（2640~2750 十二服 + 2840/2850/2860/2870，10-27 开）。
用法: python deploy_halloween_b2_20261026.py [--go] [--only <cfg>[,<cfg>]]   默认 dry-run。
2026-10-26 起草（用户：可以提一波第二批服和预购礼包的单子了）：
  - 服 = S12(周年 R2 W4 已于 10-23 结束) + 2840~2870(开服满 35 天，2870=09-22 开，10-27 刚满)；实时剔 Server 表 MergeTo 非空
  - 窗口 = 主批同一活动的窗口，开始早于 10-27 的裁成 10-27；结束日不变
  - 106910 预购：开始回拨 10-19 00:00（同主单 15239）⇒ 免费档日历日与主批一致（弹珠档 10-31）；
    若写 10-27 则 +288h=11-08 晚于 11-06 结束，弹珠档领不到
  - 不提：大富翁 P2 哈妮 102812/102264/106109（主批 10-24~28，裁剪后只剩 10-27~28 两天，拼图等登录天数任务做不完）；
    签到期1 101410（主批 10-25 已结束）；段1 全部（已结束）；100651 猜酒杯段累充（用户 10-22 定不上）
  - 105016 许愿池第 2 次奖池钥匙→弹珠依赖 master !4403，10-31 前必须热更（同主批）
  - 跨服：101042 ac1 rk1 / 105016 ac1 rk0 / 108204 ac1 rk0（同主批口径，16 服自成一组）
  - ⏳ 朗姆酒券×3 宣传邮件第二批另补（目录 KB/产出-补发邮件/X3/20261026_万圣W2宣传邮件_朗姆酒券x3/ 改 SERVERS）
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
SB2 = [x for x in S12 + ["2840", "2850", "2860", "2870"] if not SRVT[x][2].strip()]
print("第二批活服 =", len(SB2))
assert len(SB2) == 16

BOUND = {"103907", "103909", "101044", "100647", "101354", "101838", "100648", "101355", "101839", "100649", "101356", "101840", "103908"}   # 随宿主带出
NEVER = {"100651", "102812", "102264", "106109", "101410"}

def ms(s):
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

def W(a, b, eh="23:59:59"):
    return ("2026-%s 00:00:00" % a, "2026-%s %s" % (b, eh))

ITEMS = [  # (cfg, 名, ac, rk, 窗口, 服)
    ("106910", "万圣预购连锁礼包",          0, 0, W("10-19", "11-06"), SB2),   # 开始回拨同 15239，免费档 10-22/10-26/10-31
    ("100660", "万圣节日总累充-期2",        0, 0, W("10-27", "11-06"), SB2),
    ("103013", "万圣每日礼包-段2(朗姆酒券)", 0, 0, W("10-27", "10-30"), SB2),
    ("109301", "万圣猜酒杯",                0, 0, W("10-27", "10-30"), SB2),
    ("109302", "万圣猜酒杯通行证",          0, 0, W("10-27", "10-30"), SB2),
    ("102813", "万圣大富翁P3-露娜",         0, 0, W("10-29", "11-01"), SB2),   # 带 100648/101355/101839/103908
    ("102265", "万圣巡游通行证P3",          0, 0, W("10-29", "11-01"), SB2),
    ("106110", "亡灵花祭-露娜阶梯礼包",     0, 0, W("10-29", "11-01"), SB2),
    ("101042", "万圣阿迪娜弹弹乐",          1, 1, W("10-31", "11-06"), SB2),
    ("108204", "万圣星光集结",              1, 0, W("10-31", "11-06"), SB2),
    ("100650", "万圣弹珠段累充",            0, 0, W("10-31", "11-06"), SB2),   # 带 103909
    ("103014", "万圣每日礼包-段3",          0, 0, W("10-31", "11-06"), SB2),
    ("101411", "万圣签到-期2",              0, 0, W("10-31", "11-06"), SB2),
    ("105016", "万圣许愿池-第2次",          1, 0, W("10-31", "11-06"), SB2),
    ("101043", "万圣扭蛋机",                0, 0, W("10-31", "11-06"), SB2),   # 带 101044
    ("101046", "万圣限时抢购B",             0, 0, W("11-05", "11-06"), SB2),
    ("102814", "万圣大富翁P4-阿迪娜",       0, 0, W("11-02", "11-06"), SB2),   # 带 100649/101356/101840/103908
    ("102266", "万圣巡游通行证P4",          0, 0, W("11-02", "11-06"), SB2),
]
PLAN = [("B2", c, "26万圣节-" + n, ac, rk, st, en, srv) for c, n, ac, rk, (st, en), srv in ITEMS]
assert len(PLAN) == 18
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

print("[prod] 万圣第二批服 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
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
