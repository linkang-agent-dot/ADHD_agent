from __future__ import annotations

import csv
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path


REPO = Path(r"C:\x3\gdconfig")
OUTPUT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827\data")
SOURCE = "origin/master:tsv/Pack__Pack.tsv"


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=REPO)


def clean(value: str) -> str:
    return value.replace("\r", " ").replace("\n", " ").strip()


def as_int(value: str) -> int:
    value = clean(value)
    return int(value) if value else 0


def normalize_name(value: str) -> str:
    value = clean(value)
    value = re.sub(r"\s+", " ", value)
    return value or "<未命名礼包>"


def normalize_family_name(value: str) -> str:
    value = normalize_name(value)
    value = re.sub(r"\d+(?:\.\d+)?", "#", value)
    value = re.sub(r"[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+", "#", value)
    value = re.sub(r"[一二三四五六七八九十百千]+(?=[级档阶层期日天])", "#", value)
    value = re.sub(r"#+", "#", value)
    return value


def main() -> None:
    raw = git("show", SOURCE).decode("utf-8-sig")
    rows = list(csv.reader(raw.splitlines(keepends=True), delimiter="\t", quotechar='"'))
    header_index = next(i for i, row in enumerate(rows) if row and clean(row[0]) == "ID")
    header = [clean(cell) for cell in rows[header_index]]
    width = len(header)
    index = {name: i for i, name in enumerate(header) if name}

    required = ["ID", "Price", "PackType", "UIType", "IsOn", "Content", "Name"]
    missing = [name for name in required if name not in index]
    if missing:
        raise RuntimeError(f"Pack header missing fields: {missing}")

    active = []
    malformed = []
    for source_row_number, row in enumerate(rows[header_index + 1 :], start=header_index + 2):
        if not row or not clean(row[0]):
            continue
        if len(row) < width:
            row = row + [""] * (width - len(row))
        try:
            pack_id = as_int(row[index["ID"]])
            is_on = as_int(row[index["IsOn"]])
        except ValueError:
            malformed.append(source_row_number)
            continue
        if is_on != 1:
            continue
        item = {
            "id": pack_id,
            "price": clean(row[index["Price"]]),
            "pack_type": as_int(row[index["PackType"]]),
            "ui_type": as_int(row[index["UIType"]]),
            "name": normalize_name(row[index["Name"]]),
            "content": clean(row[index["Content"]]),
            "source_row": source_row_number,
        }
        item["family_name"] = normalize_family_name(item["name"])
        for field in (
            "ContentID", "Head", "Icon", "RoleImg", "UseSpine", "MainBg", "BottomBg",
            "OtherBottomBg", "ContentBg", "MallContentBg", "PopUpImg", "MainPackBtnBg",
        ):
            item[field] = clean(row[index[field]]) if field in index else ""
        item["visual_signature"] = "|".join(
            item[field]
            for field in (
                "Head", "Icon", "RoleImg", "UseSpine", "MainBg", "BottomBg",
                "OtherBottomBg", "ContentBg", "MallContentBg", "PopUpImg", "MainPackBtnBg",
            )
        )
        item["group_key"] = f'{item["pack_type"]}|{item["ui_type"]}|{item["family_name"]}'
        active.append(item)

    grouped: dict[str, list[dict]] = defaultdict(list)
    for item in active:
        grouped[item["group_key"]].append(item)

    groups = []
    for key, items in grouped.items():
        items.sort(key=lambda x: (x["price"], x["id"]))
        by_visual: dict[str, list[dict]] = defaultdict(list)
        for item in items:
            by_visual[item["visual_signature"]].append(item)
        variants = []
        for variant_index, variant_items in enumerate(by_visual.values(), start=1):
            variants.append(
                {
                    "variant_index": variant_index,
                    "representative_id": variant_items[0]["id"],
                    "pack_ids": [item["id"] for item in variant_items],
                    "prices": [item["price"] for item in variant_items],
                    "visual_signature": variant_items[0]["visual_signature"],
                }
            )
        groups.append(
            {
                "group_key": key,
                "pack_type": items[0]["pack_type"],
                "ui_type": items[0]["ui_type"],
                "name": items[0]["name"],
                "family_name": items[0]["family_name"],
                "representative_id": items[0]["id"],
                "pack_ids": [item["id"] for item in items],
                "prices": [item["price"] for item in items],
                "tier_count": len(items),
                "visual_variant_count": len(variants),
                "variants": variants,
            }
        )
    groups.sort(key=lambda x: (x["pack_type"], x["ui_type"], x["name"], x["representative_id"]))

    sha = git("rev-parse", "origin/master").decode("ascii").strip()
    commit = git("show", "-s", "--format=%cI%x09%s", "origin/master").decode("utf-8").strip()
    manifest = {
        "source": SOURCE,
        "master_sha": sha,
        "master_commit": commit,
        "grouping_rule": "PackType + UIType + 归一化 Name（数字/罗马数字档位折叠）；组内 Pack ID 视为同类型不同档位",
        "active_pack_count": len(active),
        "group_count": len(groups),
        "pack_type_counts": dict(sorted(Counter(item["pack_type"] for item in active).items())),
        "malformed_source_rows": malformed,
        "groups": groups,
        "packs": active,
    }

    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "pack_master_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (OUTPUT / "pack_master_groups.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group_key", "pack_type", "ui_type", "name", "tier_count", "representative_id", "pack_ids", "prices"])
        for group in groups:
            writer.writerow(
                [
                    group["group_key"],
                    group["pack_type"],
                    group["ui_type"],
                    group["name"],
                    group["tier_count"],
                    group["representative_id"],
                    "|".join(map(str, group["pack_ids"])),
                    "|".join(group["prices"]),
                ]
            )

    print(json.dumps({
        "source": SOURCE,
        "master_sha": sha,
        "active_pack_count": len(active),
        "group_count": len(groups),
        "malformed_rows": len(malformed),
        "first_representatives": [group["representative_id"] for group in groups[:30]],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
