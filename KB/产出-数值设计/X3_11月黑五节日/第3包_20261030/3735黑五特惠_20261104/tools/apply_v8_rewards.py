# -*- coding: utf-8 -*-
"""把 3735 九包奖励组（Reward 826735~826743）改成用户 11-04 定稿的 v8 内容。
用户定稿（leader linkang-c3 转）：海妖 Y1 秘币 14/35/70；英雄 H-F 信物 56/140/280 + 技能书 12/30/60（冒险阅历保留）；
船只 S4 同舟共济 24/60/120 + 高级木板 300/800/1700 + 航海屏障碎片 33/83/166（去硬木板）。钻石/VIP 不变。
行号：原 16135000~16135032（33 行）原地改为 16135000~16135041（42 行），组内连续；16135033~41 已查 dev/dev_festival/dev_festival_11/qa 四支均未占用。
做法：先断言原 33 行与 8918d4fe8ce 内容一致（防误改），再整块替换；非 3735 行逐字节不动。
用法: python -X utf8 apply_v8_rewards.py <WT根>
"""
import sys, io, os

WT = sys.argv[1]
FN = os.path.join(WT, "gdconfig", "tsv", "Reward__Reward.tsv")
START = 16135000
NOTE = {"海妖": "每周·海妖驯养礼包", "英雄": "每周·传奇信物礼包", "船只": "每周·船只材料礼包"}
GEM = [10000, 25000, 50000]; VIP = [100, 250, 500]
PLAN = []  # (RewardID, note, [(ItemID, num)])
for i in range(3):
    PLAN.append((826735 + i, NOTE["海妖"], [(1142, [560000, 1400000, 2800000][i]), (1143, [14, 35, 70][i]), (1002, GEM[i]), (2022, VIP[i])]))
for i in range(3):
    PLAN.append((826738 + i, NOTE["英雄"], [(52003, [56, 140, 280][i]), (19003, [12, 30, 60][i]), (1008, [12000, 30000, 60000][i]), (1002, GEM[i]), (2022, VIP[i])]))
for i in range(3):
    PLAN.append((826741 + i, NOTE["船只"], [(55015, [24, 60, 120][i]), (55100, [300, 800, 1700][i]), (55004, [33, 83, 166][i]), (1002, GEM[i]), (2022, VIP[i])]))
OLD = {  # 原内容断言
    826735: [(1142, 560000), (1002, 10000), (2022, 100)], 826736: [(1142, 1400000), (1002, 25000), (2022, 250)], 826737: [(1142, 2800000), (1002, 50000), (2022, 500)],
    826738: [(52003, 9), (1008, 12000), (1002, 10000), (2022, 100)], 826739: [(52003, 23), (1008, 30000), (1002, 25000), (2022, 250)], 826740: [(52003, 47), (1008, 60000), (1002, 50000), (2022, 500)],
    826741: [(1015, 20600), (55100, 210), (1002, 10000), (2022, 100)], 826742: [(1015, 51400), (55100, 510), (1002, 25000), (2022, 250)], 826743: [(1015, 103000), (55100, 1000), (1002, 50000), (2022, 500)],
}

raw = io.open(FN, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in raw else "\n"
lines = raw.split(nl)
idx = [i for i, l in enumerate(lines) if l.split("\t")[0].isdigit() and START <= int(l.split("\t")[0]) <= START + 41]
old_idx = [i for i in idx if int(lines[i].split("\t")[0]) <= START + 32]
assert len(old_idx) == 33 and len(idx) == 33, (len(old_idx), len(idx))
assert old_idx == list(range(old_idx[0], old_idx[0] + 33)), "原 33 行不连续"
got = {}
for i in old_idx:
    f = lines[i].split("\t"); got.setdefault(int(f[1]), []).append((int(f[3]), int(f[5])))
assert got == OLD, got
tmpl = lines[old_idx[0]].split("\t")
import csv as _csv
DO = next(r for i, r in enumerate(_csv.reader(io.StringIO(raw), delimiter="\t")) if i == 5).index("DisplayOrder")
assert tmpl[DO] == tmpl[0], "DisplayOrder 预期 = 行号"
new = []
rid = START
for gid, note, items in PLAN:
    for item, num in items:
        f = list(tmpl)
        f[0] = str(rid); f[1] = str(gid); f[2] = "1"; f[3] = str(item); f[4] = note; f[5] = str(num); f[6] = ""; f[7] = "1"; f[8] = "10000"
        f[DO] = str(rid)  # DisplayOrder = 行号（原 33 行即如此；导表要求组内 DisplayOrder 不重复）
        new.append("\t".join(f)); rid += 1
assert rid == START + 42
lines[old_idx[0]:old_idx[-1] + 1] = new
io.open(FN, "w", encoding="utf-8", newline="").write(nl.join(lines))
print("replaced 33 -> 42 rows", START, "~", START + 41)
