# -*- coding: utf-8 -*-
"""X3 圣诞第 2 周 prod 提单（2026-12-18，用户「做一下week2后台活动上线，先别提交，我过一下」）。
用法: python deploy_xmas_w2_20261218.py [--go] [--only <cfg>[,<cfg>]] [--with-optional]   默认 dry-run。
骨架照 deploy_xmas_w1_through_20261211.py；排期 = 皮肤投放盘点 build.py OUTLETS + 12-18 安排 DDL 表（大富翁 P2 只开 5 天）。
服口径（12-18 用户定）：沿用第 1 周福箱单 15784 的服，只剔之后合服 / 不在下拉框的，不加新服。
ac/rk：ActvOnline.CrossServerRank=1 的单 1/1（加冕榜 10072166、礼物工坊 10072201），其余 0/0。
随宿主不单提（origin/master ActvGroupSchedule 实查 12-18）：
  10072164/165/167 ← 10072162；10072202/203/204/205/207/208 ← 10072201；10072403/404/405/10072159 ← 10072401。
  没有 GS 行、要单提的：10072163 挖孔通行证、10072166 加冕榜、10072206 工坊排行页签、10072402 巡航通行证 P2。
OPTIONAL（默认不提，加 --with-optional 才进）：见 ITEMS 里标 OPT 的行，各自原因写在行尾。
本批不提：10072406~409 航海之路 P3（12-11 定异族替代 P3）、星辉礼堡（无 AO）、10072431 纪念册 S1（随 12-24 整包）。
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib, csv, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
WITH_OPT = "--with-optional" in sys.argv
def _arg(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else None
ONLY = set(_arg("--only").split(",")) if _arg("--only") else None
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

def ms(s):
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

# --- 服列表现算 ---
dd = json.loads(subprocess.check_output(["node", "C:/x3-project/.agents/skills/igame-skill/scripts/igame-query.js",
                                         "--game", "x3", "read", "_common/global_game_info/getServers", "{}"]).decode("utf-8"))
if not dd.get("success", True) or "data" not in dd:
    print("❌ getServers 失败（多半 token 过期）:", dd); sys.exit(4)
DROP = {d["id"] for d in dd["data"]}
_tsv = subprocess.check_output(["git", "-C", "C:/x3-project", "show", "origin/master:gdconfig/tsv/Server__Server.tsv"])
SRV = [r for r in csv.reader(io.StringIO(_tsv.decode("utf-8", "replace")), delimiter="\t") if r and r[0].isdigit()]
EXCL = {"9998", "100", "102", "400", "410"}
# 12-18 用户：「节日的内容别乱加服」⇒ 整个节日沿用第 1 周的服（W1 福箱单 15784），只剔之后合服/下架的，不按开服天数加新服
W1_BASE_TICKET = 15784
def _w1_servers():
    auth0 = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
    h0 = {"accept": "*/*", "authorization": "Bearer " + auth0["token"], "clientid": auth0.get("clientId"),
          "gameid": auth0.get("gameId", "1090"), "regionid": auth0.get("regionId", "201"), "origin": UI, "referer": UI + "/"}
    c0 = ssl.create_default_context(); c0.check_hostname = False; c0.verify_mode = ssl.CERT_NONE
    for pi in range(1, 9):
        j = json.loads(urllib.request.urlopen(urllib.request.Request(
            HOST + "/ark/activity/list?pageIndex=%d&pageSize=300" % pi, headers=h0), timeout=120, context=c0).read())
        for a in (j.get("data") or []):
            if a["id"] == W1_BASE_TICKET:
                return [x for g in a["servers"] for x in g]
        if not j.get("data"): break
    raise SystemExit("❌ 找不到第 1 周基准单 %d" % W1_BASE_TICKET)
W1S = _w1_servers()
_alive = {r[0] for r in SRV if not r[2].strip()}
W1_DROPPED = sorted(x for x in W1S if x not in _alive or x not in DROP)
def servers_for(open_day):
    return [x for x in W1S if x in _alive and x in DROP]

BOUND = {"10072164", "10072165", "10072167", "10072202", "10072203", "10072204", "10072205", "10072207",
         "10072208", "10072403", "10072404", "10072405", "10072159"}
NEVER = {"10072406", "10072407", "10072431", "10072301", "109401"}
W2 = ("2026-12-21 00:00:00", "2026-12-27 23:59:59")
P2 = ("2026-12-21 00:00:00", "2026-12-25 23:59:59")       # 12-18 DDL：普通大富翁 P2 只开 5 天
DBL1 = ("2026-12-21 00:00:00", "2026-12-24 23:59:59")     # 12-18 用户：双倍券拆两轮 21~24 / 25~30（原 15765/15766 12-24~30 已撤回）
DBL2 = ("2026-12-25 00:00:00", "2026-12-30 23:59:59")
ITEMS = [  # (批, cfg, 名, ac, rk, 窗口, 开日)
    ("W2", "10072162", "挖孔·极地冰海寻宝(带累充/每日豪礼/拼图)", 0, 0, W2, "12-21"),
    ("W2", "10072163", "挖孔·极地冰海通行证", 0, 0, W2, "12-21"),
    ("W2", "10072166", "挖孔·极光星海加冕跨服榜", 1, 1, W2, "12-21"),
    ("W2", "10072201", "圣诞礼物工坊(带任务/特惠/冲刺/兑换/战令/拼图)", 1, 1, W2, "12-21"),
    ("W2", "10072206", "圣诞礼物工坊·排行页签", 0, 0, W2, "12-21"),
    ("W2", "10072401", "航海之路P2(带集市/拼图/累充/每日豪礼)", 0, 0, P2, "12-21"),
    ("W2", "10072402", "巡航通行证P2", 0, 0, P2, "12-21"),
    # 10072149 第二周每日礼包：12-18 用户「第二周每日礼包先不上」
    ("W2", "106157", "糖杖小红帽典藏阶梯", 0, 0, W2, "12-21"),
    ("W2", "103740", "领双倍券R1", 0, 0, DBL1, "12-21"),
    ("W2", "103741", "双倍券礼包专区R1", 0, 0, DBL1, "12-21"),
    ("W2", "103740", "领双倍券R2", 0, 0, DBL2, "12-25"),
    ("W2", "103741", "双倍券礼包专区R2", 0, 0, DBL2, "12-25"),
    # OPT ① 拜访：master 奖励还是占位 航海罗盘1057（冰晶炮弹 !7627 只在 df），窗口待定
    ("OPT", "105610", "拜访·圣诞之约", 0, 0, ("2026-12-21 00:00:00", "2026-12-30 23:59:59"), "12-21"),
    # OPT ② 限时抢购第 2 轮：12-11 第 1 轮已取消，第 2 轮开不开没定
    ("OPT", "10072160", "限时抢购第2轮", 0, 0, ("2026-12-24 00:00:00", "2026-12-25 23:59:59"), "12-24"),
]
if not WITH_OPT:
    ITEMS = [x for x in ITEMS if x[0] != "OPT"]
PLAN = [(b, c, "26圣诞节-W2-" + n, ac, rk, st, en, servers_for(od)) for b, c, n, ac, rk, (st, en), od in ITEMS]
for p in PLAN:
    assert len(p[7]) == len(set(p[7])) and len(p[7]) >= 80, (p[1], len(p[7]))
print("服口径：沿用第 1 周单 %d 的 %d 服，剔已合服/不在下拉框 %s → %d 服" % (W1_BASE_TICKET, len(W1S), W1_DROPPED, len(PLAN[0][7])))
assert len({(p[1], p[5]) for p in PLAN}) == len(PLAN)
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

print("[prod] 圣诞第2周 → %d 张单%s\n" % (len(payload), "" if GO else "   [DRY-RUN]"))
print("%-3s %-4s %-9s %-3s %-3s %-4s %-19s %-19s %s" % ("#", "批", "cfg", "ac", "rk", "服数", "开启UTC", "结束UTC", "单名"))
for i, (b, cfg, name, ac, ar, st, en, srv) in enumerate(PLAN, 1):
    print("%-3d %-4s %-9s %-3d %-3d %-4d %-19s %-19s %s" % (i, b, cfg, ac, ar, len(srv), st, en, name))
base = PLAN[0][7]
for p in PLAN[1:]:
    if p[7] != base:
        print("  ⚠️ %s 服列表与第 1 张不同：多 %s 少 %s" % (p[1], sorted(set(p[7]) - set(base)), sorted(set(base) - set(p[7]))))

# --- 闸① 死服复检 ---
srvt = {r[0]: r for r in SRV}
allsv = set(s for p in PLAN for s in p[7])
dead = [s for s in allsv if s in srvt and (srvt[s][2] or "").strip()]
unknown = [s for s in allsv if s not in srvt]
print("\n[闸①] 死服 %d %s ; 不在 Server 表 %d %s" % (len(dead), dead, len(unknown), unknown))
if dead or unknown:
    print("❌ 服列表有死服/未知服，停"); sys.exit(2)

# --- 闸② 同 cfg + 同服 + 时间重叠 查重；顺带列出本批 cfg 的全部历史单 ---
ex = []
for pi in range(1, 9):
    r = urllib.request.urlopen(urllib.request.Request(
        HOST + "/ark/activity/list?pageIndex=%d&pageSize=300" % pi,
        headers={k: v for k, v in H.items() if k != "content-type"}), timeout=120, context=ctx)
    j = json.loads(r.read().decode("utf-8", "replace"))
    d = j.get("data") if isinstance(j, dict) else j
    if not d: break
    ex += d
f = lambda t: datetime.datetime.utcfromtimestamp(t / 1000).strftime("%m-%d %H:%M") if t else "-"
mine = {p["activityConfigId"] for p in payload}
print("[闸②] 扫描既有单 %d 行；本批 cfg 的既有单（id≥15700）：" % len(ex))
for a in sorted(ex, key=lambda a: a["id"]):
    if str(a.get("activityConfigId")) in mine and a["id"] >= 15700:
        print("   %s cfg=%s st=%s ac/rk=%s/%s %s~%s 服%d %s" % (a["id"], a.get("activityConfigId"), a.get("status"),
              a.get("acrossServer"), a.get("acrossServerRank"), f(a.get("startTime")), f(a.get("endTime")),
              sum(len(g) for g in (a.get("servers") or [])), a.get("name")))
print("   参照：黑五 W2 挖孔/加冕榜（cfg 108502/106031）的 ac/rk：")
for a in ex:
    if str(a.get("activityConfigId")) in ("108502", "106031", "102278") and a["id"] >= 15400:
        print("   %s cfg=%s ac/rk=%s/%s %s" % (a["id"], a.get("activityConfigId"), a.get("acrossServer"), a.get("acrossServerRank"), a.get("name")))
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
    print("  %-4s cfg=%-9s 单号=%-8s %s" % (b, c, x, n))
print("\n⚠️ 林康号提的单停在 status=2 待审核，需他人在 iGame 后台放行（约 2.5h）。")
