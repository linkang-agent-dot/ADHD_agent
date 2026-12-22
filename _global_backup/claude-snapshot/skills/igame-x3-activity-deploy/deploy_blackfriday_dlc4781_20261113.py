# -*- coding: utf-8 -*-
"""X3 黑五 DLC4781 后放行批 —— 集卡册/黑金至尊/航海P1+BP/阶梯礼包/省省卡（now）+ 航海P2~P4（later，按节点再提）× 93 服（linkang-07，2026-11-13，leader linkang-64 派）。
用户：「可以把集卡册也放出去了，DLC准备发了」「集卡册最早也是下周一开」「走A呗」（航海方案A：P1 11-16~20 / P2 11-21~24 / P3 11-25~29 / P4 11-30~12-06）。
DLC 安卓4781/iOS3989 = master 61ab4ac18c5；配置行 4781==df。开始时间暂按 UTC 00:00（北京 08:00），须晚于 DLC 实际发布，待用户确认。
☠航海四期共享 BaseActvID 102803：下一期只能在上一期结束后提单（提前提=全服 deploy 失败 1017011）。
用法: --batch now|later|all（默认 now）；其余同 w1 脚本。
用法: python deploy_blackfriday_w1_20261113.py [--go] [--only <cfg>[,<cfg>]]   默认 dry-run。
口径（照万圣第一周 deploy_halloween_w1_20261015.py）：
  - 服 = 11-13 当天开服满 35 天（Server 表 OpenTime <= 10-09）、MergeTo 为空、且在 iGame 下拉框里的服 ⇒ 93；
    剔除测试服 100/102/400/410（不在下拉框）与 9998（iOS 提审服）
  - 9 个 AO 在 origin/master 与 df 逐字段一致、IsOn=1、TC=0、PreviewTime 空、ServerMergeShield=1、Open/CloseServerList 空
  - 跨服标志照万圣同类：福箱 101047 / 酒馆 10071708 = ac1 rk1（CrossServerRank=1），许愿池 105017 = ac1 rk0，其余 0/0
  - 100652 累充经 GroupSchedule 自动带开 103912（不单提）；用户 11-12 定照开
  - 航海之路 / 阶梯礼包 / 等 DLC 的 100691/106153/100657/106113 / 钓鱼 / 团购 不在本批
排期真源：用户 11-12「活动算明天开」+ KB/产出-数值设计/X3_11月黑五节日/iGame提单总表_20261103.md（11-05 周次顺延）；UTC 00:00 开 / 23:59:59 关
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
def _arg(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else None
ONLY = set(_arg("--only").split(",")) if _arg("--only") else None
BATCH = None
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

S93 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
       "1900,1910,1930,1960,1980,2000,2010,2030,2040,2050,2060,2080,2100,2110,2120,2140,2160,2180,2190,2200,"
       "2240,2280,2290,2320,2360,2370,2400,2430,2440,2470,2480,2510,2520,2550,2560,2570,2580,2590,2600,2610,"
       "2620,2630,2640,2650,2660,2670,2680,2690,2700,2710,2720,2730,2740,2750,2760,2770,2780,2790,2800,2810,"
       "2820,2830,2840,2850,2860,2870,2880,2890,2900,2910,2920,2930,2940").split(",")
assert len(S93) == len(set(S93)) == 93 and "9998" not in S93

BOUND = {"103912"}   # 随 100652 带出，不单提
NEVER = {"100657", "150501",
         "10072106", "10072107", "10072108", "10072109"}

def ms(s):
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

def W(a, b):
    return ("2026-%s 00:00:00" % a, "2026-%s 23:59:59" % b)

ITEMS = [  # (批, cfg, 名, ac, rk, 窗口)
    ("now",   "106113", "金秋黑金鉴藏册(集卡册)",      0, 0, W("11-16", "12-06")),   # 带 ChainPack920/Shop163/鉴赏证2081006
    ("now",   "106153", "黑金至尊特惠礼包直购位",      0, 0, W("11-16", "12-06")),   # 礼包2081007
    ("now",   "102815", "航海之路P1-艾琳娜",           0, 0, W("11-16", "11-20")),   # GS 带 101358/101841/100653/103911
    ("now",   "102268", "巡航通行证P1",                0, 0, W("11-16", "11-20")),
    ("now",   "106111", "黑天鹅典藏-皮肤阶梯礼包",     0, 0, W("11-18", "11-25")),
    ("now",   "100691", "黑五省省卡",                  0, 0, W("11-18", "11-22")),   # 结束日待用户确认（总表跟福箱到11-22）
    ("later", "102816", "航海之路P2-克里斯塔尔",       0, 0, W("11-21", "11-24")),   # P1 结束后才能提
    ("later", "102269", "巡航通行证P2",                0, 0, W("11-21", "11-24")),
    ("later", "102817", "航海之路P3-爱莉希雅",         0, 0, W("11-25", "11-29")),
    ("later", "102277", "巡航通行证P3",                0, 0, W("11-25", "11-29")),
    ("later", "102818", "航海之路P4-星璃",             0, 0, W("11-30", "12-06")),
    ("later", "102276", "巡航通行证P4",                0, 0, W("11-30", "12-06")),
]
BSEL = _arg("--batch") or "now"
PLAN = [(bt, c, "26黑五节-" + n, ac, rk, st, en, S93) for bt, c, n, ac, rk, (st, en) in ITEMS if BSEL in ("all", bt)]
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

print("[prod] 黑五 DLC4781 放行批 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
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
    allsv = set(S93)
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

if GO and any(x[0] == "later" for x in PLAN) and "--force-later" not in sys.argv:
    print("❌ later 批（航海P2~P4）必须等上一期结束后单独提：加 --batch later --only <cfg> --force-later"); sys.exit(4)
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
