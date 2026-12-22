# -*- coding: utf-8 -*-
"""弹弹乐高级券投放与高级商店价格同比缩小 10 倍。

目标：只缩数值展示量级，不改变概率、实际付费节奏或兑换 ROI。
从 gdconfig/tsv 目录运行；只改 TSV，不碰 xlsx。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import find_idx, read, write


welfare_rewards = {
    "8501301": "5", "8501302": "7", "8501303": "10", "8501304": "20",
    "8501305": "10", "8501306": "7", "8501307": "5",
}
reward_file = "ActvMarble__ActvMarbleReward.tsv"
reward_lines = read(reward_file)
for reward_id, amount in welfare_rewards.items():
    i = find_idx(reward_lines, reward_id)
    fields = reward_lines[i].split("\t")
    assert fields[1] == "85013" and fields[3] == "1218", "福利奖励引用异常: %s" % reward_id
    fields[4] = amount
    reward_lines[i] = "\t".join(fields)
write(reward_file, reward_lines)


high_prices = {
    "1662001": "2500", "1662002": "2500",
    "1662003": "250", "1662004": "250", "1662005": "250", "1662006": "250",
}
shop_file = "Shop__ShopItemCfg.tsv"
shop_lines = read(shop_file)
for shop_item_id, price in high_prices.items():
    i = find_idx(shop_lines, shop_item_id)
    fields = shop_lines[i].split("\t")
    assert fields[1] == "1662" and fields[15] == "1218", "高级商店引用异常: %s" % shop_item_id
    fields[14] = price
    shop_lines[i] = "\t".join(fields)
write(shop_file, shop_lines)


reward_check = {
    fields[0]: fields[4]
    for line in read(reward_file)
    if len(fields := line.split("\t")) > 4 and fields[1] == "85013"
}
assert reward_check == welfare_rewards
shop_rows = [
    fields for line in read(shop_file)
    if len(fields := line.split("\t")) > 15 and fields[1] == "1662"
]
assert {row[0]: row[14] for row in shop_rows} == high_prices
assert sum(int(row[14]) for row in shop_rows) == 6000
assert not any(row[10] == "15170" for row in shop_rows)
print("OK: 福利关高级券投放与高级商店价格同比除以10；商店总价6000；航迹仍不在商店")
