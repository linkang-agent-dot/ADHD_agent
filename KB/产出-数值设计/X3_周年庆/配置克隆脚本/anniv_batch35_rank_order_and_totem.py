# -*- coding: utf-8 -*-
r"""周年庆 块A 批次35：福箱全服榜奖励排序 + 万能互动信物最终数量

用户 2026-08-27 最终口径：
- 展示顺序：高级皮肤组件 → 万能互动信物 → 头衔 → 加速；
- 第1名互动信物 3 个，第2、3名 2 个，第4-10名 1 个；
- 11-20名仍不发互动信物，只把现有奖励排成皮肤 → 头衔 → 加速。

引用链：
- RankCfg 2010 / 2012
- RankRewardSlotCfg：2010 → 62211-62216；2012 → 62311-62316
- Reward__Reward.tsv：本脚本只改上述 12 个 RewardID 组。

排序同时更新 Reward 行 ID(col0) 与 DisplayOrder(col14)。两者都使用各组原有的
连续 ID 区间，因此不扩 ID 段、不改变 RewardID，也不影响外部引用。
"""
import collections
import io
import os
import runpy
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
PATH = os.path.join(REPO, "tsv", "Reward__Reward.tsv")

COL_ID = 0
COL_REWARD_ID = 1
COL_ITEM_ID = 3
COL_NUM = 5
COL_DISPLAY_ORDER = 14

ACCELERATORS = ["11015", "11025", "11035"]
TOKEN = "1230"

SPECS = {
    "62211": {"rank": "1", "skin": "5304311", "token": "3", "titles": ["82012", "82014", "82015"]},
    "62212": {"rank": "2", "skin": "5304311", "token": "2", "titles": ["82014", "82015"]},
    "62213": {"rank": "3", "skin": "5304311", "token": "2", "titles": ["82014", "82015"]},
    "62214": {"rank": "4-5", "skin": "5304311", "token": "1", "titles": ["82014", "82015"]},
    "62215": {"rank": "6-10", "skin": "5304311", "token": "1", "titles": ["82015"]},
    "62216": {"rank": "11-20", "skin": "5304311", "token": None, "titles": ["82015"]},
    "62311": {"rank": "1", "skin": "5301411", "token": "3", "titles": ["82013", "82016", "82017"]},
    "62312": {"rank": "2", "skin": "5301411", "token": "2", "titles": ["82016", "82017"]},
    "62313": {"rank": "3", "skin": "5301411", "token": "2", "titles": ["82016", "82017"]},
    "62314": {"rank": "4-5", "skin": "5301411", "token": "1", "titles": ["82016", "82017"]},
    "62315": {"rank": "6-10", "skin": "5301411", "token": "1", "titles": ["82017"]},
    "62316": {"rank": "11-20", "skin": "5301411", "token": None, "titles": ["82017"]},
}


def read_rows(path):
    with io.open(path, "r", encoding="utf-8", newline="") as handle:
        raw = handle.read()
    newline = "\r\n" if "\r\n" in raw else "\n"
    trailing = newline if raw.endswith(newline) else ""
    body = raw[:-len(newline)] if trailing else raw
    return newline, trailing, [line.split("\t") for line in body.split(newline)]


def write_rows(path, newline, trailing, rows):
    temp = path + ".tmp"
    with io.open(temp, "w", encoding="utf-8", newline="") as handle:
        handle.write(newline.join("\t".join(row) for row in rows) + trailing)
    os.replace(temp, path)


def one(rows, item, group):
    hits = [row for row in rows if row[COL_ITEM_ID] == item]
    assert len(hits) == 1, "组%s 道具%s 命中%d行，预期1行" % (group, item, len(hits))
    return hits[0]


newline, trailing, rows = read_rows(PATH)
indices = collections.OrderedDict()
for index, row in enumerate(rows):
    if len(row) > COL_DISPLAY_ORDER and row[COL_REWARD_ID] in SPECS:
        indices.setdefault(row[COL_REWARD_ID], []).append(index)

assert set(indices) == set(SPECS), "目标组不全：缺%s，多%s" % (
    sorted(set(SPECS) - set(indices)), sorted(set(indices) - set(SPECS)))

print("== 批次35（福箱全服榜奖励排序 + 互动信物最终数量）==")
for group, spec in SPECS.items():
    positions = indices[group]
    current = [rows[index] for index in positions]
    expected_items = [spec["skin"]]
    if spec["token"] is not None:
        expected_items.append(TOKEN)
    expected_items.extend(spec["titles"])
    expected_items.extend(ACCELERATORS)

    actual_items = [row[COL_ITEM_ID] for row in current]
    assert collections.Counter(actual_items) == collections.Counter(expected_items), (
        "组%s 道具结构偏离。实际=%s，预期=%s" % (group, actual_items, expected_items))

    ordered = [one(current, item, group) for item in expected_items]
    old_ids = sorted(int(row[COL_ID]) for row in current)
    assert old_ids == list(range(old_ids[0], old_ids[0] + len(old_ids))), (
        "组%s 行ID不连续：%s" % (group, old_ids))

    if spec["token"] is not None:
        token_row = one(ordered, TOKEN, group)
        old_num = token_row[COL_NUM]
        token_row[COL_NUM] = spec["token"]
    else:
        old_num = "-"

    for offset, row in enumerate(ordered):
        new_id = str(old_ids[0] + offset)
        row[COL_ID] = new_id
        row[COL_DISPLAY_ORDER] = new_id
    for index, row in zip(positions, ordered):
        rows[index] = row

    print("  组%s 名次%-5s 信物 %s→%-2s 顺序=%s" % (
        group, spec["rank"], old_num, spec["token"] or "无", " > ".join(expected_items)))

write_rows(PATH, newline, trailing, rows)

# 读盘反查：数量、物理顺序、ID连续、DisplayOrder一致、全表ID唯一。
_, _, verify_rows = read_rows(PATH)
all_ids = []
for row in verify_rows:
    if len(row) > COL_DISPLAY_ORDER and row[COL_ID].isdigit():
        all_ids.append(row[COL_ID])
duplicates = [value for value, count in collections.Counter(all_ids).items() if count > 1]
assert not duplicates, "全表行ID重复：%s" % duplicates[:10]

for group, spec in SPECS.items():
    group_rows = [row for row in verify_rows
                  if len(row) > COL_DISPLAY_ORDER and row[COL_REWARD_ID] == group]
    expected_items = [spec["skin"]]
    if spec["token"] is not None:
        expected_items.append(TOKEN)
    expected_items.extend(spec["titles"])
    expected_items.extend(ACCELERATORS)
    assert [row[COL_ITEM_ID] for row in group_rows] == expected_items, "组%s 读盘顺序不符" % group
    ids = [int(row[COL_ID]) for row in group_rows]
    assert ids == list(range(ids[0], ids[0] + len(ids))), "组%s 读盘ID不连续" % group
    assert [row[COL_DISPLAY_ORDER] for row in group_rows] == [str(value) for value in ids], (
        "组%s DisplayOrder未跟随ID" % group)
    token_rows = [row for row in group_rows if row[COL_ITEM_ID] == TOKEN]
    if spec["token"] is None:
        assert not token_rows, "组%s 不应有互动信物" % group
    else:
        assert len(token_rows) == 1 and token_rows[0][COL_NUM] == spec["token"], (
            "组%s 互动信物数量不符" % group)

print("  读盘反查：12组顺序/数量/连续ID/DisplayOrder全绿，全表行ID唯一 ✅")

if os.environ.get("ANNIV_VERIFY_GENERATED") == "1":
    generated_path = os.path.join(REPO, "temp_dev", "data", "RewardData.py")
    generated = runpy.run_path(generated_path)["tableData"]
    configs = generated["Configs"]
    reward_infos = generated["RewardInfos"]
    for group, spec in SPECS.items():
        expected_items = [int(spec["skin"])]
        if spec["token"] is not None:
            expected_items.append(int(TOKEN))
        expected_items.extend(int(item) for item in spec["titles"])
        expected_items.extend(int(item) for item in ACCELERATORS)
        generated_ids = reward_infos[int(group)]["IDs"]
        generated_rows = [configs[row_id] for row_id in generated_ids]
        assert [row["ItemID"] for row in generated_rows] == expected_items, (
            "组%s 生成文件顺序不符" % group)
        token_rows = [row for row in generated_rows if row["ItemID"] == int(TOKEN)]
        if spec["token"] is None:
            assert not token_rows, "组%s 生成文件不应有互动信物" % group
        else:
            assert len(token_rows) == 1 and token_rows[0]["NumList"] == [int(spec["token"])], (
                "组%s 生成文件互动信物数量不符" % group)
    print("  生成文件反查：RewardData.py 12组顺序与互动信物数量全绿 ✅")
