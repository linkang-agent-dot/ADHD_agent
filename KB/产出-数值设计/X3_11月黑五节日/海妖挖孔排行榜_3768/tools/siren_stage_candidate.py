"""Prepare a reviewable stage proposal; never mutate a gameplay worktree.

The two thresholds are a proposal awaiting business review, not a finalized
release configuration. All existing bytes outside the explicit target rows are
preserved. Output includes a patch, a reference audit, and input hashes.
"""
import argparse
import csv
import difflib
import hashlib
import io
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def load(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter="\t"))
    header_index = next(i for i, row in enumerate(rows) if row and row[0] == "ID")
    header = rows[header_index]
    data = [dict(zip(header, row)) for row in rows[header_index + 1:] if row and row[0].isdigit()]
    ids = [row["ID"] for row in data]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate primary IDs: {path}")
    return raw, text, header, data


def single(rows, key, value):
    found = [row for row in rows if row.get(key) == str(value)]
    if len(found) != 1:
        raise ValueError(f"Expected one {key}={value}, found {len(found)}")
    return found[0]


def audit(tsv, overrides=None, rank_min=1500):
    overrides = overrides or {}
    table_names = {
        "ao": "ActvOnline__ActvOnline.tsv",
        "score": "ActvScore__ActvScore.tsv",
        "stage": "ActvScore__ActvScoreGroup.tsv",
        "task": "ActvScore__ActvScoreTask.tsv",
        "reward": "Reward__Reward.tsv",
        "item": "Item__Item.tsv",
        "skin": "Mecha__MechaSkin.tsv",
        "rank": "Rank__RankCfg.tsv",
        "slots": "Rank__RankRewardSlotCfg.tsv",
        "dig": "ActvDigKeys__ActvDigKeys.tsv",
    }
    tables = {key: load(overrides.get(name, tsv / name))[3] for key, name in table_names.items()}
    checks = []

    def check(name, result, detail):
        checks.append({"name": name, "pass": bool(result), "detail": detail})

    ao = single(tables["ao"], "ID", 106031)
    dig_ao = single(tables["ao"], "ID", 108502)
    score = single(tables["score"], "ID", ao["ContentID"])
    task_ids = score["TaskID"].split("|")
    tasks = [single(tables["task"], "ID", key.strip()) for key in task_ids]
    check("耗铲1分且进入累计阶段", len(tasks) == 1 and tasks[0]["TaskType"] == "440"
          and tasks[0]["Parameter1"] == "8501001" and tasks[0]["Score"] == "1"
          and tasks[0].get("RankScoreOnly", "") in ("", "0"), tasks)
    shovel = single(tables["item"], "ID", 8501001)
    digging = single(tables["dig"], "ID", dig_ao["ContentID"])
    check("真实挖孔消耗物触发统计", digging["CostItem"] == shovel["ID"] and shovel["IsCount"] == "1",
          {"cost_item": digging["CostItem"], "IsCount": shovel["IsCount"]})
    stages = sorted([row for row in tables["stage"] if row["ScoreGroup"] == score["ScoreGroup"]],
                    key=lambda row: int(row["AimScore"])) if score["ScoreGroup"] else []
    stage_items = []
    for stage in stages:
        rewards = [row for row in tables["reward"] if row["RewardID"] == stage["Reward"]]
        check(f"阶段{stage['ID']}奖励真实存在", bool(rewards), rewards)
        for reward in rewards:
            if reward["ItemType"] == "1":
                single(tables["item"], "ID", reward["ItemID"])
                stage_items.append(reward["ItemID"])
    check("阶段投普通永久且不投特效版", bool(stages) and "54007" in stage_items
          and not {"54005", "54006"}.intersection(stage_items), {"stages": stages, "items": stage_items})
    for item_id, skin_id, duration in [(54005, 40020203, -1), (54007, 40020204, -1), (54008, 40020204, 604800)]:
        item = single(tables["item"], "ID", item_id)
        check(f"道具{item_id}版本与时长", item["UseEffect"] == "40"
              and item["UseParameter"] == f"{skin_id}|{duration}", item["UseParameter"])
    normal = single(tables["skin"], "ID", 40020204)
    full = single(tables["skin"], "ID", 40020203)
    check("普通低品质且无二期行军模型", int(normal["Quality"]) < int(full["Quality"])
          and not normal["DK_Model"] and full["DK_Model"] == "DK_Mecha_SeaDragon3",
          {"normal_quality": normal["Quality"], "full_quality": full["Quality"], "normal_model": normal["DK_Model"]})
    rank_id = ao["RankID"]
    rank = single(tables["rank"], "ID", rank_id)
    slots = sorted([row for row in tables["slots"] if row["RankType"] == rank_id],
                   key=lambda row: int(row["RankSlotBegin"]))
    rank_items = []
    expected_begin = 1
    for slot in slots:
        check(f"榜奖区间{slot['ID']}连续", int(slot["RankSlotBegin"]) == expected_begin,
              [slot["RankSlotBegin"], slot["RankSlotEnd"]])
        expected_begin = int(slot["RankSlotEnd"]) + 1
        rewards = [row for row in tables["reward"] if row["RewardID"] == slot["RewardID"]]
        check(f"榜奖{slot['ID']}有奖励", bool(rewards), slot["RewardID"])
        ids = [row["ItemID"] for row in rewards if row["ItemType"] == "1"]
        for item_id in ids:
            single(tables["item"], "ID", item_id)
        rank_items += ids
        if int(slot["RankSlotEnd"]) <= 20:
            check(f"榜前20区间{slot['ID']}发特效永久", "54005" in ids, ids)
    check(f"榜奖无普通版且阈值{rank_min}", bool(slots) and rank["RankCondition"] == str(rank_min)
          and not {"54007", "54008"}.intersection(rank_items), {"rank": rank_id, "items": rank_items})
    check("挖孔与阶段榜同分组", ao["GroupId"] == dig_ao["GroupId"],
          {"rank_group": ao["GroupId"], "dig_group": dig_ao["GroupId"]})
    return {"checks": checks, "pass": all(check["pass"] for check in checks),
            "not_covered": ["服务端触发、领取、重登持久化", "正式头像", "普通属性降档", "拼图另会话", "跨分支占号登记"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--trial-score", type=int, default=500)
    parser.add_argument("--permanent-score", type=int, default=1500)
    parser.add_argument("--rank-min", type=int, help="Optional new qualification score; rewards/rank slots remain unchanged")
    args = parser.parse_args()
    if not 0 < args.trial_score < args.permanent_score:
        raise ValueError("trial threshold must be positive and below permanent threshold")
    if args.rank_min is not None and args.rank_min < args.permanent_score:
        raise ValueError("rank qualification must not be below permanent stage")
    tsv = args.repo / "gdconfig" / "tsv"
    if not tsv.is_dir():
        raise FileNotFoundError(tsv)
    # A new output directory prevents accidentally treating a previous proposal as current.
    args.output.mkdir(parents=True, exist_ok=False)
    names = ["ActvScore__ActvScore.tsv", "ActvScore__ActvScoreGroup.tsv", "Reward__Reward.tsv"]
    if args.rank_min is not None:
        names.append("Rank__RankCfg.tsv")
        names.append("ActvOnline__ActvOnline.tsv")
    loaded = {name: load(tsv / name) for name in names}
    score = single(loaded[names[0]][3], "ID", 6031)
    if score["ScoreGroup"]:
        raise ValueError("6031 already has stages; review existing stages instead of replacing")
    for table, field, proposed in [(names[1], "ID", {"603101", "603102"}),
                                    (names[2], "ID", {"16190441", "16190442"}),
                                    (names[2], "RewardID", {"85355", "85356"})]:
        conflicts = [row for row in loaded[table][3] if row.get(field) in proposed]
        if conflicts:
            raise ValueError(f"Proposed IDs occupied in current source: {table}: {conflicts}")
    updates = {}
    text = loaded[names[0]][1]
    original_line = next(line for line in text.splitlines(keepends=True) if line.startswith("6031\t"))
    line = original_line.rstrip("\r\n").split("\t")
    line[1] = "黑五海妖阶段奖励+排行榜(候选;门槛待审)"
    line[2] = "6031"
    newline = "\r\n" if "\r\n" in text else "\n"
    updates[names[0]] = text.replace(original_line, "\t".join(line) + newline, 1)
    stage_rows = [f"603101\t6031\t{args.trial_score}\t85355\t候选：普通版7天，门槛待审",
                  f"603102\t6031\t{args.permanent_score}\t85356\t候选：普通版永久，门槛待审"]
    reward_rows = []
    for row_id, reward_id, item_id, title in [(16190441, 85355, 54008, "普通版7天"), (16190442, 85356, 54007, "普通版永久")]:
        data = {"ID": str(row_id), "RewardID": str(reward_id), "ItemType": "1", "ItemID": str(item_id),
                "列1": f"提亚马特·深渊加冕·{title}", "MinNum": "1", "DropType": "1",
                "DropPara": "10000", "列2": "候选：阶段投放，待审不得发布", "DisplayOrder": "1"}
        reward_rows.append("\t".join(data.get(field, "") for field in loaded[names[2]][2]))
    for name, new_rows in [(names[1], stage_rows), (names[2], reward_rows)]:
        source = loaded[name][1]
        nl = "\r\n" if "\r\n" in source else "\n"
        updates[name] = source + ("" if source.endswith(("\r", "\n")) else nl) + nl.join(new_rows) + nl
    if args.rank_min is not None:
        name = "Rank__RankCfg.tsv"
        original = single(loaded[name][3], "ID", 2099)
        if original["RankCondition"] != "1500":
            raise ValueError("2099 changed since the recorded 1500 baseline; review before replacing")
        text = loaded[name][1]
        old = next(line for line in text.splitlines(keepends=True) if line.startswith("2099\t"))
        cells = old.rstrip("\r\n").split("\t")
        cells[loaded[name][2].index("RankCondition")] = str(args.rank_min)
        nl = "\r\n" if "\r\n" in text else "\n"
        updates[name] = text.replace(old, "\t".join(cells) + nl, 1)
        name = "ActvOnline__ActvOnline.tsv"
        text = loaded[name][1]
        old = next(line for line in text.splitlines(keepends=True) if line.startswith("106031\t"))
        cells = old.rstrip("\r\n").split("\t")
        ci = loaded[name][2].index("列1")
        if "满1500分上榜" not in cells[ci]:
            raise ValueError("106031 rank note changed; review before editing")
        cells[ci] = cells[ci].replace("满1500分上榜", f"满{args.rank_min}分上榜")
        nl = "\r\n" if "\r\n" in text else "\n"
        updates[name] = text.replace(old, "\t".join(cells) + nl, 1)
    override = {}
    patch = []
    for name, changed in updates.items():
        dest = args.output / name
        # Retain input encoding/BOM as well as untouched source lines.
        bom = b"\xef\xbb\xbf" if loaded[name][0].startswith(b"\xef\xbb\xbf") else b""
        dest.write_bytes(bom + changed.encode("utf-8"))
        override[name] = dest
        rel = "gdconfig/tsv/" + name
        patch.extend(difflib.unified_diff(loaded[name][1].splitlines(keepends=True), changed.splitlines(keepends=True),
                                        fromfile="a/" + rel, tofile="b/" + rel))
    (args.output / "阶段投放候选_待审.patch").write_bytes("".join(patch).encode("utf-8"))
    git = subprocess.check_output(["git", "-C", str(args.repo), "rev-parse", "HEAD"], text=True).strip()
    result = {"created_utc": datetime.now(timezone.utc).isoformat(), "status": "PROPOSED_NOT_APPROVED_NOT_APPLIED",
              "repo": str(args.repo), "base": git, "proposal": {"trial": args.trial_score, "permanent": args.permanent_score, "rank_min": args.rank_min},
              "source_sha256": {name: hashlib.sha256(loaded[name][0]).hexdigest() for name in names},
              "current": audit(tsv), "candidate": audit(tsv, override, rank_min=args.rank_min or 1500)}
    (args.output / "候选引用链验证.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": result["status"], "current_graph_pass": result["current"]["pass"],
                      "candidate_graph_pass": result["candidate"]["pass"], "output": str(args.output)}, ensure_ascii=False))
    if not result["candidate"]["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
