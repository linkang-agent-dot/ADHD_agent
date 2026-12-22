"""钓鱼BP三轨奖励：照抄万圣组171，航海罗盘1057按美元换算成鱼饵9201070，其余原样。
口径：罗盘 $684.90/1201=$0.570275/个（第3包 单币价值_2041 正文:202，付费链实付口径）；
鱼饵 $4.99/25=$0.1996/个（鱼饵补给4903077，同为实付口径）。换算=四舍五入(罗盘数×0.570275/0.1996)。"""
import csv, json, sys, os
from collections import defaultdict, OrderedDict
TSV = sys.argv[1] if len(sys.argv) > 1 else r"C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv"
COMPASS, BAIT = 684.90 / 1201, 4.99 / 25
R = COMPASS / BAIT
def load(f):
    r = list(csv.reader(open(os.path.join(TSV, f), encoding="utf-8"), delimiter="\t"))
    for i in range(10):
        if r[i] and r[i][0] == "ID": return r[i], r[i + 1:]
rh, rw = load("Reward__Reward.tsv")
grp = defaultdict(list)
for x in rw:
    if len(x) > 5 and x[1].isdigit(): grp[int(x[1])].append(x)
_, bp = load("ActvBattlePassScore__BattlePassScoreReward.tsv")
src = sorted([x for x in bp if x and x[1] == "171"], key=lambda x: int(x[2]))
_, items = load("Item__Item.tsv"); NAME = {x[0]: x[1] for x in items if x}
next_group, next_row = 82062300, 41008155
new_rows, bp_rows, tot = [], [], {"免费": [0, 0], "高级": [0, 0], "至尊": [0, 0]}
def conv(gid, track):
    global next_group, next_row
    ents = grp[gid]
    comp = sum(int(e[5]) for e in ents if e[3] == "1057")
    if comp == 0: return gid, "原样引用万圣组", []
    bait = round(comp * R); tot[track][0] += comp; tot[track][1] += bait
    g = next_group; next_group += 1; rows = []
    first = next(e for e in ents if e[3] == "1057")
    rows.append({"ID": next_row, "RewardID": g, "ItemID": 9201070, "备注": "鱼饵", "MinNum": bait, "照抄万圣行": first[0]}); next_row += 1
    for e in ents:
        if e[3] == "15487":  # leader 11-10：黑五钓鱼不放万圣表情；无合格的钓鱼/通用表情，换钓鱼助力道具×1
            rows.append({"ID": next_row, "RewardID": g, "ItemID": 9201071, "备注": "助力道具（替换万圣表情偷笑15487）", "MinNum": 1, "照抄万圣行": e[0]}); next_row += 1
            continue
        if e[3] != "1057":
            rows.append({"ID": next_row, "RewardID": g, "ItemID": int(e[3]), "备注": e[4], "MinNum": int(e[5]), "照抄万圣行": e[0]}); next_row += 1
    new_rows.extend(rows)
    return g, f"罗盘×{comp} → 鱼饵×{bait}", rows
for x in src:
    lv = int(x[2]); row = {"ID": 923000 + lv, "Group": 9230, "Level": lv, "Count": int(x[3]), "UpgradePrice": x[7]}
    for col, track in ((4, "免费"), (5, "高级"), (6, "至尊")):
        g, note, _ = conv(int(x[col]), track)
        row[track] = g; row[track + "说明"] = note; row[track + "源"] = int(x[col])
    bp_rows.append(row)
json.dump({"ratio": R, "bp": bp_rows, "reward_rows": new_rows, "totals": tot}, open("bp_rewards.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ratio", R, "groups", 82062300, "-", next_group - 1, "rows", 41008155, "-", next_row - 1)
print(tot)
