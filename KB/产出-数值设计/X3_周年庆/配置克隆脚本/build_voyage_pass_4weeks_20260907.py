# -*- coding: utf-8 -*-
"""巡游通行证拆 4 期（用户 2026-09-07 拍板）+ 每期至尊轨 Lv1 投放对应表情。

W1 凌霜  = 现有 CID 2257 / AO 102257，改名 W1-W2 → W1（Lv1 至尊组 62541 不动）
W2 赛米拉 = 新建 CID 2261 / AO 102260，BPReward 组 166，Lv1 至尊组 62750(+Item 15480)
W3 柳柳  = 现有 CID 2258 / AO 102258，改名 W3-W4 → W3，组 62641 追行 = Item 15479
W4 海盗  = 新建 CID 2262 / AO 102261，BPReward 组 167，Lv1 至尊组 62751(+Item 15481)

等级曲线照抄（用户拍板走①：20 级 × 1500 积分不动）。
省钱点：新期 20 行等级表的三轨**照抄指向现有 62501-62560**，只有 Lv1 SuperReward 指新组
        ⇒ 只新增 2 个 Reward 组，而不是 120 个。
"""
from __future__ import annotations
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WT = r"C:/x3/gdconfig-emote-pack"


def load(rel):
    p = os.path.join(WT, rel)
    with io.open(p, encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    tr = lines and lines[-1] == ""
    if tr:
        lines = lines[:-1]
    return p, [l.split("\t") for l in lines], nl, tr


def save(p, rows, nl, tr, label):
    out = nl.join("\t".join(r) for r in rows) + (nl if tr else "")
    io.open(p + ".tmp", "w", encoding="utf-8", newline="").write(out)
    os.replace(p + ".tmp", p)
    print("  %-42s %s" % (os.path.basename(p), label))


def idx(rows, key, col=0):
    for i, r in enumerate(rows):
        if len(r) > col and r[col] == key:
            return i
    raise KeyError("%s not found in col%d" % (key, col))


# ============ 1. Reward：W3 追表情行 + 两个新 Lv1 至尊组 ============
p, rows, nl, tr = load("tsv/Reward__Reward.tsv")
used_row = {r[0] for r in rows[6:] if r and r[0]}
used_grp = {r[1] for r in rows[6:] if len(r) > 1 and r[1]}
assert not ({"62750", "62751"} & used_grp), "Reward 组 62750/62751 被占"
ncol = max(len(r) for r in rows[:200])


def rrow(rid, grp, item, name, cnt):
    assert rid not in used_row, "Reward 行 id 撞车 " + rid
    used_row.add(rid)
    r = [""] * ncol
    r[0], r[1], r[2], r[3], r[4], r[5] = rid, grp, "1", item, name, str(cnt)
    r[7], r[8] = "1", "10000"
    r[14] = rid
    return r


# W3：组 62641 要加表情行，但 16103122 已被组 62642 占用（组内行 id 必须连续，
# 见 reference_x3_reward_table_rules）⇒ **整组挪到新的连续 3 空段**，组号 62641 不变、
# 引用方(BPReward 组164 Lv1 SuperReward=62641)不受影响。
W3_BASE = 16106001
old_w3 = [i for i, r in enumerate(rows) if len(r) > 1 and r[1] == "62641"]
assert len(old_w3) == 2, "组 62641 应有 2 行，实际 %d" % len(old_w3)
moved = []
for k, i in enumerate(old_w3):
    r = list(rows[i])
    rid = str(W3_BASE + k)
    assert rid not in used_row, "撞车 " + rid
    used_row.add(rid)
    r[0], r[14] = rid, rid
    moved.append(r)
moved.append(rrow(str(W3_BASE + 2), "62641", "15479", "比心（表情）", 1))
for i in reversed(old_w3):
    del rows[i]
rows.extend(moved)
print("    组 62641 整组重排 → 行 %d-%d（+柳柳表情）" % (W3_BASE, W3_BASE + 2))

# 新组 62750(W2) / 62751(W4)：罗盘×5 + 罗盘×2 + 表情×1，组内行 id 连续
new_groups = [
    ("62750", "16106011", "15480", "举杯庆典（表情）"),
    ("62751", "16106014", "15481", "扬帆（表情）"),
]
blocks = []
for grp, base, emo_item, emo_name in new_groups:
    b = int(base)
    blocks += [
        rrow(str(b), grp, "1057", "航海罗盘", 5),
        rrow(str(b + 1), grp, "1057", "航海罗盘", 2),
        rrow(str(b + 2), grp, emo_item, emo_name, 1),
    ]
rows.extend(blocks)
save(p, rows, nl, tr, "62641 整组重排+柳柳表情 + 新组 62750/62751 共 9 行")

# ============ 2. BattlePassScoreReward：克隆组 163 的 20 行 → 166 / 167 ============
p, rows, nl, tr = load("tsv/ActvBattlePassScore__BattlePassScoreReward.tsv")
used_g = {r[1] for r in rows[6:] if len(r) > 1 and r[1]}
used_i = {r[0] for r in rows[6:] if r and r[0]}
assert not ({"166", "167"} & used_g), "BPReward 组 166/167 被占"
tpl20 = [r for r in rows[6:] if len(r) > 1 and r[1] == "163"]
assert len(tpl20) == 20, "组 163 应有 20 行，实际 %d" % len(tpl20)
for grp, base, lv1super in (("166", 16600, "62750"), ("167", 16700, "62751")):
    blk = []
    for k, src in enumerate(tpl20, start=1):
        r = list(src)
        rid = str(base + k)
        assert rid not in used_i, "BPReward 行 id 撞车 " + rid
        used_i.add(rid)
        r[0], r[1] = rid, grp
        if k == 1:
            r[6] = lv1super           # 只有 Lv1 的至尊轨指新组，其余照抄
        blk.append(r)
    rows.extend(blk)
    print("    组 %s: 20 行（Lv1 SuperReward → %s，其余三轨照抄组163）" % (grp, lv1super))
save(p, rows, nl, tr, "新增组 166/167 各 20 行")

# ============ 3. BattlePassScore：改名 2257/2258 + 新建 2261/2262 ============
p, rows, nl, tr = load("tsv/ActvBattlePassScore__BattlePassScore.tsv")
used = {r[0] for r in rows[6:] if r and r[0]}
assert not ({"2261", "2262"} & used), "BP CID 2261/2262 被占"
rows[idx(rows, "2257")][1] = "26周年庆-巡游通行证-W1 凌霜"
rows[idx(rows, "2258")][1] = "26周年庆-巡游通行证-W3 柳柳"
tpl = rows[idx(rows, "2257")]
new = []
for cid, name, packs, grp in (("2261", "26周年庆-巡游通行证-W2 赛米拉", "130068|130069", "166"),
                              ("2262", "26周年庆-巡游通行证-W4 海盗", "130070|130071", "167")):
    r = list(tpl)
    r[0], r[1], r[4], r[5] = cid, name, packs, grp
    new.append(r)
at = idx(rows, "2259") + 1
rows[at:at] = new
save(p, rows, nl, tr, "2257→W1 / 2258→W3 改名 + 新建 2261(W2)/2262(W4)")

# ============ 4. Pack：新建 4 个 ============
p, rows, nl, tr = load("tsv/Pack__Pack.tsv")
used = {r[0] for r in rows[6:] if r and r[0]}
assert not ({"130068", "130069", "130070", "130071"} & used), "Pack 130068-71 被占"
t9 = rows[idx(rows, "130057")]
t19 = rows[idx(rows, "130058")]
PK = [
    ("130068", t9, "周年巡游-高级通行证-W2 赛米拉"),
    ("130069", t19, "周年巡游-至尊通行证-W2 赛米拉"),
    ("130070", t9, "周年巡游-高级通行证-W4 海盗"),
    ("130071", t19, "周年巡游-至尊通行证-W4 海盗"),
]
new = []
for pid, tp, memo in PK:
    r = list(tp)
    r[0], r[2] = pid, memo
    new.append(r)
at = idx(rows, "130062") + 1
rows[at:at] = new
save(p, rows, nl, tr, "新建 Pack 130068-130071")

# ============ 5. ActvOnline：改名 + 新建 102260/102261 + 累充白名单 ============
p, rows, nl, tr = load("tsv/ActvOnline__ActvOnline.tsv")
used = {r[0] for r in rows[6:] if r and r[0]}
assert not ({"102260", "102261"} & used), "AO 102260/102261 被占"
rows[idx(rows, "102257")][1] = "26周年庆-巡游通行证-W1 凌霜"
rows[idx(rows, "102258")][1] = "26周年庆-巡游通行证-W3 柳柳"
tpl = rows[idx(rows, "102257")]
new = []
for aoid, cid, name in (("102260", "2261", "26周年庆-巡游通行证-W2 赛米拉"),
                        ("102261", "2262", "26周年庆-巡游通行证-W4 海盗")):
    r = list(tpl)
    r[0], r[1], r[4] = aoid, name, cid
    new.append(r)
at = idx(rows, "102259") + 1
rows[at:at] = new
i = idx(rows, "100601")
wl = [x for x in rows[i][49].split("|") if x]
add = [x for x in ("130068", "130069", "130070", "130071") if x not in wl]
rows[i][49] = "|".join(wl + add)
print("    累充白名单 100601: %d → %d 个包（+%s）" % (len(wl), len(wl) + len(add), ",".join(add)))
save(p, rows, nl, tr, "改名 + 新建 AO 102260/102261 + 白名单 +4 包")

print("\nDONE")
