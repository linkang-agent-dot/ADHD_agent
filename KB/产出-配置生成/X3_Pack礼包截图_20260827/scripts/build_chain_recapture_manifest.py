from __future__ import annotations

import csv
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path


REPO = Path(r"C:\x3\gdconfig")
ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
PACK_SOURCE = "origin/master:tsv/Pack__Pack.tsv"
CHAIN_SOURCE = "origin/master:tsv/Pack__ChainPack.tsv"

MODE_NAMES = {
    0: "LEGACY",
    1: "MECHA",
    2: "MECHA_ICE",
    3: "MULTI_TIER",
    4: "TIERED",
    5: "COMBINATION",
    6: "STEP",
    7: "MEMORY_CARD_TIERED",
    8: "MECHA_AWAKEN",
}

POPUP_WINDOWS = {
    0: "UIChainPack",
    1: "UIRecharge",
    2: "UIMechaStaircasePack",
    3: "UIMultiTierPack",
    4: "UITieredPack",
    5: "UICombinationPack",
    6: "UIStepChainPack",
    7: "UIMemoryCardTierPack",
    8: "UIChainPackFullScreen",
}


def git_show(source: str) -> str:
    return subprocess.check_output(["git", "show", source], cwd=REPO).decode("utf-8-sig")


def clean(value: str) -> str:
    return value.replace("\r", " ").replace("\n", " ").strip()


def parse_table(source: str) -> tuple[list[str], list[list[str]]]:
    rows = list(csv.reader(git_show(source).splitlines(keepends=True), delimiter="\t", quotechar='"'))
    header_index = next(i for i, row in enumerate(rows) if row and clean(row[0]) == "ID")
    header = [clean(cell) for cell in rows[header_index]]
    data_rows = []
    for row in rows[header_index + 1 :]:
        if not row or not clean(row[0]):
            continue
        if len(row) < len(header):
            row += [""] * (len(header) - len(row))
        data_rows.append(row)
    return header, data_rows


def split_ints(value: str) -> list[int]:
    result = []
    for part in clean(value).split("|"):
        if part:
            result.append(int(part))
    return result


def main() -> None:
    manifest = json.loads((ROOT / "data" / "pack_master_manifest.json").read_text(encoding="utf-8"))
    pack_by_id = {int(pack["id"]): pack for pack in manifest["packs"]}

    pack_header, pack_rows = parse_table(PACK_SOURCE)
    pack_idx = {name: i for i, name in enumerate(pack_header) if name}
    free_ids: set[int] = set()
    active_pack_ids: set[int] = set()
    for row in pack_rows:
        try:
            pack_id = int(clean(row[pack_idx["ID"]]))
            is_on = int(clean(row[pack_idx["IsOn"]]) or "0")
        except ValueError:
            continue
        if is_on != 1:
            continue
        active_pack_ids.add(pack_id)
        if not clean(row[pack_idx["Price"]]) and not clean(row[pack_idx["GemPrice"]]):
            free_ids.add(pack_id)

    chain_header, chain_rows = parse_table(CHAIN_SOURCE)
    chain_idx = {name: i for i, name in enumerate(chain_header) if name}
    entries = []
    pack_to_chains: dict[int, list[int]] = defaultdict(list)
    for row in chain_rows:
        try:
            chain_id = int(clean(row[chain_idx["ID"]]))
            is_on = int(clean(row[chain_idx["IsOn"]]) or "0")
        except ValueError:
            continue
        if is_on != 1:
            continue
        pack_ids = split_ints(row[chain_idx["PackList"]])
        if not pack_ids:
            continue
        for pack_id in pack_ids:
            pack_to_chains[pack_id].append(chain_id)
        active_ids = [pack_id for pack_id in pack_ids if pack_id in active_pack_ids]
        paid_ids = [pack_id for pack_id in active_ids if pack_id not in free_ids]
        if not paid_ids:
            continue
        chain_type_11_ids = [
            pack_id for pack_id in paid_ids
            if pack_by_id.get(pack_id, {}).get("pack_type") == 11
        ]
        if not chain_type_11_ids:
            continue
        custom_parameters = split_ints(row[chain_idx["CustomParameters"]])
        mode = custom_parameters[0] if custom_parameters else 0
        supplemental_paid_ids = [
            value for value in custom_parameters[1:]
            if value in active_pack_ids
            and value not in free_ids
            and pack_by_id.get(value, {}).get("pack_type") == 11
            and value not in pack_ids
        ]
        first_pack_id = pack_ids[0]
        entries.append(
            {
                "chain_id": chain_id,
                "name": clean(row[chain_idx["Name"]]),
                "note": clean(row[chain_idx.get("备注", len(chain_header) - 1)]),
                "icon": clean(row[chain_idx["Icon"]]),
                "main_btn": int(clean(row[chain_idx["MainBtn"]]) or "0"),
                "time_cycle": int(clean(row[chain_idx["TimeCycle"]]) or "0"),
                "custom_parameters": custom_parameters,
                "mode": mode,
                "mode_name": MODE_NAMES.get(mode, f"UNKNOWN_{mode}"),
                "expected_popup_window": POPUP_WINDOWS.get(mode, "UIChainPack"),
                "first_pack_id": first_pack_id,
                "pack_ids": pack_ids,
                "active_pack_ids": active_ids,
                "paid_pack_ids": paid_ids,
                "free_pack_ids": [pack_id for pack_id in active_ids if pack_id in free_ids],
                "paid_pack_type_11_ids": chain_type_11_ids,
                "supplemental_paid_pack_type_11_ids": supplemental_paid_ids,
                "representative_pack_id": chain_type_11_ids[0],
                "screenshot_name": f"chain_{chain_id}.webp",
            }
        )

    entries.sort(key=lambda item: (item["mode"], item["name"], item["chain_id"]))
    all_paid_type_11 = {
        int(pack["id"])
        for pack in manifest["packs"]
        if int(pack["pack_type"]) == 11 and int(pack["id"]) not in free_ids
    }
    mapped_paid_type_11 = {
        pack_id
        for entry in entries
        for pack_id in (
            entry["paid_pack_type_11_ids"] + entry["supplemental_paid_pack_type_11_ids"]
        )
    }
    unmapped_paid_type_11 = sorted(all_paid_type_11 - mapped_paid_type_11)

    result = {
        "pack_source": PACK_SOURCE,
        "chain_source": CHAIN_SOURCE,
        "master_sha": manifest["master_sha"],
        "rule": "active ChainPack(IsOn=1) containing at least one active paid PackType=11 pack; free means Price/GemPrice both blank",
        "chain_count": len(entries),
        "mode_counts": dict(sorted(Counter(entry["mode_name"] for entry in entries).items())),
        "mapped_paid_pack_type_11_count": len(mapped_paid_type_11),
        "unmapped_paid_pack_type_11_count": len(unmapped_paid_type_11),
        "unmapped_paid_pack_type_11_ids": unmapped_paid_type_11,
        "duplicate_pack_mappings": {
            str(pack_id): chain_ids
            for pack_id, chain_ids in sorted(pack_to_chains.items())
            if len(chain_ids) > 1 and pack_id in all_paid_type_11
        },
        "entries": entries,
    }

    data_dir = ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "chain_recapture_manifest.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (data_dir / "chain_recapture_manifest.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "chain_id", "name", "note", "mode", "mode_name", "expected_popup_window",
            "first_pack_id", "paid_pack_ids", "free_pack_ids", "main_btn", "time_cycle",
        ])
        for entry in entries:
            writer.writerow([
                entry["chain_id"], entry["name"], entry["note"], entry["mode"], entry["mode_name"],
                entry["expected_popup_window"], entry["first_pack_id"],
                "|".join(map(str, entry["paid_pack_ids"])),
                "|".join(map(str, entry["free_pack_ids"])), entry["main_btn"], entry["time_cycle"],
            ])

    print(json.dumps({
        "chain_count": result["chain_count"],
        "mode_counts": result["mode_counts"],
        "mapped_paid_pack_type_11_count": result["mapped_paid_pack_type_11_count"],
        "unmapped_paid_pack_type_11_count": result["unmapped_paid_pack_type_11_count"],
        "duplicate_pack_mapping_count": len(result["duplicate_pack_mappings"]),
        "first_entries": [
            {key: entry[key] for key in ("chain_id", "name", "mode_name", "first_pack_id", "expected_popup_window")}
            for entry in entries[:12]
        ],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
