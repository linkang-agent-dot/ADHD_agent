from __future__ import annotations

import json
from pathlib import Path

from PIL import Image


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
MANIFEST_PATH = ROOT / "data" / "pack_master_manifest.json"
PROGRESS_PATH = ROOT / "data" / "capture_progress.json"
HTML_PATH = ROOT / "X3_Master_Pack礼包截图总览_20260827_FINAL.html"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    progress = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    captures = progress.get("captures", {})
    variants = [variant for group in manifest["groups"] for variant in group["variants"]]
    representative_ids = [str(variant["representative_id"]) for variant in variants]

    require(manifest["master_sha"] == "a23ab472cd25f82f24eff6bcd8d0e5b15de04659", "master SHA changed")
    require(manifest["active_pack_count"] == 5257, "active Pack count mismatch")
    require(manifest["group_count"] == 734, "group count mismatch")
    require(len(variants) == 868, "visual variant count mismatch")
    require(len(set(representative_ids)) == len(representative_ids), "duplicate representative Pack ID")

    manifest_pack_ids = {int(pack["id"]) for pack in manifest["packs"]}
    grouped_pack_ids = {int(pack_id) for group in manifest["groups"] for pack_id in group["pack_ids"]}
    variant_pack_ids = {int(pack_id) for group in manifest["groups"] for variant in group["variants"] for pack_id in variant["pack_ids"]}
    require(manifest_pack_ids == grouped_pack_ids == variant_pack_ids, "Pack coverage differs between row/group/variant layers")

    missing_records = [pack_id for pack_id in representative_ids if pack_id not in captures]
    failed_records = [pack_id for pack_id in representative_ids if captures.get(pack_id, {}).get("status") != "success"]
    require(not missing_records, f"missing capture records: {missing_records[:10]}")
    require(not failed_records, f"failed capture records: {failed_records[:10]}")

    invalid_images = []
    total_image_bytes = 0
    for pack_id in representative_ids:
        path = Path(captures[pack_id]["image"])
        if not path.exists() or path.stat().st_size <= 0:
            invalid_images.append(f"{pack_id}:missing")
            continue
        total_image_bytes += path.stat().st_size
        try:
            with Image.open(path) as image:
                if image.format != "WEBP" or image.size != (720, 1280):
                    invalid_images.append(f"{pack_id}:{image.format}:{image.size}")
        except Exception as exc:
            invalid_images.append(f"{pack_id}:{type(exc).__name__}")
    require(not invalid_images, f"invalid images: {invalid_images[:10]}")

    html = HTML_PATH.read_text(encoding="utf-8")
    marker = '<script id="catalog-data" type="application/json">'
    start = html.index(marker) + len(marker)
    end = html.index("</script>", start)
    embedded = json.loads(html[start:end])
    require(embedded["meta"]["master_sha"] == manifest["master_sha"], "HTML master SHA mismatch")
    require(embedded["meta"]["active_pack_count"] == 5257, "HTML Pack count mismatch")
    require(embedded["meta"]["group_count"] == 734, "HTML group count mismatch")
    require(embedded["meta"]["visual_variant_count"] == 868, "HTML variant count mismatch")
    require(embedded["meta"]["embedded_image_count"] == 868, "HTML embedded image count mismatch")
    require(html.count("data:image/webp;base64,") == 868, "HTML data URI count mismatch")
    require("<img src=\"http" not in html and "<img src=\"file:" not in html, "HTML contains external image source")
    require("https://" not in html and "http://" not in html, "HTML contains external network dependency")

    print(json.dumps({
        "ok": True,
        "master_sha": manifest["master_sha"],
        "packs": len(manifest_pack_ids),
        "groups": len(manifest["groups"]),
        "variants": len(variants),
        "captures": len(representative_ids),
        "image_bytes": total_image_bytes,
        "html_bytes": HTML_PATH.stat().st_size,
        "html_data_uris": html.count("data:image/webp;base64,"),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
