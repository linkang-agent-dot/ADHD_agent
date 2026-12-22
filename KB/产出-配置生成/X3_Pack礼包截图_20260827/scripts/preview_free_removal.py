from __future__ import annotations

import csv
import json
import subprocess
from pathlib import Path


REPO = Path(r"C:\x3\gdconfig")
ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
SOURCE = "origin/master:tsv/Pack__Pack.tsv"


def clean(value: str) -> str:
    return value.replace("\r", " ").replace("\n", " ").strip()


def main() -> None:
    raw = subprocess.check_output(["git", "show", SOURCE], cwd=REPO).decode("utf-8-sig")
    rows = list(csv.reader(raw.splitlines(keepends=True), delimiter="\t", quotechar='"'))
    header_index = next(i for i, row in enumerate(rows) if row and clean(row[0]) == "ID")
    header = [clean(cell) for cell in rows[header_index]]
    index = {name: i for i, name in enumerate(header) if name}
    free_ids: set[int] = set()
    free_rows = []
    for row in rows[header_index + 1 :]:
        if not row or not clean(row[0]):
            continue
        if len(row) < len(header):
            row += [""] * (len(header) - len(row))
        try:
            pack_id = int(clean(row[index["ID"]]))
            is_on = int(clean(row[index["IsOn"]]) or "0")
        except ValueError:
            continue
        price = clean(row[index["Price"]])
        gem_price = clean(row[index["GemPrice"]])
        if is_on == 1 and not price and not gem_price:
            free_ids.add(pack_id)
            free_rows.append(
                {
                    "id": pack_id,
                    "pack_type": int(clean(row[index["PackType"]]) or "0"),
                    "name": clean(row[index["Name"]]),
                    "content": clean(row[index["Content"]]),
                }
            )

    manifest = json.loads((ROOT / "data" / "pack_master_manifest.json").read_text(encoding="utf-8"))
    remove_cards = []
    mixed_cards = []
    kept_cards = []
    for group in manifest["groups"]:
        for variant in group["variants"]:
            ids = [int(value) for value in variant["pack_ids"]]
            free_in_variant = [value for value in ids if value in free_ids]
            paid_in_variant = [value for value in ids if value not in free_ids]
            card = {
                "representative_id": int(variant["representative_id"]),
                "name": group["name"],
                "family_name": group["family_name"],
                "pack_type": int(group["pack_type"]),
                "free_ids": free_in_variant,
                "kept_ids": paid_in_variant,
                "image": str(ROOT / "screenshots" / f"pack_{variant['representative_id']}.webp"),
            }
            if free_in_variant and not paid_in_variant:
                remove_cards.append(card)
            elif free_in_variant:
                mixed_cards.append(card)
            else:
                kept_cards.append(card)

    result = {
        "rule": "origin/master Pack: IsOn=1 and Price blank and GemPrice blank",
        "free_pack_ids": len(free_ids),
        "remove_cards": remove_cards,
        "remove_card_count": len(remove_cards),
        "remove_existing_image_count": sum(Path(card["image"]).exists() for card in remove_cards),
        "mixed_cards": mixed_cards,
        "mixed_card_count": len(mixed_cards),
        "kept_card_count": len(kept_cards),
        "free_pack_type_counts": {
            str(pack_type): sum(1 for row in free_rows if row["pack_type"] == pack_type)
            for pack_type in sorted({row["pack_type"] for row in free_rows})
        },
        "remove_name_counts": {
            name: sum(1 for card in remove_cards if card["name"] == name)
            for name in sorted({card["name"] for card in remove_cards})
        },
    }
    output = ROOT / "data" / "free_removal_preview.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "free_pack_ids", "remove_card_count", "remove_existing_image_count",
        "mixed_card_count", "kept_card_count", "free_pack_type_counts", "remove_name_counts"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
