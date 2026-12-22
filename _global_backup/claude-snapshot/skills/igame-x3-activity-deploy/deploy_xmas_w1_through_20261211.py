# -*- coding: utf-8 -*-
"""X3 圣诞第 1 周 + 贯穿全程 prod 提单（2026-12-11，用户「igame可以提单子了，只提第一周和贯穿单子」）。
用法: python deploy_xmas_w1_through_20261211.py [--go] [--only <cfg>[,<cfg>]]   默认 dry-run。
排期真源 = KB 皮肤投放盘点_20261209/build.py OUTLETS（12-11 版）：第 1 周 12-14~20，贯穿 12-14~01-03（UTC）。
服口径同 deploy_xmas_cardbook_entry_20261211.py：开日开服满 35 天、MergeTo 空、ServerType 空/0、在 iGame 下拉框；剔 9998/100/102/400/410。
ac/rk 照黑五 W1：福箱/酒馆 1/1（CrossServerRank=1），许愿池 1/0，其余 0/0。
随宿主不单提（ActvGroupSchedule）：10072155←10072154；10072156~159←10072152；10072432←10072431。
本批不提：10072301 鉴藏册入口（已有单 15773）、10072431 纪念册 S1（12-24 起，随整包）、109401 远航赛（常规周期单）。
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib, csv, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
def _arg(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else None
ONLY = set(_arg("--only").split(",")) if _arg("--only") else None
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

def ms(s):
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

# --- 服列表现算 ---
dd = json.loads(subprocess.check_output(["node", "C:/x3-project/.agents/skills/igame-skill/scripts/igame-query.js",
                                         "--game", "x3", "read", "_common/global_game_info/getServers", "{}"]).decode("utf-8"))
DROP = {d["id"] for d in dd["data"]}
_tsv = subprocess.check_output(["git", "-C", "C:/x3-project", "show", "origin/master:gdconfig/tsv/Server__Server.tsv"])
SRV = [r for r in csv.reader(io.StringIO(_tsv.decode("utf-8", "replace")), delimiter="\t") if r and r[0].isdigit()]
EXCL = {"9998", "100", "102", "400", "410"}
def servers_for(open_day):
    cut = (datetime.date(2026, int(open_day[:2]), int(open_day[3:])) - datetime.timedelta(days=35)).isoformat()
    return [r[0] for r in SRV if not r[2].strip() and r[3][:10] <= cut and r[0] in DROP
            and r[0] not in EXCL and r[6].strip() in ("", "0")]

BOUND = {"10072155", "10072156", "10072157", "10072158", "10072159", "10072432"}
NEVER = {"10072301", "10072431", "109401", "10072406", "106156", "106157", "10072401"}
W1 = ("2026-12-14 00:00:00", "2026-12-20 23:59:59")
TH = ("2026-12-14 00:00:00", "2027-01-03 23:59:59")
ITEMS = [  # (批, cfg, 名, ac, rk, 窗口)
    ("W1", "10072142", "圣诞福箱", 1, 1, W1),
    ("W1", "10072143", "福箱通行证", 0, 0, W1),
    ("W1", "10072144", "圣诞珍宝集市", 0, 0, W1),
    ("W1", "10072145", "圣诞酒馆", 1, 1, W1),
    ("W1", "10072146", "许愿池", 1, 0, W1),
    ("W1", "10072151", "圣诞倒数日历", 0, 0, W1),
    ("W1", "10072154", "圣诞累充(带每日豪礼10072155)", 0, 0, W1),
    ("W1", "150901", "圣诞幸运转盘(小额随机)", 0, 0, W1),
    ("W1", "10072152", "航海之路P1(带巡航集市/拼图/航海累充/每日豪礼)", 0, 0, W1),
    ("W1", "10072153", "巡航通行证", 0, 0, W1),
    # 10072150 限时抢购第1轮：12-11 用户「抢购先不上了，只上折扣券」，15794 已撤回
    ("W1", "103747", "圣诞折扣券第1轮", 0, 0, ("2026-12-18 00:00:00", "2026-12-20 23:59:59")),
    ("W1", "106154", "圣夜松翠换装礼包(凌霜104305)", 0, 0, W1),
    ("TH", "10072147", "圣诞挚礼(全程累充)", 0, 0, TH),
    ("W1", "10072149", "圣诞每日礼包", 0, 0, W1),   # 12-11 用户：每日礼包只开前 7 天（P1 每日礼包）；15798 撤回重提
    ("TH", "10072148", "圣诞预购", 0, 0, TH),
]
s = servers_for("12-14")
assert len(s) == len(set(s)) and len(s) >= 80, len(s)
PLAN = [(b, c, "26圣诞节-" + ("W1-" if b == "W1" else "贯穿-") + n, ac, rk, st, en, s) for b, c, n, ac, rk, (st, en) in ITEMS]
assert len(PLAN) == 15 and len({p[1] for p in PLAN}) == 15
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

print("[prod] 圣诞第1周+贯穿 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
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
    allsv = set(s for p in PLAN for s in p[7])
    dead = [s for s in allsv if s in srvt and (srvt[s][2] or "").strip()]
    unknown = [s for s in allsv if s not in srvt]
    print("\n[闸①] 死服 %d %s ; 不在 Server 表 %d %s" % (len(dead), dead, len(unknown), unknown))
    if dead or unknown:
        print("❌ 服列表有死服/未知服，停"); sys.exit(2)
except subprocess.CalledProcessError as e:
    print("\n[闸①] ❌ 读 Server 表失败，停:", repr(e)[:100]); sys.exit(2)

# --- 闸② 同 cfg + 同服 + 时间重叠 查重 ---
ex = []
for pi in (1, 2, 3, 4, 5, 6):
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
    if a.get("status") not in (2, 4, 5, 7, 9, 14, 17):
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
