from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path


ROOT = Path(r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827")
HTML_PATH = ROOT / "X3_Master_Pack礼包截图总览_20260827_FINAL.html"
COMPAT_PATH = ROOT / "X3_Master_Pack礼包截图_首轮筛选审核.html"
CHAIN_MANIFEST_PATH = ROOT / "data" / "chain_recapture_manifest.json"
FREE_REMOVAL_PATH = ROOT / "data" / "free_removal_preview.json"


def main() -> None:
    html = HTML_PATH.read_text(encoding="utf-8")
    compat = COMPAT_PATH.read_bytes()
    match = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)
    if not match:
        raise RuntimeError("embedded data payload missing")
    payload = json.loads(match.group(1))
    cards = payload["cards"]
    chain_cards = [card for card in cards if card.get("kind") == "chain"]
    pack_cards = [card for card in cards if card.get("kind") == "pack"]
    chain_manifest = json.loads(CHAIN_MANIFEST_PATH.read_text(encoding="utf-8"))
    free_preview = json.loads(FREE_REMOVAL_PATH.read_text(encoding="utf-8"))
    free_ids = {
        int(pack_id)
        for card in free_preview["remove_cards"] + free_preview["mixed_cards"]
        for pack_id in card["free_ids"]
    }
    mapped_chain_ids = {
        int(pack_id)
        for entry in chain_manifest["entries"]
        for pack_id in entry["paid_pack_ids"] + entry["supplemental_paid_pack_type_11_ids"]
    }

    problems: list[str] = []
    if len(chain_cards) != len(chain_manifest["entries"]):
        problems.append(f"chain card count mismatch: {len(chain_cards)}")
    if any(not card.get("image", "").startswith("data:image/webp;base64,") for card in chain_cards):
        problems.append("one or more chain cards have no embedded image")
    if len({card["key"] for card in chain_cards}) != len(chain_cards):
        problems.append("duplicate chain keys")
    if any(mapped_chain_ids.intersection(map(int, card["coveredIds"])) for card in pack_cards):
        problems.append("mapped ChainPack IDs still appear in generic pack cards")
    if any(free_ids.intersection(map(int, card["coveredIds"])) for card in cards):
        problems.append("free Pack IDs still appear in card coverage")
    if payload["meta"].get("chainCards") != len(chain_cards):
        problems.append("meta.chainCards mismatch")
    if payload["meta"].get("variants") != len(cards):
        problems.append("meta.variants mismatch")
    if hashlib.sha256(HTML_PATH.read_bytes()).digest() != hashlib.sha256(compat).digest():
        problems.append("final/review HTML files differ")

    result = {
        "cards": len(cards),
        "chain_cards": len(chain_cards),
        "pack_cards": len(pack_cards),
        "scene_counts": payload["meta"].get("sceneCounts", {}),
        "invalid_by_pack_type": {
            str(pack_type): sum(
                card.get("sceneStatus") == "invalid" and int(card.get("packType", 0)) == pack_type
                for card in cards
            )
            for pack_type in sorted({int(card.get("packType", 0)) for card in cards})
            if any(card.get("sceneStatus") == "invalid" and int(card.get("packType", 0)) == pack_type for card in cards)
        },
        "embedded_images": sum(bool(card.get("image")) for card in cards),
        "missing_cards": sum(card.get("status") == "missing" for card in cards),
        "free_ids_present": 0,
        "mapped_chain_ids_present_in_generic_cards": 0,
        "html_bytes": HTML_PATH.stat().st_size,
        "problems": problems,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
