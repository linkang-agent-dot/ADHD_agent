# -*- coding: utf-8 -*-
"""X3 二周年庆【第二轮·新服批】W1+W2 批量部署（prod）—— 18 张单。
用法: python deploy_anniv_r2_w1w2_20260921.py [--go]   (默认 dry-run)

服列表 = S12（第一轮 S94 上限 2630，本轮从 2640 接上）：
  D35+ @ 09-22（开服 ≤ 08-18）规则出 2640~2740 共 11 服；
  2750（08-19 开服，09-22 为 D34）= 用户 2026-09-21 手动放行，非规则筛出。
窗口（全 UTC）：
  W1 D0  09-22 00:00:00 ~ 10-01 23:59:59 (10天)  7 张
  W1 D3  09-25 00:00:00 ~ 10-01 23:59:59 ( 7天)  3 张
  周末   106108 09-29~10-18(20天) ; 101037 10-03 单天(周六，09-21 从 09-29 周二挪)  2 张
  W2 D10 10-02 00:00:00 ~ 10-08 23:59:59 ( 7天)  3 张
  W2 D12 10-04 00:00:00 ~ 10-08 23:59:59 ( 5天)  3 张

☠ 禁止单独提（有 ActvGroupSchedule 绑定行，随宿主自动带出；第一轮误提造成双实例、擦了 192 条 GM 单）：
   100604/103904/101348/101833 随 102806 ; 103903 随 100601 ;
   101034 随 101033 ; 101039/103905 随 101030 ;
   100621/101349/101835/103904/106106 随 102805
☠ 105607 庆典之约(拜访) 属 W3，不在本批（iGame 真值：它只有 09-21~09-27 的单）。
"""
import json, ssl, urllib.request, calendar, io, sys, time, datetime, pathlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
GO = "--go" in sys.argv
# --only <cfg>[,<cfg>...] 只处理这些 cfg（补提/改期时用，避免重跑把已提的单再提一遍）
ONLY = None
for _i, _a in enumerate(sys.argv):
    if _a == "--only" and _i + 1 < len(sys.argv):
        ONLY = set(sys.argv[_i + 1].split(","))
HOST = "https://webgw-cn.tap4fun.com"; UI = "https://igame.tap4fun.com"

S12 = "2640,2650,2660,2670,2680,2690,2700,2710,2720,2730,2740,2750".split(",")
assert len(S12) == 12, "服数应为 12，实为 %d" % len(S12)
assert len(set(S12)) == 12, "服列表有重复"

# 绑定子活动黑名单：出现在 PLAN 里就是配错了
BOUND = {"100604","103904","101348","101833","103903","101034","101039","103905",
         "100621","101349","101835","106106","100622","101350","101834","103902"}

def ms(s):  # 'YYYY-MM-DD HH:MM:SS' UTC -> ms
    return calendar.timegm(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timetuple()) * 1000

W1A = ("2026-09-22 00:00:00", "2026-10-01 23:59:59")
W1B = ("2026-09-25 00:00:00", "2026-10-01 23:59:59")
W2A = ("2026-10-02 00:00:00", "2026-10-08 23:59:59")
W2B = ("2026-10-04 00:00:00", "2026-10-08 23:59:59")

# (cfgId, 单名, acrossServer, acrossServerRank, 开启, 结束)
PLAN = [
    # ---- W1 D0 批 (7) ----
    ("101031",  "26周年庆R2-周年福箱W1",        1, 1, *W1A),
    ("101346",  "26周年庆R2-周年珍宝集市",      0, 0, *W1A),
    ("102259",  "26周年庆R2-福箱通行证W1",      0, 0, *W1A),
    ("101408",  "26周年庆R2-周年签到W1",        0, 0, *W1A),
    ("100601",  "26周年庆R2-周年累充W1",        0, 0, *W1A),
    ("105015",  "26周年庆R2-许愿池",            1, 0, *W1A),
    ("10071706","26周年庆R2-周年酒馆",          1, 1, *W1A),
    # ---- W1 D3 批 (3) ----
    ("102806",  "26周年庆R2-大富翁W1凌霜",      0, 0, *W1B),
    ("102257",  "26周年庆R2-巡游通行证W1",      0, 0, *W1B),
    ("102995",  "26周年庆R2-每日礼包W1",        0, 0, *W1B),
    # ---- 周末档 (2) ----
    ("106108",  "26周年庆R2-月影华裳皮肤阶梯",  0, 0, "2026-09-29 00:00:00", "2026-10-18 23:59:59"),
    # 2026-09-21 用户拍板挪到周六：首提 14874(09-29 周二) 已由用户在 iGame 撤回(status=19)，本行改为 10-03 补提。
    ("101037",  "26周年庆R2-限时抢购",          0, 0, "2026-10-03 00:00:00", "2026-10-03 23:59:59"),
    # ---- W2 D10 批 (3) ----
    ("101033",  "26周年庆R2-扭蛋机W2",          0, 0, *W2A),
    ("101030",  "26周年庆R2-庆典弹弹乐",        1, 1, *W2A),
    ("108202",  "26周年庆R2-星光集结W2",        1, 0, *W2A),
    # ---- W2 D12 批 (3) ----
    ("102805",  "26周年庆R2-大富翁W2赛米拉",    0, 0, *W2B),
    ("102997",  "26周年庆R2-每日礼包W2",        0, 0, *W2B),
    ("102260",  "26周年庆R2-巡游通行证W2",      0, 0, *W2B),
]
assert len(PLAN) == 18, "单数应为 18，实为 %d" % len(PLAN)
if ONLY:
    PLAN = [t for t in PLAN if t[0] in ONLY]
    assert PLAN, "--only 过滤后没有单可提：%s" % sorted(ONLY)
bad = [c for c, *_ in PLAN if c in BOUND]
assert not bad, "PLAN 里混进了有绑定行的子活动（禁止单独提）: %s" % bad
assert "105607" not in [c for c, *_ in PLAN], "105607 拜访属 W3，不在本批"

auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"],
     "clientid": auth.get("clientId") or auth.get("clientid"), "content-type": "application/json",
     "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"),
     "origin": UI, "referer": UI + "/"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE

payload = []
for cfg, name, ac, ar, st, en in PLAN:
    payload.append({"activityConfigId": cfg, "previewTime": 0, "endShowTime": 0,
                    "startTime": ms(st), "endTime": ms(en),
                    "acrossServer": ac, "acrossServerRank": ar,
                    "name": name, "servers": [S12]})

print("[prod] X3 二周年庆【第二轮·新服批】W1+W2 → %d 张单%s" % (len(payload), "" if GO else "   [DRY-RUN]"))
print("服列表 S12(%d): %s\n" % (len(S12), ",".join(S12)))
print("%-3s %-9s %-6s %-5s %-28s %-19s %-19s %s" % ("#", "cfg", "across", "rank", "单名", "开启UTC", "结束UTC", "时长"))
for i, (p, (cfg, name, ac, ar, st, en)) in enumerate(zip(payload, PLAN), 1):
    days = (p["endTime"] - p["startTime"]) / 86400000
    print("%-3d %-9s %-6d %-5d %-28s %-19s %-19s %.1f天" % (i, cfg, ac, ar, name[:28], st, en, days))

# --- 闸① 服列表死服复检（配置仓 Server 表） ---
try:
    import csv, subprocess
    tsv = subprocess.check_output(["git", "show", "origin/dev_festival:tsv/Server__Server.tsv"],
                                  cwd=r"C:\x3-project\gdconfig")
    srv = {r[0]: r for r in csv.reader(io.StringIO(tsv.decode("utf-8", "replace")), delimiter="\t")
           if r and r[0].isdigit()}
    dead = [s for s in S12 if s in srv and (srv[s][2] or "").strip()]
    unknown = [s for s in S12 if s not in srv]
    print("\n[闸①] 死服 %d 个 %s ; 不在 Server 表 %d 个 %s" % (len(dead), dead, len(unknown), unknown))
    if dead or unknown:
        print("❌ 服列表有死服/未知服，停"); sys.exit(2)
except Exception as e:
    print("\n[闸①] ⚠️ 跳过死服复检:", repr(e)[:100])

# --- 闸② 同 cfg + 同服 + 时间重叠 查重 ---
ex = []
for pi in (1, 2, 3):
    r = urllib.request.urlopen(urllib.request.Request(
        HOST + "/ark/activity/list?pageIndex=%d&pageSize=300" % pi,
        headers={k: v for k, v in H.items() if k != "content-type"}), timeout=120, context=ctx)
    j = json.loads(r.read().decode("utf-8", "replace"))
    d = j.get("data") if isinstance(j, dict) else j
    if not d: break
    ex += d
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
print("[闸②] 扫描既有单 %d 行" % len(ex))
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
