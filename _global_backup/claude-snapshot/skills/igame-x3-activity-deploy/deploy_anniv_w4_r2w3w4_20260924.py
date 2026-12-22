# -*- coding: utf-8 -*-
"""X3 二周年庆：第一轮 W4（S94）+ 第二轮 W3/W4（S12）批量部署（prod）—— 29 张单。
用法: python deploy_anniv_w4_r2w3w4_20260924.py [--go] [--only <cfg>[,<cfg>]] [--batch R1W4|R2W3|R2W4]
     默认 dry-run。提单后改期禁重跑整批（会撞查重闸 exit3），一律 --only + --batch。

用户 2026-09-24 拍板：
  - 挖孔线（108501 跨服 / 101040 / 102270）与 W4 同窗口提；第二轮 W4 同样带挖孔
  - 102998 每日礼包W4 照 7 天提（只有 5 个日包，末 2 天空架，同 W3 的 102996）
  - 限时抢购 101038：第一轮 W4 周末、第二轮 W3/W4 周末都**不开**
  - 第二轮复刻第一轮 W3（iGame 实际 11 张，无酒馆）+ W4（9 张）
  - 不提：103104 门票阶梯（配置 IsOn=0）/ 106105 装饰阶梯（IsOn=0）/ 108203 星光集结W4（用户定不上）
窗口（UTC）：R1W4 09-28~10-04 ; R2W3 10-09~10-15 ; R2W4 10-16~10-22
☠ 102809 大富翁W4 与 102807 共 BaseActvID=102803：R1 的 102807 到 09-27 23:59:59 才收。
   iGame 在开始时间才下发（R2 D3 批 09-25 起的单至今 status=4 可证），故按满 7 天提；
   若 09-28 报 status=14 / 1017011 ⇒ `--only 102809 --batch R1W4` 改 09-29 起重提。
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
def _arg(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else None
ONLY = set(_arg("--only").split(",")) if _arg("--only") else None
BATCH = _arg("--batch")
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

S94 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
       "1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,"
       "2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,"
       "2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,"
       "2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630").split(",")
S12 = "2640,2650,2660,2670,2680,2690,2700,2710,2720,2730,2740,2750".split(",")
assert len(S94) == len(set(S94)) == 94 and "1620" in S94 and "1400" not in S94 and "1570" not in S94
assert len(S12) == len(set(S12)) == 12 and not set(S94) & set(S12)

# 有 ActvGroupSchedule 绑定行、随宿主带出的子活动：出现在 PLAN 里就是配错了
BOUND = {"100604","103904","101348","101833","103903","101034","101039","103905","100621","101349","101835",
         "106106","100622","101350","101834","103902","100623","101351","101836","106107","101036","103906"}
NEVER = {"103104", "106105", "108203", "101038", "10071706", "100602"}  # 本批明确不提

def ms(s):
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

R1W4 = ("2026-09-28 00:00:00", "2026-10-04 23:59:59")
R2W3 = ("2026-10-09 00:00:00", "2026-10-15 23:59:59")
R2W4 = ("2026-10-16 00:00:00", "2026-10-22 23:59:59")

W4_ITEMS = [  # (cfg, 名, ac, rk)
    ("103103", "周年寻宝", 0, 0),
    ("102261", "巡游通行证W4海盗", 0, 0),
    ("101035", "扭蛋机W4", 0, 0),            # 带 101036
    ("102998", "每日礼包W4", 0, 0),
    ("109102", "节日周卡W4", 0, 0),
    ("102809", "大富翁W4海盗", 0, 0),        # 带 100623/101351/101836/106107/103904
    ("108501", "挖孔-异星探索", 1, 1),       # 跨服：CrossServerRank=1 榜2085；带 103906
    ("101040", "挖孔-海底探秘累充", 0, 0),   # 备注说绑定但无绑定行 ⇒ 必须单提
    ("102270", "挖孔-海底探秘通行证", 0, 0), # 同上
]
R2W3_ITEMS = [  # 照第一轮 W3 iGame 实际 11 张（14843~14850 + 14860~14862），无酒馆
    ("101032", "周年福箱池2柳柳", 1, 1),
    ("102259", "福箱通行证第2期", 0, 0),
    ("101347", "周年珍宝集市期2柳柳", 0, 0),
    ("102258", "巡游通行证W3柳柳", 0, 0),
    ("101409", "签到W3柳柳", 0, 0),
    # 100602 寻宝累充：用户 09-24 定「不上」——第一轮 W3 的 14848 已于 09-21 下线(status=9)、换成 100601；已提的 15056 已撤回
    ("105607", "庆典之约(拜访)", 0, 0),
    ("105015", "许愿池W3", 1, 0),
    ("102996", "每日礼包W3", 0, 0),
    ("100601", "周年累充W3", 0, 0),          # 带 103903
    ("102807", "大富翁W3柳柳", 0, 0),        # 带 100622/101350/101834/103904
]
PLAN = []  # (batch, cfg, 单名, ac, rk, st, en, servers)
for c, n, ac, rk in W4_ITEMS:
    PLAN.append(("R1W4", c, "26周年庆-" + n, ac, rk, *R1W4, S94))
for c, n, ac, rk in R2W3_ITEMS:
    PLAN.append(("R2W3", c, "26周年庆R2-" + n, ac, rk, *R2W3, S12))
for c, n, ac, rk in W4_ITEMS:
    PLAN.append(("R2W4", c, "26周年庆R2-" + n, ac, rk, *R2W4, S12))
assert len(PLAN) == 28, len(PLAN)
assert not [p for p in PLAN if p[1] in BOUND], "混进了绑定子活动"
assert not [p for p in PLAN if p[1] in NEVER], "混进了本批不提的 cfg"
if BATCH:
    PLAN = [p for p in PLAN if p[0] == BATCH]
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

print("[prod] 周年庆 R1W4 + R2W3/W4 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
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
    allsv = set(S94) | set(S12)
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
