"""核对本案新增每日档、旧档隔离、选择池、限购及多语言；不修改仓库。"""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\x3p-wt-daily-recharge-20261111")
HERE = Path(__file__).resolve().parent
checks = []


def read(name, before=False):
    path = "gdconfig/tsv/" + name + ".tsv"
    raw = subprocess.check_output(["git", "-C", str(ROOT), "show", "HEAD:" + path]).decode("utf-8-sig") if before else (ROOT / path).read_text(encoding="utf-8-sig")
    rows = list(csv.reader(io.StringIO(raw), delimiter="\t"))
    hi = next(i for i, r in enumerate(rows) if r and r[0].upper() == "ID")
    h = rows[hi]
    data = [r for r in rows[hi + 1:] if r and r[0].isdigit()]
    assert len(data) == len({r[0] for r in data}), name + " duplicate ID"
    return h, {r[0]: r for r in data}, {r[0]: dict(zip(h, r)) for r in data}


tables = {}
for name, added_ids, modified in (
    ("ActvOnline__ActvOnline", set(), {"103911", "103912"}),
    ("ActvKVKTask__ActvKvkTask", {"121", "122", "123"}, set()),
    ("Item__Item", {"180200"}, set()),
    ("Reward__Reward", {"16120300", "16120301"} | {str(16120400 + i) for i in range(81)}, set()),
):
    h, old, olddict = read(name, True)
    h2, new, data = read(name)
    assert h == h2 and set(new) - set(old) == added_ids and not set(old) - set(new)
    assert {key for key in old if old[key] != new[key]} == modified
    assert all(len(new[key]) == len(h) for key in added_ids | modified)
    tables[name] = data
    checks.append(name + ": 主键/新增数/原行范围/表头/改动行宽通过")

ao = tables["ActvOnline__ActvOnline"]
kvk = tables["ActvKVKTask__ActvKvkTask"]
item = tables["Item__Item"]
rewards = tables["Reward__Reward"]
whitelist = set(ao["100652"]["RechargePointPackWhitelist"].split("|"))
assert ao["103911"]["ContentID"] == "3912" and ao["103912"]["ContentID"] == "3908"
for aid in ("103911", "103912"):
    assert set(ao[aid]["RechargePointPackWhitelist"].split("|")) == whitelist
    assert not whitelist.intersection({str(i) for i in range(3740001, 3740020)})
for tid, group, count, reward in (("121", "3908", "500", "67130"), ("123", "3912", "200", "67131")):
    row = kvk[tid]
    assert (row["Group"], row["TaskType"], row["Count"], row["Parameter1"], row["PreTrace"], row["Reward"]) == (group, "902", count, group, "1", reward)
assert (kvk["122"]["TaskType"], kvk["122"]["Parameter1"], kvk["122"]["Reward"]) == ("901", "105", "15720004")
assert [r["ID"] for r in kvk.values() if r["Group"] == "3908"] == ["119", "121"]
assert [r["ID"] for r in kvk.values() if r["Group"] == "3912"] == ["122", "123"]
checks.append("两新每日高档902+AFRESH、独立分组、旧901与共享3904保留、白名单一致/排除券包")

def group(g):
    return [r for r in rewards.values() if r["RewardID"] == g]

assert [(r["ItemID"], r["MinNum"]) for r in group("67130")] == [("1243", "1500")]
assert [(r["ItemID"], r["MinNum"]) for r in group("67131")] == [("180200", "1")]
assert (item["180200"]["UseEffect"], item["180200"]["UseParameter"], item["180200"]["UseType"]) == ("20", "67132", "2")
choices = group("67132")
assert len(choices) == 81
assert {int(item[r["ItemID"]]["UseParameter"]) for r in choices} == set(range(1, 83)) - {22}
assert all(r["MinNum"] == "1" and not r["MaxNum"] and r["DropType"] == "1" and r["DropPara"] == "10000" for r in choices)
checks.append("1500币、1箱、自选池81卡、无占坑22/马戏83+、每选项一张")

shop = "gdconfig/tsv/ActvExchange__ActvExchange.tsv"
assert (ROOT / shop).read_bytes() == subprocess.check_output(["git", "-C", str(ROOT), "show", "HEAD:" + shop])
checks.append("整个兑换店字节未改：所有商品价格与限购保留")
textpath = ROOT / "gdconfig/tsv/i18n/Text__Text.tsv"
textrows = list(csv.reader(io.StringIO(textpath.read_text(encoding="utf-8-sig")), delimiter="\t"))
effective = {}
for row in textrows:
    if row:
        for key in row[0].split("|"):
            effective[key] = row
translations = json.loads((HERE / "配置多语言_译文_20261111.json").read_text(encoding="utf-8"))
langs = "cn en sp fr id de kr zh ru ua jp it pl po tr th".split()
for entry in translations:
    row = effective[entry["key"]]
    assert row[1] == "AI"
    assert all(row[i + 3] == entry[lang] and row[i + 3] for i, lang in enumerate(langs))
checks.append("4个生效文本key的16语种完整、与本轮译文一致")
output = {"passed": True, "checks": checks, "worktree": str(ROOT), "branch": subprocess.check_output(["git", "-C", str(ROOT), "branch", "--show-current"], text=True).strip(), "base_commit": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(), "runtime_tested": False, "commit_created": False}
report_name = sys.argv[2] if len(sys.argv) > 2 else "配置静态验证_20261111.json"
(HERE / report_name).write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(output, ensure_ascii=False, indent=2))
