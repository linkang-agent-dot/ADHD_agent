# -*- coding: utf-8 -*-
"""万圣福箱池1（阿迪娜）批次2：福箱BP + 珍宝集市期1 + 累充（送钥匙）+ 每日豪礼

克隆源（周年池1 凌霜线现状终态）→ 新号：
  福箱BP     AO 102259 / BPS 2259 / 奖励组 165(16501-16520) / 三轨 63001-63060 / 包 130061,130062
          →  AO 102262 / BPS 2264 / 奖励组 170(17001-17020) / 三轨 66101-66160 / 包 130084,130085
  集市期1    AO 101346 / Exchange 1346(134601-134613)  →  AO 101352 / Exchange 1352(135201-135213)
  累充       AO 100601 / ActvTask CID 601(60111-60120) / 奖励 60150-60159
          →  AO 100614 / CID 624(62401-62410) / 奖励 66041-66050
  每日豪礼   AO 103903 / KvkTask 组 3903(行 111) / 奖励 15720003
          →  AO 103907 / 组 3907(行 115) / 奖励 66051 ；GroupSchedule 10753 + EmbeddedTask 9 挂到 100614
Reward 行 id 续用本案专用段 16107000-16107999（批次1 用到 16107099）。
"""
from hw_common import *

report = []
TOPRES = {"1226": KEY, "1227": MEDAL}
map_top = lambda v: "|".join(TOPRES.get(x, x) for x in v.split("|")) if v else v

# ------------------------------------------------------------------ Reward
f = "Reward__Reward.tsv"
L = read(f)
BP_SRC = [str(63001 + i) for i in range(60)]
BP_MAP = {s: str(66101 + i) for i, s in enumerate(BP_SRC)}
RC_SRC = [str(60150 + i) for i in range(10)]
RC_MAP = {s: str(66041 + i) for i, s in enumerate(RC_SRC)}
DAILY_MAP = {"15720003": "66051"}
G = {}
G.update(BP_MAP); G.update(RC_MAP); G.update(DAILY_MAP)
assert_absent(L, G.values(), "Reward 组", col=1)
used = [int(ln.split("\t")[0]) for ln in L if ln.split("\t")[0].isdigit() and 16107000 <= int(ln.split("\t")[0]) < 16108000]
seq = max(used) + 1
assert seq == 16107100, "本案专用段起点异常: %d" % seq
seq0 = seq
out = []
for s, d in G.items():
    rows, seq = clone_reward_group(L, s, d, seq, ITEM_MAP, NOTE_MAP)
    out += rows
assert seq < 16108000
append_tail(L, out)
assert_reward_group_sane(L, G.values())
write(f, L)
report.append("Reward +%d 组 / %d 行（%d-%d）" % (len(G), len(out), seq0, seq - 1))

# ------------------------------------------------------------------ 福箱 BP
f = "ActvBattlePassScore__BattlePassScore.tsv"
L = read(f)
assert_absent(L, ["2264"], "BattlePassScore")
insert_after(L, find_idx(L, "2263") if rows_where(L, 0, "2263") else find_idx(L, "2259"),
             [clone_row(L, "2259", "2264", {1: "26万圣节-福箱通行证-W1-W2 阿迪娜", 4: "130084|130085", 5: "170"})])
write(f, L)

f = "ActvBattlePassScore__BattlePassScoreReward.tsv"
L = read(f)
src = rows_where(L, 1, "165")
assert len(src) == 20
new_ids = [str(17000 + lv) for lv in range(1, 21)]      # 铁律：行 id = 组×100 + 等级
assert_absent(L, new_ids, "BattlePassScoreReward")
rows = []
for ix in src:
    r = L[ix].split("\t")
    lv = int(r[2])
    r[0], r[1] = str(17000 + lv), "170"
    for c in (4, 5, 6):
        r[c] = BP_MAP[r[c]]
    if len(r) > 8 and r[8]:
        r[8] = r[8].replace("周年", "万圣").replace("凌霜", "阿迪娜")
    rows.append("\t".join(r))
insert_after(L, max(rows_where(L, 1, "169") + src), rows)
write(f, L)

f = "Pack__Pack.tsv"
L = read(f)
assert_absent(L, ["130084", "130085"], "Pack")
rows = []
for s, d in (("130061", "130084"), ("130062", "130085")):
    r = L[find_idx(L, s)].split("\t")
    r[0] = d
    r[2] = r[2].replace("周年福箱", "万圣福箱").replace("凌霜", "阿迪娜")
    r[35] = r[35].replace("周年福箱", "万圣福箱").replace("凌霜", "阿迪娜")
    rows.append("\t".join(r))
insert_after(L, find_idx(L, "130083"), rows)
write(f, L)
report.append("福箱BP: BPS 2264 / 组170(17001-17020) / 三轨 66101-66160 / 包 130084,130085")

# ------------------------------------------------------------------ 珍宝集市期1
f = "ActvExchange__ActvExchange.tsv"
L = read(f)
src = rows_where(L, 1, "1346")
assert len(src) == 13
new = [str(135201 + i) for i in range(13)]
assert_absent(L, new, "ActvExchange")
rows = []
for i, ix in enumerate(src):
    r = L[ix].split("\t")
    r[0], r[1] = new[i], "1352"
    if r[3] in ITEM_MAP:
        r[3] = ITEM_MAP[r[3]][0]          # 只有 134602 头像框档命中；备注列 r[4] 原样
    assert r[6] == "1227", "集市货币不是 1227: %s" % r[0]
    r[6] = MEDAL
    rows.append("\t".join(r))
insert_after(L, max(src + rows_where(L, 1, "1351")), rows)
write(f, L)
report.append("集市: Exchange 1352（135201-135213，货币 1235，头像框档 → %s）" % IT_FRAME)

# ------------------------------------------------------------------ 累充 ActvTask
f = "ActvTask__ActvTask.tsv"
L = read(f)
src = rows_where(L, 2, "601")
assert len(src) == 10
new = [str(62401 + i) for i in range(10)]
assert_absent(L, new, "ActvTask")
assert not rows_where(L, 2, "624"), "ActvTask CID 624 已占"
rows = []
for i, ix in enumerate(src):
    r = L[ix].split("\t")
    assert r[5] == "601"
    r[0], r[2], r[5], r[8] = new[i], "624", "624", RC_MAP[r[8]]
    rows.append("\t".join(r))
insert_after(L, max(src), rows)
write(f, L)

# ------------------------------------------------------------------ 每日豪礼 KvkTask
f = "ActvKVKTask__ActvKvkTask.tsv"
L = read(f)
assert_absent(L, ["115"], "ActvKvkTask")
assert not rows_where(L, 1, "3907")
insert_after(L, find_idx(L, "111"), [clone_row(L, "111", "115", {1: "3907", 8: "66051"})])
write(f, L)
report.append("累充: ActvTask CID 624（62401-62410）· 每日豪礼: KvkTask 115 组 3907")

# ------------------------------------------------------------------ ActvOnline ×4
f = "ActvOnline__ActvOnline.tsv"
L = read(f)
assert_absent(L, ["102262", "101352", "100614", "103907"], "ActvOnline")
chain_paid = ["212002", "212004", "212006", "212008", "212010", "212012"]
wl = "|".join(["130084", "130085", "130086", "130087", "130088", "130089", "130090"] + chain_paid)
spec = [
    ("102259", "102262", {1: "26万圣节-福箱通行证-W1-W2 阿迪娜", 2: "福箱通行证",
                          3: "开启万圣福箱，解锁通行证豪华奖励！", 4: "2264"}),
    ("101346", "101352", {1: "26万圣节-万圣珍宝集市-期1 阿迪娜 W1-W2", 2: "万圣珍宝集市",
                          3: "消耗万圣纪念勋章，兑换珍稀道具与外显！", 4: "1352"}),
    ("100601", "100614", {1: "26万圣节-万圣累充(W1-W2 送万圣夜钥匙)", 2: "万圣累充",
                          3: "累计充值领取万圣节珍稀奖励！", 4: "624", 49: wl}),
    ("103903", "103907", {1: "26万圣节-每日充值任务(随万圣累充 W1-W2)", 2: "每日豪礼",
                          3: "每日购买任意礼包，即可领取万圣夜钥匙好礼！次日刷新。", 4: "3907"}),
]
for s, d, sets in spec:
    r = L[find_idx(L, s)].split("\t")
    r[0] = d
    for c, v in sets.items():
        r[c] = v
    r[33] = map_top(r[33])
    r[38] = HUB
    assert r[43] == "1", "%s shield 不是 1" % s
    insert_after(L, find_idx(L, "101041") if d == "102262" else find_idx(L, s), ["\t".join(r)])
write(f, L)
report.append("ActvOnline +4: 102262 福箱BP / 101352 集市 / 100614 累充(白名单 %d 包，待其他万圣模块追加) / 103907 每日豪礼" % len(wl.split("|")))

# ------------------------------------------------------------------ 绑定 + 嵌入
f = "ActvOnline__ActvGroupSchedule.tsv"
L = read(f)
assert_absent(L, ["10753"], "GroupSchedule")
insert_after(L, find_idx(L, "10752"), [clone_row(L, "10747", "10753", {
    2: "100614", 3: "26万圣节-万圣累充", 4: "103907", 5: "每日豪礼-万圣夜钥匙"})])
write(f, L)
f = "ActvOnline__ActvEmbeddedTask.tsv"
L = read(f)
assert_absent(L, ["9"], "EmbeddedTask")
insert_after(L, find_idx(L, "8"), [clone_row(L, "2", "9", {2: "100614", 3: "103907"})])
write(f, L)
report.append("GroupSchedule 10753（100614→103907 随宿主）· EmbeddedTask 9（并进累充界面）")

print("\n".join(report))
