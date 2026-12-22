"""本案一次原子配置变更；只改指定WT内四表，保留无关行原始字节。"""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\x3p-wt-daily-recharge-20261111")
HERE = Path(__file__).resolve().parent
EXPECTED_BRANCH = "feature/festival-daily-recharge-df-20261111"
assert subprocess.check_output(["git", "-C", str(ROOT), "branch", "--show-current"], text=True).strip() == EXPECTED_BRANCH


class Table:
    def __init__(self, name):
        self.path = ROOT / "gdconfig/tsv" / (name + ".tsv")
        self.before = self.path.read_bytes()
        self.lines = self.before.decode("utf-8-sig").splitlines(keepends=True)
        reader = csv.reader(io.StringIO("".join(self.lines)), delimiter="\t")
        self.records = []
        previous = 0
        for row in reader:
            self.records.append((row, previous, reader.line_num))
            previous = reader.line_num
        self.hi = next(i for i, (r, _, _) in enumerate(self.records) if r and r[0].upper() == "ID")
        self.header = self.records[self.hi][0]
        self.rows = {r[0]: r for r, _, _ in self.records[self.hi + 1:] if r and r[0].isdigit()}
        self.edits = {}
        self.added = []

    def get(self, ident, field):
        return self.rows[str(ident)][self.header.index(field)]

    def set(self, ident, field, old, new):
        ident = str(ident)
        row = self.edits.setdefault(ident, list(self.rows[ident]))
        index = self.header.index(field)
        assert row[index] == old, (ident, field, row[index], old)
        row[index] = new

    def append(self, values):
        row = [""] * len(self.header)
        for key, value in values.items():
            row[self.header.index(key)] = str(value)
        assert row[0] not in self.rows and all(r[0] != row[0] for r in self.added), row[0]
        self.added.append(row)

    @staticmethod
    def encode(row):
        stream = io.StringIO(newline="")
        csv.writer(stream, delimiter="\t", lineterminator="\n").writerow(row)
        return stream.getvalue()

    def output(self):
        out = []
        for row, start, end in self.records:
            out.append(self.encode(self.edits[row[0]]) if row and row[0] in self.edits else "".join(self.lines[start:end]))
        text = "".join(out)
        if not text.endswith("\n"):
            text += "\n"
        text += "".join(self.encode(row) for row in self.added)
        return text.encode("utf-8")


ao = Table("ActvOnline__ActvOnline")
kvk = Table("ActvKVKTask__ActvKvkTask")
reward = Table("Reward__Reward")
item = Table("Item__Item")
cards = Table("MemorialCard__MemorialCard")
assert ao.get(103912, "ContentID") == "3908"
assert ao.get(103911, "ContentID") == "3904"
assert ao.get(103911, "RechargePointPackWhitelist") == ao.get(103912, "RechargePointPackWhitelist") == ""
assert {row[kvk.header.index("Group")] for row in kvk.rows.values()}.isdisjoint({"3912"})
assert all(row[ao.header.index("ContentID")] != "3912" for row in ao.rows.values())
assert [row[0] for row in kvk.rows.values() if row[kvk.header.index("Group")] == "3908"] == ["119"]

# 限定马戏前旧单卡；22号明确为占坑道具、Reward无投放，不把未上线占坑纳入返场。
pool = []
for ident, row in item.rows.items():
    if item.get(ident, "UseEffect") != "15":
        continue
    card_id = int(item.get(ident, "UseParameter"))
    if card_id >= 83 or "占坑" in item.get(ident, "Name"):
        continue
    assert str(card_id) in cards.rows
    assert cards.get(card_id, "DK_ImageSmall")
    pool.append((card_id, ident, cards.get(card_id, "Name")))
pool.sort()
assert len(pool) == 81 and {x[0] for x in pool} == set(range(1, 83)) - {22}
assert not any(r[reward.header.index("ItemID")] == "180019" for r in reward.rows.values())

# 四个目标分支的现有ID查重；不把不同字段的同数字误当主键冲突。
new_reward_ids = {"16120300", "16120301"} | {str(16120400 + i) for i in range(len(pool))}
for ref in ("origin/dev_festival", "origin/dev", "origin/qa", "origin/master"):
    for name, primary, groups in (
        ("Reward__Reward", new_reward_ids, {"67130", "67131", "67132"}),
        ("ActvKVKTask__ActvKvkTask", {"121", "122", "123"}, {"3912"}),
        ("Item__Item", {"180200"}, set()),
    ):
        raw = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{ref}:gdconfig/tsv/{name}.tsv"]).decode("utf-8-sig")
        rows = list(csv.reader(io.StringIO(raw), delimiter="\t"))
        hi = next(i for i, r in enumerate(rows) if r and r[0].upper() == "ID")
        assert not any(r and r[0] in primary for r in rows[hi + 1:]), (ref, name, "ID")
        if groups:
            col = rows[hi].index("RewardID" if name.startswith("Reward") else "Group")
            assert not any(len(r) > col and r[col] in groups for r in rows[hi + 1:]), (ref, name, "group")

# 新每日高档独立白名单计902；旧901仍统计任意礼包，不改变旧任务。
whitelist = ao.get(100652, "RechargePointPackWhitelist")
# 当前福箱白名单是罗盘四期超集（另含8个后续老虎机付费包）；新每日档沿用完整节日范围。
assert whitelist
assert all(set(ao.get(i, "RechargePointPackWhitelist").split("|")) <= set(whitelist.split("|")) for i in (100653, 100654, 100655, 100656))
ao.set(103912, "RechargePointPackWhitelist", "", whitelist)
ao.set(103911, "ContentID", "3904", "3912")
ao.set(103911, "RechargePointPackWhitelist", "", whitelist)
ao.set(103912, "ActvDesc", ao.get(103912, "ActvDesc"), "每日购买任意$4.99及以上价位的礼包可领取钥匙；每日购买节日礼包累计达到500充值积分，还可领取1500枚兑换币。次日刷新。")
ao.set(103911, "ActvDesc", ao.get(103911, "ActvDesc"), "每日购买任意$4.99及以上价位的礼包可领取罗盘；每日购买节日礼包累计达到200充值积分，还可领取1个返场纪念卡自选宝箱。次日刷新。")
kvk.append({"ID": 121, "Group": 3908, "SortId": 2, "TaskType": 902, "Count": 500, "Parameter1": 3908, "PreTrace": 1, "Reward": 67130})
kvk.append({"ID": 122, "Group": 3912, "SortId": 1, "TaskType": 901, "Count": 1, "Parameter1": 105, "PreTrace": 1, "Reward": 15720004})
kvk.append({"ID": 123, "Group": 3912, "SortId": 2, "TaskType": 902, "Count": 200, "Parameter1": 3912, "PreTrace": 1, "Reward": 67131})


def new_reward(ident, group, item_id, name, quantity):
    reward.append({"ID": ident, "RewardID": group, "ItemType": 1, "ItemID": item_id, "列1": name, "MinNum": quantity, "DropType": 1, "DropPara": 10000, "DisplayOrder": ident})


new_reward(16120300, 67130, 1243, "黑五纪念勋章", 1500)
new_reward(16120301, 67131, 180200, "返场纪念卡自选宝箱", 1)
for i, (_, item_id, name) in enumerate(pool):
    new_reward(16120400 + i, 67132, item_id, name, 1)
item.append({"ID": 180200, "Name": "返场纪念卡自选宝箱", "Desc": "使用后可从马戏节之前推出的纪念卡中自选1张。", "Type": 20, "UseType": 2, "UseEffect": 20, "UseParameter": 67132, "DK_Icon": "DK_icon_Chest_4", "DK_Background": "DK_Bg_CM_Item4", "Order": 999})

tables = (ao, kvk, reward, item)
outputs = [(t, t.output()) for t in tables]
# 所有前置断言通过才动盘；对无关源行不做整表重序列化。
manifest = {"branch": EXPECTED_BRANCH, "base_commit": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(), "worktree": str(ROOT), "changed": [], "card_pool": [{"card_id": x[0], "item_id": x[1], "name": x[2]} for x in pool], "excluded_placeholder": {"card_id": 22, "item_id": "180019"}, "shop_limits": "ActvExchange未改，互动信物10000币限3等原有限购全部保留"}
for table, newbytes in outputs:
    assert table.path.read_bytes() == table.before
    table.path.write_bytes(newbytes)
    manifest["changed"].append({"file": str(table.path.relative_to(ROOT)), "modified_ids": list(table.edits), "new_ids": [r[0] for r in table.added], "before_sha256": hashlib.sha256(table.before).hexdigest(), "after_sha256": hashlib.sha256(newbytes).hexdigest()})
(HERE / "配置落地_变更清单_20261111.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print("APPLIED", [(t.path.name, len(t.edits), len(t.added)) for t in tables], "card_choices", len(pool))
