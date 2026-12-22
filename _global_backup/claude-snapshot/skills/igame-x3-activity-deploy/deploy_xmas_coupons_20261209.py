# -*- coding: utf-8 -*-
"""X3 圣诞两券 prod 提单（2026-12-09：折扣券两轮 + 双倍券，用户 12-09 定排期）。
用法: python deploy_xmas_flashsale_20261209.py [--go] [--only <cfg>[,<cfg>]]   默认 dry-run。
口径（照黑五 deploy_blackfriday_w1_20261113.py）：
  - 每期服 = 该期开日开服满 35 天（Server.OpenTime <= 开日-35d）、MergeTo 空、ServerType 空/0、在 iGame 下拉框里；
    剔 9998 / 100 / 102 / 400 / 410。运行时现算（下拉框 + origin/master Server 表），不写死。
  - 配置：10072150 / 10072160 / 10072161 第 1 包已合，AO 圣诞皮、TC=0（iGame 控时），货架 82142/82143/82144
    （ActvFlashSale 8233/8234/8235，UTC 02/10/18 各 2h，每场每档限 1）。
  - 窗口：排期 v1.13 = 12-12~13 / 12-24~25 / 12-30~31，UTC 00:00 开 / 23:59:59 关。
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
    cut = (datetime.date(2027 if open_day.startswith("01") else 2026, int(open_day[:2]), int(open_day[3:])) - datetime.timedelta(days=35)).isoformat()
    return [r[0] for r in SRV if not r[2].strip() and r[3][:10] <= cut and r[0] in DROP
            and r[0] not in EXCL and r[6].strip() in ("", "0")]

ITEMS = [  # (cfg, 名, 开日, 关日)   用户 12-09：两券不重合，双倍券放圣诞主周期，折扣券两轮放两边
    ("103747", "圣诞折扣券第1轮",       "12-18", "12-20"),
    ("103740", "圣诞双倍券-领券",       "12-24", "12-30"),
    ("103741", "圣诞双倍券-礼包专区",   "12-24", "12-30"),
    ("103748", "跨年折扣券第2轮",       "12-31", "01-02"),
]
PLAN = []
for c, n, a, b in ITEMS:
    s = servers_for(a)
    assert len(s) == len(set(s)) and len(s) >= 80, (c, len(s))
    PLAN.append(("XS", c, "26圣诞节-" + n, 0, 0, ("2027" if a.startswith("01") else "2026") + "-%s 00:00:00" % a, ("2027" if b.startswith("01") else "2026") + "-%s 23:59:59" % b, s))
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

print("[prod] 圣诞两券 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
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
