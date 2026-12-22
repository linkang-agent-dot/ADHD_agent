from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
MANIFEST = ROOT / "data" / "pack_master_manifest.json"
SCREENSHOTS = ROOT / "screenshots"
OUT = ROOT / "review"
AUDIT_CSV = ROOT / "data" / "asset_audit_candidates.csv"


def flatten_variants(manifest: dict) -> list[dict]:
    packs = {int(row["id"]): row for row in manifest["packs"]}
    result = []
    for group in manifest["groups"]:
        for variant in group["variants"]:
            pack_id = int(variant["representative_id"])
            row = dict(packs[pack_id])
            row.update(
                {
                    "representative_id": pack_id,
                    "tier_count": int(group["tier_count"]),
                    "group_key": group["group_key"],
                    "variant_index": int(variant["variant_index"]),
                }
            )
            result.append(row)
    return result


def dhash(image: Image.Image, size: int = 8) -> str:
    gray = image.convert("L").resize((size + 1, size))
    pixels = list(gray.getdata())
    bits = []
    for y in range(size):
        offset = y * (size + 1)
        bits.extend(pixels[offset + x] > pixels[offset + x + 1] for x in range(size))
    value = sum(int(bit) << index for index, bit in enumerate(bits))
    return f"{value:0{size * size // 4}x}"


def inspect_image(path: Path) -> dict:
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        stat = ImageStat.Stat(rgb)
        stddev = round(sum(stat.stddev) / 3, 3)
        return {
            "width": rgb.width,
            "height": rgb.height,
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "dhash": dhash(rgb),
            "stddev": stddev,
            "auto_flag": "low_variance" if stddev < 12 else "candidate",
        }


def safe_label(text: str) -> str:
    return text.encode("ascii", errors="replace").decode("ascii")


def build_sheet(key: tuple[int, int], rows: list[dict]) -> Path:
    thumb_w, thumb_h = 180, 320
    label_h, cols = 34, 5
    page_rows = math.ceil(len(rows) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, page_rows * (thumb_h + label_h)), "#20242b")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for index, row in enumerate(rows):
        x = (index % cols) * thumb_w
        y = (index // cols) * (thumb_h + label_h)
        with Image.open(row["path"]) as source:
            source = source.convert("RGB")
            source.thumbnail((thumb_w, thumb_h))
            px = x + (thumb_w - source.width) // 2
            py = y + (thumb_h - source.height) // 2
            sheet.paste(source, (px, py))
        label = f"{row['representative_id']}  {safe_label(row['name'])[:18]}"
        draw.text((x + 4, y + thumb_h + 4), label, fill="white", font=font)
        draw.text((x + 4, y + thumb_h + 17), f"flag={row['auto_flag']}", fill="#b8c4d6", font=font)
    path = OUT / f"packtype_{key[0]:02d}_uitype_{key[1]:02d}.jpg"
    sheet.save(path, quality=88)
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = flatten_variants(manifest)
    rows = []
    exact_hashes: dict[str, list[int]] = defaultdict(list)
    perceptual_hashes: dict[str, list[int]] = defaultdict(list)
    for entry in entries:
        path = SCREENSHOTS / f"pack_{entry['representative_id']}.webp"
        if not path.exists():
            continue
        image_info = inspect_image(path)
        row = {**entry, **image_info, "path": str(path)}
        rows.append(row)
        exact_hashes[row["sha256"]].append(row["representative_id"])
        perceptual_hashes[row["dhash"]].append(row["representative_id"])

    fieldnames = [
        "representative_id", "pack_type", "ui_type", "name", "tier_count",
        "Icon", "Head", "RoleImg", "MainBg", "BottomBg", "OtherBottomBg",
        "ContentBg", "MallContentBg", "PopUpImg", "MainPackBtnBg",
        "width", "height", "bytes", "stddev", "sha256", "dhash", "auto_flag", "path",
    ]
    with AUDIT_CSV.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        grouped[(int(row["pack_type"]), int(row["ui_type"]))].append(row)
    sheets = []
    for key, items in sorted(grouped.items()):
        ordered = sorted(items, key=lambda item: item["representative_id"])
        if len(ordered) > 15:
            indexes = sorted({round(i * (len(ordered) - 1) / 14) for i in range(15)})
            ordered = [ordered[i] for i in indexes]
        sheets.append(str(build_sheet(key, ordered)))

    report = {
        "status": "candidate_audit",
        "captured_candidates": len(rows),
        "expected_variants": sum(len(group["variants"]) for group in manifest["groups"]),
        "missing_count": sum(1 for entry in entries if not (SCREENSHOTS / f"pack_{entry['representative_id']}.webp").exists()),
        "low_variance_ids": [row["representative_id"] for row in rows if row["auto_flag"] != "candidate"],
        "exact_duplicate_clusters": [ids for ids in exact_hashes.values() if len(ids) > 1],
        "perceptual_duplicate_clusters": [ids for ids in perceptual_hashes.values() if len(ids) > 1],
        "contact_sheets": sheets,
        "note": "Automatic checks only find technical anomalies; visual asset correctness still requires review.",
    }
    (ROOT / "data" / "asset_audit_summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: report[k] for k in ("captured_candidates", "expected_variants", "missing_count", "low_variance_ids")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
