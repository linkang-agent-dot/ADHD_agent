# -*- coding: utf-8 -*-
"""周年庆收口：补周年福箱钥匙五档锚点包，并接入道具获取途径。

大富翁航海罗盘 1057 已有五档锚点包（13017/13039/13018/13019/13020），
客户端会从尼罗活动族按 ActvType=28 回退到当前周年大富翁，不重复造包。
本批只新建周年庆典钥匙 1226 的五档；两组锚点包进累充由
anniv_batch10_whitelist.py 的发现式扫描统一完成。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import (
    read, write, find_idx, assert_absent, append_block,
    clone_reward_group, reward_seq, assert_reward_group_sane,
)

sys.stdout.reconfigure(encoding="utf-8")

PACK_FILE = "Pack__Pack.tsv"
REWARD_FILE = "Reward__Reward.tsv"
ITEM_FILE = "Item__Item.tsv"
OBTAIN_FILE = "ItemObtain__ItemObtain.tsv"

SRC_PACKS = ["13025", "13040", "13026", "13027", "13028"]
NEW_PACKS = ["130063", "130064", "130065", "130066", "130067"]
SRC_REWARDS = ["13025", "207119", "13026", "13027", "13028"]
NEW_REWARDS = ["207120", "207121", "207122", "207123", "207124"]
PRICES = ["4.99", "9.99", "19.99", "49.99", "99.99"]
NEW_OBTAIN = "100561"
BOX_ACTIVITY = "101031"  # W1-W2；W3-W4 的 101032 由同 ActvType=15 回退匹配


def row(lines, rid, col=0):
    return list(lines[find_idx(lines, rid, col)].split("\t"))


# 1) Pack：克隆马戏门票五档，换周年钥匙归属与 Reward。
packs = read(PACK_FILE)
assert_absent(packs, NEW_PACKS, "Pack")
new_pack_rows = []
for i, (src_id, dst_id, dst_reward, price) in enumerate(zip(SRC_PACKS, NEW_PACKS, NEW_REWARDS, PRICES)):
    r = row(packs, src_id)
    while len(r) <= 38:
        r.append("")
    assert r[6] == price, "源礼包价格不符: %s=%s, expected=%s" % (src_id, r[6], price)
    r[0] = dst_id
    r[2] = "26周年庆-庆典钥匙锚点礼包%s" % price
    r[9] = "30"
    r[11] = BOX_ACTIVITY
    r[12] = "1"
    r[13] = dst_reward
    r[27] = "DK_anniversary_key_icon"
    r[35] = "周年庆典钥匙礼包"
    r[38] = str(849 - i)
    new_pack_rows.append("\t".join(r))
append_block(PACK_FILE, packs, new_pack_rows)

# 2) Reward：沿用马戏门票 4 个/$ 的五档结构，1209 -> 1226；钻石/VIP 点数原样保留。
rewards = read(REWARD_FILE)
assert_absent(rewards, NEW_REWARDS, "RewardID", col=1)
seq = reward_seq(rewards)
new_reward_rows = []
for src_reward, dst_reward in zip(SRC_REWARDS, NEW_REWARDS):
    out, seq = clone_reward_group(
        rewards, src_reward, dst_reward, seq,
        item_map={"1209": ("1226", "周年庆典钥匙")},
        note="26周年庆-周年福箱钥匙锚点礼包",
    )
    # 锚点包五档统一使用干净的 Reward 行结构。部分参照组的内部备注、
    # DisplayOrder 不是源行 ID，直接克隆会把旧组字段带进新组。
    cleaned = []
    for line in out:
        fields = line.split("\t")
        while len(fields) <= 14:
            fields.append("")
        fields[11] = ""
        fields[14] = fields[0]
        cleaned.append("\t".join(fields))
    out = cleaned
    new_reward_rows.extend(out)
append_block(REWARD_FILE, rewards, new_reward_rows)

# 3) ItemObtain：新增 type=10 五档列表；Item 1226 保留原“跳累充”途径并把直购入口放在前面。
obtains = read(OBTAIN_FILE)
assert_absent(obtains, [NEW_OBTAIN], "ItemObtain")
o = row(obtains, "100511")
o[0] = NEW_OBTAIN
o[1] = "26周年-庆典钥匙锚点快捷购买"
o[3] = "784"
o[4] = "10"
o[5] = "|".join(NEW_PACKS)
o[6] = "DK_img_Activity_anniv_box_frost_icon"
o[7] = "周年庆典钥匙"
append_block(OBTAIN_FILE, obtains, ["\t".join(o)])

items = read(ITEM_FILE)
idx = find_idx(items, "1226")
item = items[idx].split("\t")
old_obtains = [x for x in item[10].split("|") if x]
assert NEW_OBTAIN not in old_obtains
item[10] = "|".join([NEW_OBTAIN] + old_obtains)
items[idx] = "\t".join(item)
write(ITEM_FILE, items)

# 4) 结构断言：五档顺序、归属、奖励内容、道具接线。
packs = read(PACK_FILE)
rewards = read(REWARD_FILE)
obtains = read(OBTAIN_FILE)
items = read(ITEM_FILE)
expected_key_nums = [20, 40, 80, 200, 400]
expected_gem_nums = [2500, 5000, 10000, 25000, 50000]
expected_vip_nums = [25, 50, 100, 250, 500]
for i, (pid, rid) in enumerate(zip(NEW_PACKS, NEW_REWARDS)):
    p = row(packs, pid)
    assert p[6] == PRICES[i] and p[9] == "30" and p[11] == BOX_ACTIVITY and p[13] == rid
    group = [ln.split("\t") for ln in rewards if len(ln.split("\t")) > 5 and ln.split("\t")[1] == rid]
    got = {r[3]: int(r[5]) for r in group}
    assert got == {"1226": expected_key_nums[i], "1002": expected_gem_nums[i], "2022": expected_vip_nums[i]}, (rid, got)
    assert all(len(r) > 14 and r[11] == "" and r[14] == r[0] for r in group), rid

assert_reward_group_sane(rewards, NEW_REWARDS)
o = row(obtains, NEW_OBTAIN)
assert o[4] == "10" and o[5] == "|".join(NEW_PACKS)
item = row(items, "1226")
assert item[10].split("|")[0] == NEW_OBTAIN and "100553" in item[10].split("|")

print("OK: 周年福箱钥匙锚点包 %s" % "|".join(NEW_PACKS))
print("OK: Reward %s, Reward 行 id %d-%d" % ("|".join(NEW_REWARDS), seq - 15, seq - 1))
print("OK: Item 1226 ObtainID=%s" % item[10])
print("NEXT: 运行 anniv_batch10_whitelist.py --anchors-only，把大富翁现有5档+本批5档计入累充")
