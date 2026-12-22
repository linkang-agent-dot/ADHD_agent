from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
MANIFEST_PATH = ROOT / "data" / "chain_recapture_manifest.json"
PROGRESS_PATH = ROOT / "data" / "chain_recapture_progress.json"


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    progress = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    captures = progress.get("captures", {})
    problems: list[str] = []
    hashes: dict[str, list[int]] = defaultdict(list)
    scores: list[float] = []
    fallback_count = 0

    for entry in manifest["entries"]:
        chain_id = int(entry["chain_id"])
        record = captures.get(str(chain_id))
        if not record:
            problems.append(f"missing progress: {chain_id}")
            continue
        if record.get("status") != "success":
            problems.append(f"not successful: {chain_id}: {record.get('error', '')}")
            continue
        if record.get("mode") != entry.get("mode") or record.get("expected_popup_window") != entry.get("expected_popup_window"):
            problems.append(f"manifest/progress mismatch: {chain_id}")

        image_path = Path(record["image"])
        if not image_path.exists():
            problems.append(f"missing image: {chain_id}: {image_path}")
            continue
        with Image.open(image_path) as image:
            if image.size != (720, 1280):
                problems.append(f"wrong dimensions: {chain_id}: {image.size}")
        digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
        hashes[digest].append(chain_id)

        score = record.get("visual_difference_score")
        if score is None or float(score) < 12.0:
            problems.append(f"invalid visual difference: {chain_id}: {score}")
        else:
            scores.append(float(score))
        if "fallback=UIHelper.OpenChainPackByGiftID" in str(record.get("route_result", "")):
            fallback_count += 1

    duplicate_groups = [ids for ids in hashes.values() if len(ids) > 1]
    if duplicate_groups:
        problems.append(f"duplicate images: {duplicate_groups}")

    result = {
        "manifest_count": len(manifest["entries"]),
        "successful_count": len(manifest["entries"]) - sum(1 for item in problems if item.startswith(("missing progress", "not successful", "missing image"))),
        "image_count": len(hashes),
        "duplicate_groups": duplicate_groups,
        "fallback_count": fallback_count,
        "minimum_visual_difference_score": min(scores) if scores else None,
        "problems": problems,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
