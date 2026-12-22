# -*- coding: utf-8 -*-
r"""周年庆 块A 批次38：巡航拼图由 2 个双周档补齐为 4 个角色周档。

用户 2026-09-01 反馈「节日拼图少了赛米拉和海盗两期」。

沿用已上线的凌霜/柳柳两期，不改旧 ID；新增：
  - W2 赛米拉：AO 101835 / Content 1835 / RewardGroup 1106 / TaskGroup 114
  - W4 海盗：  AO 101836 / Content 1836 / RewardGroup 1107 / TaskGroup 115

四期统一由 iGame 部署，TimeController=0；ActvType 18 的新增 AO 同步加入
PostProcessData.SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS。奖励结构完全沿用旧拼图，只有最终纪念卡按角色替换：
  - 赛米拉 180085「星海私宴」
  - 海盗/玛琳娜 180091「黑潮旗舰」

本脚本只做行级克隆与字段替换，保留 TSV 原始列宽、换行和空列。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")


def tsv(name):
    return os.path.join(REPO, "tsv", name)


def read(path):
    with io.open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read().split("\n")


def write(path, lines):
    with io.open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(lines))


def split_tail(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


def rows_of(lines, col, value):
    out = []
    for line in lines:
        fields = line.split("\t")
        if len(fields) > col and fields[col] == str(value):
            out.append(fields)
    return out


def find_one(lines, col, value):
    hits = rows_of(lines, col, value)
    assert len(hits) == 1, "期望唯一行 col%d=%s，实得 %d" % (col, value, len(hits))
    return hits[0]


def assert_absent(lines, col, values, label):
    have = set()
    for line in lines:
        fields = line.split("\t")
        if len(fields) > col:
            have.add(fields[col])
    clash = sorted(set(str(v) for v in values) & have)
    assert not clash, "%s 冲突：%s" % (label, clash)


def max_numeric(lines, col=0):
    nums = []
    for line in lines:
        fields = line.split("\t")
        if len(fields) > col and fields[col].isdigit():
            nums.append(int(fields[col]))
    assert nums, "找不到数字 ID"
    return max(nums)


PUZZLES = [
    {
        "ao": "101835", "cid": "1835", "reward_group": "1106", "task_group": "114",
        "week": "W2", "role": "赛米拉",
        "puzzle_img": "DK_img_Activity_anniv_voyage_puzzle_bg_samira",
        "actv_bg": "DK_img_Activity_voyage_anniversary_bg_samira",
        "stage_reward": "62721", "final_reward": "62722", "task_reward": "62723",
        "card_from": "180090", "card_to": "180085", "card_name": "星海私宴（纪念卡）",
    },
    {
        "ao": "101836", "cid": "1836", "reward_group": "1107", "task_group": "115",
        "week": "W4", "role": "海盗",
        "puzzle_img": "DK_img_Activity_anniv_voyage_puzzle_bg_pirate",
        "actv_bg": "DK_img_Activity_voyage_anniversary_bg_pirate",
        "stage_reward": "62731", "final_reward": "62732", "task_reward": "62733",
        "card_from": "180090", "card_to": "180091", "card_name": "黑潮旗舰（纪念卡）",
    },
]


report = []

# 1. ActvOnline：沿用 101833 的所有开关和入口字段，只替换本期身份。
path = tsv("ActvOnline__ActvOnline.tsv")
lines = read(path)
for old_ao, exact_remark in (("101833", "26周年庆-巡游拼图-W1 凌霜"),
                             ("101834", "26周年庆-巡游拼图-W3 柳柳")):
    row = find_one(lines, 0, old_ao)
    row[1] = exact_remark
    index = next(i for i, line in enumerate(lines) if line.split("\t")[0] == old_ao)
    lines[index] = "\t".join(row)
if "--labels-only" in sys.argv:
    write(path, lines)
    print("ActvOnline 旧两期备注已校正为 W1 / W3")
    sys.exit(0)
assert_absent(lines, 0, [x["ao"] for x in PUZZLES], "ActvOnline ID")
source = find_one(lines, 0, "101833")
new_rows = []
for cfg in PUZZLES:
    row = list(source)
    row[0] = cfg["ao"]
    row[1] = "26周年庆-巡游拼图-%s %s" % (cfg["week"], cfg["role"])
    row[4] = cfg["cid"]
    row[7] = "0"
    row[22] = cfg["actv_bg"]
    new_rows.append("\t".join(row))
anchor = next(i for i, line in enumerate(lines) if line.split("\t")[0] == "101834")
lines[anchor + 1:anchor + 1] = new_rows
write(path, lines)
report.append("ActvOnline: 新增 101835(W2赛米拉) / 101836(W4海盗)，TC=0")

# 2. ActvPuzzle：沿用现役 1833 的 5x5、拼图块和蓝色边框。
path = tsv("ActvPuzzle__ActvPuzzle.tsv")
lines = read(path)
assert_absent(lines, 0, [x["cid"] for x in PUZZLES], "ActvPuzzle ID")
source = find_one(lines, 0, "1833")
new_rows = []
for cfg in PUZZLES:
    row = list(source)
    row[0] = cfg["cid"]
    row[1] = cfg["reward_group"]
    row[2] = cfg["task_group"]
    row[3] = cfg["puzzle_img"]
    new_rows.append("\t".join(row))
anchor = next(i for i, line in enumerate(lines) if line.split("\t")[0] == "1834")
lines[anchor + 1:anchor + 1] = new_rows
write(path, lines)
report.append("ActvPuzzle: 1835(1106/114) / 1836(1107/115)，5x5 + navigation_bg_7")

# 3. 阶段奖励：每期 5 行 + 5 列 + 最终奖，奖励组指各期专属组。
path = tsv("ActvPuzzle__ActvPuzzleReward.tsv")
lines = read(path)
lines, tail = split_tail(lines)
assert_absent(lines, 3, [x["reward_group"] for x in PUZZLES], "ActvPuzzleReward Group")
source = rows_of(lines, 3, "1104")
assert len(source) == 11, "源阶段奖励组 1104 应为 11 行，实为 %d" % len(source)
row_id = max_numeric(lines) + 1
new_rows = []
for cfg in PUZZLES:
    for source_row in source:
        row = list(source_row)
        row[0] = str(row_id)
        row_id += 1
        row[3] = cfg["reward_group"]
        row[4] = cfg["final_reward"] if row[1] == "3" else cfg["stage_reward"]
        new_rows.append("\t".join(row))
lines.extend(new_rows)
write(path, lines + tail)
report.append("ActvPuzzleReward: 1106/1107 各 11 行，行 ID 从 %s 连续追加" % new_rows[0].split("\t")[0])

# 4. 任务：沿用组 112 的 25 格条件，仅重指 TaskGroup 与任务奖励。
path = tsv("ActvPuzzle__ActvPuzzleTask.tsv")
lines = read(path)
lines, tail = split_tail(lines)
assert_absent(lines, 2, [x["task_group"] for x in PUZZLES], "ActvPuzzleTask Group")
source = rows_of(lines, 2, "112")
assert len(source) == 25, "源任务组 112 应为 25 行，实为 %d" % len(source)
new_rows = []
for cfg in PUZZLES:
    for index, source_row in enumerate(source):
        row = list(source_row)
        row[0] = cfg["task_group"] + "%02d" % index
        row[2] = cfg["task_group"]
        row[8] = cfg["task_reward"]
        new_rows.append("\t".join(row))
lines.extend(new_rows)
write(path, lines + tail)
report.append("ActvPuzzleTask: 114/115 各 25 行，条件沿用组112")

# 5. Reward：克隆旧拼图 3 组结构；最终奖只替换角色纪念卡。
path = tsv("Reward__Reward.tsv")
lines = read(path)
lines, tail = split_tail(lines)
new_groups = []
for cfg in PUZZLES:
    new_groups.extend([cfg["stage_reward"], cfg["final_reward"], cfg["task_reward"]])
assert_absent(lines, 1, new_groups, "Reward Group")
source_map = {"stage": rows_of(lines, 1, "62701"),
              "final": rows_of(lines, 1, "62702"),
              "task": rows_of(lines, 1, "62703")}
assert [len(source_map[x]) for x in ("stage", "final", "task")] == [1, 4, 1], "源奖励组结构异常"
row_id = max_numeric(lines) + 1
first_reward_row = row_id
new_rows = []
for cfg in PUZZLES:
    for kind, group_key in (("stage", "stage_reward"), ("final", "final_reward"), ("task", "task_reward")):
        for source_row in source_map[kind]:
            row = list(source_row)
            row[0] = str(row_id)
            row[1] = cfg[group_key]
            if kind == "final" and row[3] == cfg["card_from"]:
                row[3] = cfg["card_to"]
                row[4] = cfg["card_name"]
            if len(row) > 8 and not row[8]:
                row[8] = "10000"
            if len(row) > 14:
                row[14] = str(row_id)
            new_rows.append("\t".join(row))
            row_id += 1
lines.extend(new_rows)
write(path, lines + tail)
report.append("Reward: 62721-62723 / 62731-62733，共 %d 行，seq %d-%d" %
              (len(new_rows), first_reward_row, row_id - 1))

# 6. i18n：活动名/描述与旧两期同文，加入现有打包 key；拼图名克隆完整 16 语行。
path = tsv(os.path.join("i18n", "Text__Text.tsv"))
lines = read(path)
all_keys = set()
for line in lines:
    fields = line.split("\t")
    if fields and fields[0]:
        all_keys.update(fields[0].split("|"))
required = []
for cfg in PUZZLES:
    required.extend(["TXT_ActvOnline_ActvName_" + cfg["ao"],
                     "TXT_ActvOnline_ActvDesc_" + cfg["ao"],
                     "TXT_ActvPuzzle_PuzzleName_" + cfg["cid"]])
assert not (set(required) & all_keys), "i18n key 已存在：%s" % sorted(set(required) & all_keys)

for base_key, field_prefix in (("TXT_ActvOnline_ActvName_101833", "TXT_ActvOnline_ActvName_"),
                               ("TXT_ActvOnline_ActvDesc_101833", "TXT_ActvOnline_ActvDesc_")):
    hit = []
    for index, line in enumerate(lines):
        fields = line.split("\t")
        if fields and base_key in fields[0].split("|"):
            hit.append((index, fields))
    assert len(hit) == 1, "i18n 打包源不唯一：" + base_key
    index, fields = hit[0]
    fields[0] += "|" + "|".join(field_prefix + cfg["ao"] for cfg in PUZZLES)
    lines[index] = "\t".join(fields)

source = None
for line in lines:
    fields = line.split("\t")
    if fields and fields[0] == "TXT_ActvPuzzle_PuzzleName_1833":
        source = fields
        break
assert source is not None, "缺拼图名 16 语源行 1833"
lines, tail = split_tail(lines)
for cfg in PUZZLES:
    row = list(source)
    row[0] = "TXT_ActvPuzzle_PuzzleName_" + cfg["cid"]
    lines.append("\t".join(row))
write(path, lines + tail)
report.append("i18n: 新增 6 个 key（活动名/描述打包 + 拼图名 16 语）")

# 7. TC=0 导表白名单。
path = os.path.join(REPO, "Tools", "table_exporter", "PostProcessData.py")
with io.open(path, "r", encoding="utf-8", newline="") as fh:
    text = fh.read()
old = "SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS = set({101831, 101833, 101834, 102995, 102996, 103902})"
new = "SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS = set({101831, 101833, 101834, 101835, 101836, 102995, 102996, 103902})"
assert text.count(old) == 1, "TC 白名单锚点不唯一或已变化"
text = text.replace(old, new)
with io.open(path, "w", encoding="utf-8", newline="") as fh:
    fh.write(text)
report.append("PostProcessData: TC=0 白名单加入 101835/101836")

print("== 批次38（巡航拼图补齐四期）完成 ==")
for item in report:
    print("  +", item)
