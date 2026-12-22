# -*- coding: utf-8 -*-
"""周年庆 块A 批次4：大富翁 W4 海盗期整套（补齐四期结构）

| 项 | 号 | 说明 |
|---|---|---|
| AO | **102809** | 克隆 102807(柳柳)；hub 147；TC=0；**ItemRecycle 加回来**（W4 是末期，全节日只这期回收） |
| ActvVoyage | **2809** | IslandGroup 9 / OtherReward 108 |
| IslandGroup | **9** | 克隆组 5 的 24 格，事件组重指 255-262 |
| EventGroup | **255-262** | 克隆 223-230（奖励内容不变） |
| OtherReward | **108** | ⚠️ **只配前 5 档**（20/100/250/500/700 圈，发通用罗盘/信物）；1000-3000 圈那 5 档要发本期纪念卡，**海盗卡未建 → 故意留空**（缺口要"响"，不拿别期的卡顶位） |
| AchievePack | **111** | 克隆 109(柳柳组)，Target/TriggerParameter 指 2809/102809 |
| ActvImg | `DK_img_Activity_voyage_anniversary_bg_pirate` | 图已出（`美术_W4海盗巡航\`），待注册 Path_Activity |

设计取舍：W4 的 1000-3000 圈阶段奖**宁可空着也不拿 W3 的卡顶位**——
顶位=能一路带上线发错外显（must-check 皮肤/外显大奖铁律，马戏 07-29 撞过）；
空着=真机上那几档直接没有，缺口在验收时一眼就看见。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

SRC_AO, NEW_AO = "102807", "102809"          # 克隆源 = W3 柳柳期
SRC_VOY, NEW_VOY = "2807", "2809"
SRC_ISL, NEW_ISL = "5", "9"                   # 岛屿组克隆源固定用组 5（W1 那套，最原始）
EV_BASE = 255                                 # 新事件组 255-262
NEW_ORW = "108"
SRC_ACH, NEW_ACH = "109", "111"
RECYCLE = "1057,4200100|1058,4200101"         # 末期才配


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def find(lines, rid):
    for i, ln in enumerate(lines):
        if ln.startswith(rid + "\t"):
            return i
    return -1


def tail_split(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


report = []
EVMAP = {str(223 + i): str(EV_BASE + i) for i in range(8)}

# ---------- 1. AO 102809 ----------
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
assert find(lines, NEW_AO) == -1, "AO %s 已存在" % NEW_AO
i = find(lines, SRC_AO)
assert i > 0
r = lines[i].split("\t")
r[0] = NEW_AO
r[1] = "26周年庆-大富翁W4(海盗)"
r[4] = NEW_VOY
r[7] = "0"                                             # TC=0，排期靠 iGame
r[22] = "DK_img_Activity_voyage_anniversary_bg_pirate"  # 新图已出，待注册 Path_Activity
r[38] = "147"                                          # 周年巡航子 hub
r[44] = RECYCLE                                        # ★末期回收
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines)
report.append("AO OK: %s（hub=147 / TC=0 / ItemRecycle 已加回 / bg 指海盗新图）" % NEW_AO)

# ---------- 2. Reward：W4 前 5 档共享通用件，不新建 ----------
SHARED = ["4200001", "4200003", "4200005", "4200007", "4200008"]
LAPS5 = [20, 100, 250, 500, 700]

# ---------- 3. ActvVoyageOtherReward 108（只 5 档） ----------
p = T("ActvVoyage__ActvVoyageOtherReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist = set(ln.split("\t")[2] for ln in lines if len(ln.split("\t")) > 2)
assert NEW_ORW not in exist, "OtherReward 组 %s 已存在" % NEW_ORW
rowids = [int(ln.split("\t")[0]) for ln in lines if ln.split("\t")[0].strip().isdigit()]
row = max(rowids) + 1
new = []
for lap, rw in zip(LAPS5, SHARED):
    new.append("\t".join([str(row), "26周年庆-W4海盗-阶段奖励", NEW_ORW, rw, str(lap)]))
    row += 1
lines.extend(new)
write(p, lines + tail)
report.append("ActvVoyageOtherReward OK: 组 108 仅 5 档（20~700 圈）；**1000/1500/2000/2500/3000 圈故意留空待海盗纪念卡**")

# ---------- 4. ActvVoyageIsland 组 9 ----------
p = T("ActvVoyage__ActvVoyageIsland.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 1 and ln.split("\t")[1] == SRC_ISL]
assert len(src) == 24, "组%s 岛屿行数异常 %d" % (SRC_ISL, len(src))
have = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
assert NEW_ISL not in have, "IslandGroup %s 已存在" % NEW_ISL
new = []
for r0 in src:
    r = list(r0)
    r[0] = NEW_ISL + r0[0][1:]
    r[1] = NEW_ISL
    r[7] = EVMAP[r0[7]]
    new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("ActvVoyageIsland OK: 组 9 共 24 格（事件组已重指 255-262）")

# ---------- 5. ActvVoyageEvent 255-262 ----------
p = T("ActvVoyage__ActvVoyageEvent.tsv")
lines = read(p)
lines, tail = tail_split(lines)
OLD = list(EVMAP.keys())
src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 1 and ln.split("\t")[1] in OLD]
assert len(src) == 48, "源事件组行数异常 %d" % len(src)
have = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
for g in EVMAP.values():
    assert g not in have, "EventGroup %s 已存在" % g
new = []
for r0 in src:
    r = list(r0)
    og = r0[1]; ng = EVMAP[og]
    r[0] = ng + r0[0][len(og):]
    r[1] = ng
    new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("ActvVoyageEvent OK: 组 255-262 共 48 行")

# ---------- 6. ActvVoyage 2809 ----------
p = T("ActvVoyage__ActvVoyage.tsv")
lines = read(p)
lines, tail = tail_split(lines)
assert find(lines, NEW_VOY) == -1, "ActvVoyage %s 已存在" % NEW_VOY
i = find(lines, SRC_VOY)
assert i > 0
r = lines[i].split("\t")
r[0] = NEW_VOY
r[1] = "周年庆航海之路-W4海盗"
r[2] = NEW_ISL
r[6] = NEW_ORW
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines + tail)
report.append("ActvVoyage OK: %s（IslandGroup %s / OtherReward %s）" % (NEW_VOY, NEW_ISL, NEW_ORW))

# ---------- 7. AchievePack 111 ----------
p = T("Pack__AchievePack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
assert find(lines, NEW_ACH) == -1, "AchievePack %s 已存在" % NEW_ACH
i = find(lines, SRC_ACH)
assert i > 0
r = lines[i].split("\t")
r[0] = NEW_ACH
r[5] = NEW_VOY        # Target = 活动内容ID
r[9] = NEW_AO         # TriggerParameter = 活动 cfgID
if len(r) > 11:
    r[11] = "周年庆航海之路-W4海盗-成就礼包（复用礼包数值）"
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines + tail)
report.append("AchievePack OK: 组 %s（Target=%s / TriggerParameter=%s）" % (NEW_ACH, NEW_VOY, NEW_AO))

# ---------- 8. i18n：组 9 岛屿 key 挂进组1 多键行 ----------
isl_rows = {}
for ln in read(T("ActvVoyage__ActvVoyageIsland.tsv")):
    f = ln.split("\t")
    if f and f[0].strip().isdigit():
        isl_rows[f[0]] = f
p = T("i18n/Text__Text.tsv")
lines = read(p)
loc = {}
for i, ln in enumerate(lines):
    for k in ln.split("\t")[0].split("|"):
        if k.startswith("TXT_ActvVoyageIsland_"):
            loc[k] = i
added = 0
for n in range(1, 25):
    src_id, dst_id = str(100 + n), NEW_ISL + ("%02d" % n)
    a, b = isl_rows.get(src_id), isl_rows.get(dst_id)
    assert a and b, "岛屿行缺失 %s/%s" % (src_id, dst_id)
    assert a[5] == b[5] and a[6] == b[6], "组1 与组%s 第%d格文案不同" % (NEW_ISL, n)
    for kind in ("IslandName", "IslandStory"):
        s_key = "TXT_ActvVoyageIsland_%s_%s" % (kind, src_id)
        d_key = "TXT_ActvVoyageIsland_%s_%s" % (kind, dst_id)
        if d_key in loc:
            continue
        assert s_key in loc, "组1 源 key 缺失 " + s_key
        li = loc[s_key]
        f = lines[li].split("\t")
        f[0] = f[0] + "|" + d_key
        lines[li] = "\t".join(f)
        loc[d_key] = li
        added += 1
write(p, lines)
report.append("i18n OK: 组 9 岛屿 key 追加 %d 个" % added)

print("== 周年庆 批次4（大富翁 W4 海盗期）完成 ==")
for x in report:
    print("  +", x)
print("""
四期结构现已齐：
  W1 凌霜  102806 · isl5  · ev223-230 · orw105 · 卡180084
  W2 赛米拉 102805 · isl7  · ev239-246 · orw106 · 卡180085
  W3 柳柳  102807 · isl8  · ev247-254 · orw107 · 卡180087
  W4 海盗  102809 · isl9  · ev255-262 · orw108 · 卡【未建】+ 只配前5档 + **回收在这期**

W4 待补：海盗纪念卡（卡ID要按 origin/dev 现查，dev 上 84-90 已占）→ 建好后补 orw108 的 1000-3000 圈 5 档
""")
