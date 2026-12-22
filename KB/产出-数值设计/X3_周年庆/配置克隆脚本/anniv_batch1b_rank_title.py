# -*- coding: utf-8 -*-
"""周年庆换皮 批次1b：福箱排行榜奖励闭环
  - PlayerTitle 108「星辉之冠」+ Item 82008（周年头衔，禁复用马戏 106/82006）
  - Reward 62201-62208(池1本服) / 62211-62218(池1跨服) / 62301-62308(池2本服) / 62311-62318(池2跨服)
  - Rank__RankRewardSlotCfg 32 行，补齐 RankCfg 2010-2013 的 NeedSendMailReward 要求
数值 = 马戏基线（Top20 拿皮 + 头衔 + 加速），★榜独占物(至尊态/编号)属未决项，见台账 §六.1
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)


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

# ---------- 1. PlayerTitle 108 + Item 82008 ----------
p = T("PlayerTitle__PlayerTitle.tsv")
lines = read(p)
assert find(lines, "108") == -1, "PlayerTitle 108 已存在"
i106 = find(lines, "106")
assert i106 > 0
r = lines[i106].split("\t")
r[0], r[1] = "108", "星辉之冠"
r[2] = "DK_circus_icon_title"                 # 占位·周年头衔框待美术
r[5] = "周年福箱排行榜顶端获取"
r[6] = "DK_icon_global_circustitle"           # 占位·周年头衔小图标待美术
if len(r) > 8:
    r[8] = "8"
lines[i106 + 1:i106 + 1] = ["\t".join(r)]
write(p, lines)
report.append("PlayerTitle OK: 108 星辉之冠（图标占位待美术）")

p = T("Item__Item.tsv")
lines = read(p)
assert find(lines, "82012") == -1, "Item 82012 已存在"
i82006 = find(lines, "82006")
assert i82006 > 0
r = lines[i82006].split("\t")
r[0], r[1] = "82012", "星辉之冠（头衔）"
r[8] = "108|-1"
lines[i82006 + 1:i82006 + 1] = ["\t".join(r)]
write(p, lines)
report.append("Item OK: 82012 星辉之冠（头衔）→ PlayerTitle 108")

# ---------- 2. Reward 排行榜奖励组 ----------
# 结构照马戏：
#   本服榜 8 档 = 纪念卡 10/7/5/3/1 张 + 3小时三加速 3/3/2/2/1；51-100 只给加速
#   跨服榜 8 档 = Top20 给皮肤+头衔+加速(30/25/20/15/11/7)；21-50、51-100 只给加速 5/3
SPD = ("11015", "3小时建造加速"), ("11025", "3小时招募加速"), ("11035", "3小时研究加速")
POOLS = [
    # 池, 本服组起点, 跨服组起点, 纪念卡Item, 大奖皮肤Item, 大奖备注
    (1, 62201, 62211, "180084", "5304302", "鎏金纪年·凌霜（英雄皮肤·永久）"),
    (2, 62301, 62311, "180087", "180087", "【待换·柳柳二周年皮未建】暂置周年私誓纪念卡"),
]
LOCAL_SPEC = [  # (卡数量, 加速数量)  8 档
    (10, 3), (7, 3), (5, 2), (3, 2), (1, 1), (0, 1), (0, 1), (0, 1),
]
CROSS_SPEC = [  # (是否给皮肤+头衔, 加速数量) 8 档
    (True, 30), (True, 25), (True, 20), (True, 15), (True, 11), (True, 7), (False, 5), (False, 3),
]
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
rid = 16102200   # 块A 分段 16102000-16102999（batch1 用 16102000-16102021）
new = []


def emit(group, item, name, num):
    global rid
    new.append("\t".join([str(rid), str(group), "1", str(item), name, str(num), "", "1", "10000",
                          "", "", "", "", "", str(rid)]))
    rid += 1


for pool, lbase, cbase, card, skin, skin_memo in POOLS:
    for k, (cardnum, spdnum) in enumerate(LOCAL_SPEC):
        g = lbase + k
        assert str(g) not in exist, "Reward组已存在 %d" % g
        if cardnum:
            emit(g, card, "周年纪念卡(池%d)" % pool, cardnum)
        for it, nm in SPD:
            emit(g, it, nm, spdnum)
    for k, (giveskin, spdnum) in enumerate(CROSS_SPEC):
        g = cbase + k
        assert str(g) not in exist, "Reward组已存在 %d" % g
        if giveskin:
            emit(g, skin, skin_memo, 1)
        for it, nm in SPD:
            emit(g, it, nm, spdnum)
        if giveskin:
            emit(g, "82012", "星辉之冠（头衔）", 1)
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 62201-62208/62211-62218(池1) 62301-62308/62311-62318(池2)，%d 行，行id 16102200+" % len(new))

# ---------- 3. RankRewardSlotCfg 32 行 ----------
SLOTS = [(1, 1), (2, 2), (3, 3), (4, 5), (6, 10), (11, 20), (21, 50), (51, 100)]
p = T("Rank__RankRewardSlotCfg.tsv")
lines = read(p)
lines, tail = tail_split(lines)
have = set()
for ln in lines:
    f = ln.split("\t")
    if len(f) > 1:
        have.add(f[1])
for rk in ("2010", "2011", "2012", "2013"):
    assert rk not in have, "RankRewardSlotCfg 已有 " + rk
row = 1005100
new = []
MAP = [
    ("2011", 62201, "26周年庆-福箱池1-本服积分排名"),
    ("2010", 62211, "26周年庆-福箱池1-全服积分排名"),
    ("2013", 62301, "26周年庆-福箱池2-本服积分排名"),
    ("2012", 62311, "26周年庆-福箱池2-全服积分排名"),
]
for rank, base, memo in MAP:
    for k, (b, e) in enumerate(SLOTS):
        new.append("\t".join([str(row), rank, str(b), str(e), str(base + k), memo]))
        row += 1
lines.extend(new)
write(p, lines + tail)
report.append("RankRewardSlotCfg OK: 2010/2011/2012/2013 各 8 档，共 32 行（id 1005100+）")

print("== 周年庆 批次1b 完成 ==")
for x in report:
    print("  +", x)
print("""
★未决（台账 §六.1）：三线 Top20 榜独占物（同皮至尊态 104303 / 编号 / 独占称号）
  现状 = 照马戏基线，Top20 发 5304302 本体皮 + 82012 星辉之冠头衔，未做至尊态/编号差异化。
""")
